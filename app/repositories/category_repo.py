from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import Category


class CategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_all(self) -> list[Category]:
        return list(self.db.scalars(select(Category).order_by(Category.sort_order)).all())

    def get_by_id(self, category_id: int) -> Category | None:
        return self.db.get(Category, category_id)

    def get_by_name(self, category_name: str) -> Category | None:
        return self.db.scalar(select(Category).where(Category.name == category_name))

    def max_sort_order(self) -> int:
        return self.db.scalar(select(func.max(Category.sort_order))) or 0

    def add_category(self, category: Category) -> Category:
        self.db.add(category)
        self.db.flush()
        return category