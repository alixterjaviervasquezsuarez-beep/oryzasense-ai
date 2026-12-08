from typing import Optional

from sqlalchemy.orm import Session, joinedload

from app.models.user import Role, User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_email(self, email: str) -> Optional[User]:
        return (
            self.db.query(User)
            .options(joinedload(User.role), joinedload(User.farmer_profile))
            .filter(User.email == email)
            .first()
        )

    def get_by_id(self, user_id: int) -> Optional[User]:
        return (
            self.db.query(User)
            .options(joinedload(User.role), joinedload(User.farmer_profile))
            .filter(User.id == user_id)
            .first()
        )

    def get_role_by_name(self, name: str) -> Optional[Role]:
        return self.db.query(Role).filter(Role.name == name.upper()).first()
