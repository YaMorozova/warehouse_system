from app.database import SessionLocal
from app.models.sale import Sale
from app.schemas.sale import SaleCreate, SaleRead

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.product import Product


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/")
def get_sales(
    page: int = 1,
    limit: int = 50,
    search: str | None = None,
    month: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Sale, Product.name.label("product_name")).join(Product, Sale.product_id == Product.id)

    # Поиск по названию
    if search:
        # s = search.lower()
        query = query.filter(Product.name.like(f"%{search}%"))

    # Фильтр по месяцу
    if month:
        query = query.filter(Sale.month == month)

    # Пагинация
    total = query.count()
    items = query.offset((page - 1) * limit).limit(limit).all()

    result = [
        {
            "id": sale.id,
            "product_id": sale.product_id,
            "product_name": product_name,
            "month": sale.month,
            "quantity": sale.quantity,
            "cost": sale.cost
        }
        for sale, product_name in items
    ]

    return {"items": result, "total": total}


@router.post("/", response_model=SaleRead)
def create_sale(sale_in: SaleCreate, db: Session = Depends(get_db)):
    sale = Sale(**sale_in.model_dump())
    db.add(sale)
    db.commit()
    db.refresh(sale)
    return sale
