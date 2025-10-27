from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.api.deps import get_db, require_user
from app.db.models import CartItem, Book
from app.schemas.cart import CartAddItem, CartUpdateItem, CartOut, CartItemOut

router = APIRouter(prefix="/cart", tags=["cart"])

def _cart_payload(db: Session, user_id: int) -> CartOut:
    stmt = (
        select(CartItem, Book)
        .join(Book, Book.id == CartItem.book_id)
        .where(CartItem.user_id == user_id)
    )
    rows = db.execute(stmt).all()
    items: list[CartItemOut] = []
    total = 0
    for ci, book in rows:
        line = book.amount * ci.amount
        total += line
        items.append(CartItemOut(book=book, amount=ci.amount, line_total_amount=line))
    return CartOut(items=items, total_amount=total)

@router.get("", response_model=CartOut)
def get_cart(db: Session = Depends(get_db), user=Depends(require_user)):
    return _cart_payload(db, user.id)

@router.post("", response_model=CartOut, status_code=201)
def add_to_cart(
    data: CartAddItem,
    db: Session = Depends(get_db),
    user=Depends(require_user),
):
    book = db.get(Book, data.book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    ci = db.query(CartItem).filter_by(user_id=user.id, book_id=data.book_id).first()
    if ci:
        ci.amount += data.amount
    else:
        ci = CartItem(user_id=user.id, book_id=data.book_id, amount=data.amount)
        db.add(ci)
    db.commit()
    return _cart_payload(db, user.id)

@router.patch("/{book_id}", response_model=CartOut)
def update_cart_item(
    book_id: int,
    data: CartUpdateItem,
    db: Session = Depends(get_db),
    user=Depends(require_user),
):
    ci = db.query(CartItem).filter_by(user_id=user.id, book_id=book_id).first()
    if not ci:
        raise HTTPException(status_code=404, detail="Item not found")

    if data.amount == 0:
        db.delete(ci)
    else:
        ci.amount = data.amount
    db.commit()
    return _cart_payload(db, user.id)

@router.delete("/{book_id}", response_model=CartOut)
def remove_cart_item(
    book_id: int,
    db: Session = Depends(get_db),
    user=Depends(require_user),
):
    ci = db.query(CartItem).filter_by(user_id=user.id, book_id=book_id).first()
    if not ci:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(ci)
    db.commit()
    return _cart_payload(db, user.id)