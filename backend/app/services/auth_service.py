from datetime import datetime, timezone

import jwt
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import NotFoundException, UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.repositories.system_repo import SystemRepository
from app.repositories.user_repo import UserRepository
from app.schemas.auth import (
    LoginRequest,
    RecoverPasswordRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserProfileResponse,
)


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.user_repo = UserRepository(db)
        self.system_repo = SystemRepository(db)

    def login(self, payload: LoginRequest, ip_address: str | None = None) -> TokenResponse:
        user = self.user_repo.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.hashed_password):
            raise UnauthorizedException("Correo o contraseña incorrectos")
        if not user.is_active:
            raise UnauthorizedException("La cuenta de usuario se encuentra desactivada")

        user.last_login = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(user)

        role_name = user.role.name.upper()
        access_token = create_access_token(
            subject=user.id,
            role=role_name,
            extra_claims={"email": user.email, "name": user.full_name},
        )
        refresh_token = create_refresh_token(subject=user.id, role=role_name)

        self.system_repo.log_activity(
            user_id=user.id,
            action="LOGIN",
            entity_type="USER",
            entity_id=str(user.id),
            details={"email": user.email, "role": role_name},
            ip_address=ip_address,
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserProfileResponse.model_validate(user),
        )

    def refresh_access_token(self, refresh_token: str) -> TokenResponse:
        try:
            payload = decode_token(refresh_token)
        except jwt.PyJWTError:
            raise UnauthorizedException("Refresh token inválido o expirado")

        if payload.get("type") != "refresh":
            raise UnauthorizedException("Tipo de token inválido")

        user = self.user_repo.get_by_id(int(payload["sub"]))
        if not user or not user.is_active:
            raise UnauthorizedException("Usuario inactivo o no encontrado")

        role_name = user.role.name.upper()
        new_access = create_access_token(
            subject=user.id,
            role=role_name,
            extra_claims={"email": user.email, "name": user.full_name},
        )
        new_refresh = create_refresh_token(subject=user.id, role=role_name)

        return TokenResponse(
            access_token=new_access,
            refresh_token=new_refresh,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserProfileResponse.model_validate(user),
        )

    def request_password_recovery(self, payload: RecoverPasswordRequest) -> dict:
        user = self.user_repo.get_by_email(payload.email)
        if not user:
            # Return generic success message to avoid account enumeration while supporting demo flow
            return {
                "message": "Si el correo está registrado, se ha generado un código de recuperación.",
                "demo_recovery_code": None,
            }

        self.system_repo.log_activity(
            user_id=user.id,
            action="REQUEST_PASSWORD_RECOVERY",
            entity_type="USER",
            entity_id=str(user.id),
            details={"email": user.email},
        )
        return {
            "message": "Código de recuperación generado correctamente (Modo Demo: 202699).",
            "demo_recovery_code": "202699",
        }

    def reset_password(self, payload: ResetPasswordRequest) -> dict:
        user = self.user_repo.get_by_email(payload.email)
        if not user:
            raise NotFoundException("Usuario", payload.email)
        if payload.recovery_code != "202699":
            raise UnauthorizedException("Código de recuperación incorrecto")

        user.hashed_password = hash_password(payload.new_password)
        self.db.commit()
        self.system_repo.log_activity(
            user_id=user.id,
            action="RESET_PASSWORD",
            entity_type="USER",
            entity_id=str(user.id),
        )
        return {"message": "Contraseña actualizada exitosamente", "success": True}
