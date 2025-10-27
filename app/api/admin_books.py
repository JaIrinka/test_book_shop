from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.api.deps import get_db, require_admin
from app.db.models import Book, Category
from app.schemas.admin import BookCreate, BookUpdate
from app.schemas.public import BookOut, PaginatedBooks

router = APIRouter(prefix="/admin/books", tags=["admin:books"])


@router.get("", response_model=PaginatedBooks)
def admin_list_books(
        db: Session = Depends(get_db),
        _: object = Depends(require_admin),
        page: int = Query(1, ge=1),
        size: int = Query(10, ge=1, le=100),
        category: int | None = Query(None, description="filter by category_id"),
        sort: str = Query("title", pattern="^(price|title)$"),
        order: str = Query("asc", pattern="^(asc|desc)$"),
    ):
    base_stmt = select(Book)
    if category is not None:
        base_stmt = base_stmt.where(Book.category_id == category)

    sort_col = Book.amount if sort == "price" else Book.title
    sort_expr = sort_col.desc() if order == "desc" else sort_col.asc()

    total = db.scalar(select(func.count()).select_from(base_stmt.subquery()))
    stmt = base_stmt.order_by(sort_expr).offset((page - 1) * size).limit(size)
    items = db.execute(stmt).scalars().all()

    return {"items": items, "page": page, "size": size, "total": total}


@router.post("", response_model=BookOut, status_code=status.HTTP_201_CREATED)
def admin_create_book(
        data: BookCreate,
        db: Session = Depends(get_db),
        _: object = Depends(require_admin),
    ):
    if not db.get(Category, data.category_id):
        raise HTTPException(status_code=404, detail="Category not found")

    book = Book(
        title=data.title,
        author=data.author,
        description=data.description,
        amount=data.amount,
        category_id=data.category_id,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@router.patch("/{book_id}", response_model=BookOut)
def admin_update_book(
        book_id: int,
        data: BookUpdate,
        db: Session = Depends(get_db),
        _: object = Depends(require_admin),
    ):
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if data.category_id is not None and not db.get(Category, data.category_id):
        raise HTTPException(status_code=404, detail="Category not found")

    for field in ("title", "author", "description", "amount", "category_id"):
        val = getattr(data, field)
        if val is not None:
            setattr(book, field, val)

    db.commit()
    db.refresh(book)
    return book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_book(book_id: int,
        db: Session = Depends(get_db),
        _: object = Depends(require_admin),
    ):
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(book)
    db.commit()
    return None
