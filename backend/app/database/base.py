from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base declarative class for all OryzaSense AI SQLAlchemy entities."""
    pass


def register_models() -> None:
    """Import all model modules so SQLAlchemy metadata discovers every table."""
    import app.models.user  # noqa: F401
    import app.models.agriculture  # noqa: F401
    import app.models.iot  # noqa: F401
    import app.models.catalog  # noqa: F401
    import app.models.diagnosis  # noqa: F401
    import app.models.system  # noqa: F401
