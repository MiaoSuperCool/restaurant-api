from datetime import datetime

from pydantic import Field, ConfigDict

from pydantic import BaseModel


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=64, description='种类名称')
    sort_order: int | None = Field(default=None)


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=64)
    sort_order: int | None = Field(default=None)


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    name: str
    sort_order: int
    is_visible: bool
