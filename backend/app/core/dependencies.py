from typing import Callable, Generator, Optional

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_token
from app.database.session import SessionLocal
from app.models.agriculture import Farmer
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy database session and close it cleanly."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Validate Bearer JWT token and return the authenticated active User."""
    if not credentials or not credentials.credentials:
        raise UnauthorizedException("Se requiere token de autenticación")

    try:
        payload = decode_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException("El token ha expirado")
    except jwt.PyJWTError:
        raise UnauthorizedException("Token de acceso inválido")

    if payload.get("type") != "access":
        raise UnauthorizedException("Tipo de token inválido")

    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Token sin identificador de usuario")

    user = (
        db.query(User)
        .options(joinedload(User.role), joinedload(User.farmer_profile))
        .filter(User.id == int(user_id))
        .first()
    )
    if not user or not user.is_active:
        raise UnauthorizedException("Usuario inactivo o inexistente")

    return user


def require_roles(*allowed_roles: str) -> Callable[[User], User]:
    """Dependency factory enforcing RBAC role membership (e.g. ADMIN, FARMER)."""

    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        user_role = current_user.role.name.upper() if current_user.role else ""
        if user_role not in {r.upper() for r in allowed_roles}:
            raise ForbiddenException(
                f"Acceso restringido. Se requiere rol: {', '.join(allowed_roles)}"
            )
        return current_user

    return role_checker


require_admin = require_roles("ADMIN")
require_farmer_or_admin = require_roles("ADMIN", "FARMER")


def get_current_farmer(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Optional[Farmer]:
    """Return Farmer profile for FARMER users, or None when user is ADMIN."""
    if current_user.role and current_user.role.name.upper() == "ADMIN":
        return None
    farmer = db.query(Farmer).filter(Farmer.user_id == current_user.id).first()
    if not farmer:
        raise ForbiddenException("El usuario no posee un perfil de agricultor asociado")
    return farmer
