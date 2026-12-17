from app.core.errors import NotFoundError, ConflictError
from app.models import Category
from app.repositories.category_repo import CategoryRepository
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self, db):
        self.db = db
        self.repo = CategoryRepository(db)

    def list_categories(self):
        return self.repo.list_all()

    def get_category_by_id(self, category_id):
        category = self.repo.get_by_id(category_id)
        if category is None:
            raise NotFoundError(f"种类 {category_id} 不存在")
        return category

    def create_category(self, payload: CategoryCreate) -> Category:
        if self.repo.get_by_name(payload.name):
            raise ConflictError(f'同名种类已存在')

        data = payload.model_dump()
        if data.get('sort_order') is None:
            data['sort_order'] = self.repo.max_sort_order() + 1
        category = Category(**data)
        self.repo.add_category(category)
        self.db.commit()
        self.db.refresh(category)
        return category

    def update_category(self, category_id: int, payload: CategoryUpdate) -> Category:
        category = self.repo.get_by_id(category_id)
        if category is None:
            raise NotFoundError(f'{category_id} 不存在')

        changes = payload.model_dump(exclude_unset=True)
        if 'name' in changes:
            same_name = self.repo.get_by_name(changes['name'])
            if same_name is not None and same_name.id != category_id:
                raise ConflictError("同名种类已存在")

        for field, value in changes.items():
            setattr(category, field, value)

        self.db.commit()
        self.db.refresh(category)
        return category


    def set_visibility(self, category_id: int, visible: bool) -> Category:
        category = self.get_category_by_id(category_id)
        category.is_visible = visible
        self.db.commit()
        self.db.refresh(category)
        return category





