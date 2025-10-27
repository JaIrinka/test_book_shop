from pydantic import BaseModel, Field
from decimal import Decimal
from app.schemas.public import BookOut

class CartAddItem(BaseModel):
    book_id: int
    amount: Decimal = Field(ge=Decimal("0.00"), le=Decimal("9999.99"))

class CartUpdateItem(BaseModel):
    amount: Decimal = Field(ge=Decimal("0.00"), le=Decimal("9999.99"))

class CartItemOut(BaseModel):
    book: BookOut
    amount: Decimal = Field(ge=Decimal("0.00"), le=Decimal("9999.99"))
    line_total_amount: Decimal

class CartOut(BaseModel):
    items: list[CartItemOut]
    total_amount: Decimal