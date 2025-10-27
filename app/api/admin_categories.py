from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.api.deps import get_db, require_admin
from app.db.models import Category
from app.schemas.admin import CategoryCreate, CategoryUpdate
from app.schemas.public import CategoryOut

router = APIRouter(prefix="/admin/categories", tags=["admin:categories"])


@router.get("", response_model=list[CategoryOut])
def admin_list_categories(
        db: Session = Depends(get_db),
        _: object = Depends(require_admin),
):
    return db.execute(select(Category).order_by(Category.name)).scalars().all()


@router.post("", response_model=CategoryOut, status_code=201)
def admin_create_category(
        data: CategoryCreate,
        db: Session = Depends(get_db),
        _: object = Depends(require_admin),
):
    cat = Category(name=data.name, slug=data.slug)
    db.add(cat)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Category with this slug already exists")
    db.refresh(cat)
    return cat


@router.patch("/{category_id}", response_model=CategoryOut)
def admin_update_category(
        category_id: int,
        data: CategoryUpdate,
        db: Session = Depends(get_db),
        _: object = Depends(require_admin),
):
    cat = db.get(Category, category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")

    if data.name is not None:
        cat.name = data.name
    if data.slug is not None:
        cat.slug = data.slug

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Category with this slug already exists")
    db.refresh(cat)
    return cat


@router.delete("/{category_id}", status_code=204)
def admin_delete_category(
        category_id: int,
        db: Session = Depends(get_db),
        _: object = Depends(require_admin),
    ):
    cat = db.get(Category, category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    db.delete(cat)
    db.commit()
    return None
