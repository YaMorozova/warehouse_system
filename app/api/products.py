from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductRead


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/")
def get_products(
    page: int = 1,
    limit: int = 50,
    search: str | None = None,
    brand: str | None = None,
    sort: str | None = None,
    order: str = "asc",
    db: Session = Depends(get_db)
):
    query = db.query(Product)

    # Поиск по названию
    if search:
        query = query.filter(Product.name.like(f"%{search}%"))
        # query = query.filter(func.lower(Product.name).like(f"%{search.lower()}%"))

    # Фильтр по бренду
    if brand:
        query = query.filter(Product.brand == brand)

    # Сортировка
    if sort:
        column = getattr(Product, sort)
        query = query.order_by(column.asc() if order == "asc" else column.desc())

    # Пагинация
    total = query.count()
    items = query.offset((page - 1) * limit).limit(limit).all()

    return {"items": items, "total": total}


@router.get("/brands")
def get_brands(db: Session = Depends(get_db)):
    brands = db.query(Product.brand).distinct().all()
    return [b[0] for b in brands if b[0]]


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/", response_model=ProductRead)
def create_product(product_in: ProductCreate, db: Session = Depends(get_db)):
    product = Product(**product_in.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
