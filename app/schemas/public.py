from pydantic import BaseModel, ConfigDict
from decimal import Decimal


class CategoryOut(BaseModel):
    id: int
    name: str
    slug: str

    model_config = ConfigDict(from_attributes=True)


class BookDetail(BaseModel):
    id: int
    title: str
    author: str
    description: str | None
    amount: Decimal
    category_id: int

    model_config = ConfigDict(from_attributes=True)


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    amount: Decimal
    category_id: int

    model_config = ConfigDict(from_attributes=True)


class PaginatedBooks(BaseModel):
    items: list[BookOut]
    page: int
    size: int
    total: int
