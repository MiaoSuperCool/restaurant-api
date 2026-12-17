from sqlalchemy import String, Boolean, Integer

from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel


class Category(BaseModel):
    __tablename__ = "category"

    name: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, index=True)