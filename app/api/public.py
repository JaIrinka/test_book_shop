from mmap import PAGESIZE

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.db.models import Category, Book
from app.schemas.public import CategoryOut, BookDetail, BookOut, PaginatedBooks
from app.api.deps import get_db

router = APIRouter(tags=["public"])
PAGE_SIZE = 100
MAX_PAGE_SIZE = 100


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.execute(select(Category).order_by(Category.name)).scalars().all()


@router.get("/books", response_model=PaginatedBooks)
def list_books(
        db: Session = Depends(get_db),
        page: int = Query(1, ge=1),
        size: int = Query(PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
        category: str | None = Query(None),
        sort: str = Query("title", pattern="^(price|title)$"),
        order: str = Query("asc", pattern="^(asc|desc)$"),
):
    stmt = select(Book)
    if category:
        stmt = stmt.join(Category).where(Category.slug == category)

    sort_col = Book.amount if sort == "price" else Book.title
    sort_expr = sort_col.desc() if order == "desc" else sort_col.asc()

    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    books = db.execute(stmt.order_by(sort_expr).offset((page - 1) * size).limit(size)).scalars().all()
    return {"items": books, "page": page, "size": size, "total": total}


@router.get("/books/{book_id}", response_model=BookDetail)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.get("/search", response_model=PaginatedBooks)
def search_books(
    q: str,
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    sort: str = Query("title", pattern="^(price|title)$"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
):
    stmt = select(Book).where(
        (Book.title.ilike(f"%{q}%")) | (Book.author.ilike(f"%{q}%"))
    )

    sort_col = Book.amount if sort == "price" else Book.title
    sort_expr = sort_col.desc() if order == "desc" else sort_col.asc()

    total = db.scalar(select(func.count()).select_from(stmt.subquery()))

    stmt = stmt.order_by(sort_expr).offset((page - 1) * size).limit(size)
    items = db.execute(stmt).scalars().all()

    return {"items": items, "page": page, "size": size, "total": total}