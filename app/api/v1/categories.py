from fastapi import APIRouter, Depends
from starlette import status

from app.api.deps import DbSession
from app.core.response import ApiResponse, ok
from app.schemas.category import CategoryOut, CategoryUpdate, CategoryCreate
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["种类"])


@router.get('', response_model=ApiResponse[list[CategoryOut]], summary='种类列表')
def list_categories(db: DbSession) -> ApiResponse[list[CategoryOut]]:
    categories = CategoryService(db).list_categories()
    return ok([CategoryOut.model_validate(c) for c in categories])


@router.get('/{category_id}', response_model=ApiResponse[CategoryOut], summary='种类详情')
def get_category(category_id: int, db: DbSession) -> ApiResponse[CategoryOut]:
    category = CategoryService(db).get_category_by_id(category_id)
    return ok(CategoryOut.model_validate(category))


@router.patch('/{category_id}', response_model=ApiResponse[CategoryOut], summary='修改种类')
def update_category(db: DbSession, category_id: int, payload: CategoryUpdate) -> ApiResponse[CategoryOut]:
    category = CategoryService(db).update_category(category_id, payload)
    return ok(CategoryOut.model_validate(category), message='种类更新成功')


@router.post('',
             response_model=ApiResponse[CategoryOut],
             status_code=status.HTTP_201_CREATED,
             summary='新增种类')
def add_category(db: DbSession, payload: CategoryCreate) -> ApiResponse[CategoryOut]:
    category = CategoryService(db).create_category(payload)
    return ok(CategoryOut.model_validate(category), message='种类创建成功')


@router.patch('/{category_id}/visibility', response_model=ApiResponse[CategoryOut], summary='启停种类')
def set_visibility(category_id: int, visible: bool, db: DbSession) -> ApiResponse[CategoryOut]:
    category = CategoryService(db).set_visibility(category_id, visible)
    return ok(CategoryOut.model_validate(category), message='种类状态已更新')