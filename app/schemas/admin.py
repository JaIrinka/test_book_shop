from pydantic import BaseModel, Field, field_validator
from decimal import Decimal


# ---- Categories ----
class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    slug: str = Field(min_length=1, max_length=100)

class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    slug: str | None = Field(default=None, min_length=1, max_length=100)

# ---- Books ----
class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=10_000)
    amount: Decimal = Field(ge=Decimal("0.00"), le=Decimal("9999.99"))
    category_id: int

    @field_validator("amount")
    @classmethod
    def two_decimals(cls, v: Decimal):
        if v.as_tuple().exponent < -2:
            raise ValueError("Amount must have at most 2 decimal places")
        return v

class BookUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=255)
    author: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, max_length=10_000)
    amount: Decimal | None = Field(default=None, ge=Decimal("0.00"), le=Decimal("9999.99"))
    category_id: int | None = None