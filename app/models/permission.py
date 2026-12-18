from typing import TYPE_CHECKING

from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import BaseModel

if TYPE_CHECKING:
    from app.models.role import Role


class Permission(BaseModel):
    __tablename__ = 'permission'

    code: Mapped[str] = mapped_column(String(64), default="", unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(64), default="", nullable=False, unique=True)
    group: Mapped[str] = mapped_column(String(64), default="", nullable=False, index=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    roles: Mapped[list['Role']] = relationship(
        secondary='role_permission',
        back_populates='permissions',
    ) 