from typing import TYPE_CHECKING

from sqlalchemy import String, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import BaseModel
from app.models.associations import role_permission, staff_role

if TYPE_CHECKING:
    from app.models.permission import Permission
    from app.models.staff import Staff


class Role(BaseModel):
    __tablename__ = 'role'

    SCOPE_STORE = 'store'
    SCOPE_ALL = 'all'

    code: Mapped[str] = mapped_column(String(64), default='', nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(64), default='', nullable=False, unique=True)
    description: Mapped[str] = mapped_column(String(255), default='', nullable=False)
    data_scope: Mapped[str] = mapped_column(String(16), default=SCOPE_STORE, nullable=False)
    is_builtin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    permissions: Mapped[list['Permission']] = relationship(
        secondary=role_permission,
        back_populates='roles',
        order_by='Permission.sort_order',
    )

    staff: Mapped[list['Staff']] = relationship(
        secondary=staff_role,
        back_populates='roles',
    )
