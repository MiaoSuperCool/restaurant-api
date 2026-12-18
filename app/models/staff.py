from typing import TYPE_CHECKING

from sqlalchemy import String, Integer, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import BaseModel
from app.models.associations import staff_role

if TYPE_CHECKING:
    from app.models.role import Role

class Staff(BaseModel):
    __tablename__ = 'staff'

    name: Mapped[str] = mapped_column(String(16), default='', nullable=False, index=True)
    mobile: Mapped[str] = mapped_column(String(16), default='', nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    token_version: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_shared: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    employment_type: Mapped[str] = mapped_column(String(64), default='', nullable=False)
    store_id: Mapped[int | None] = mapped_column(
        ForeignKey('store.id', ondelete='RESTRICT'), nullable=True, index=True
    )
    roles: Mapped[list['Role']] = relationship(
        secondary=staff_role,
        back_populates='staff',
        order_by='Role.sort_order',
    )

    def has_any_permission(self, *codes: str) -> bool:
        if self.is_admin:
            return True
        owned = {p.code for role in self.roles for p in role.permissions}
        return any(code in owned for code in codes)

    @property
    def data_scope(self) -> str:
        if self.is_admin or any(r.data_scope == Role.SCOPE_ALL for r in self.roles):
            return Role.SCOPE_ALL
        return Role.SCOPE_STORE