from app.database import SessionLocal
from app.services.recommendation_service import generate_recommendations
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.recommendation import Recommendation
from app.models.product import Product


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@router.get("/")
def get_recommendations(
    page: int = 1,
    limit: int = 50,
    brand: str | None = None,
    sort: str | None = None,
    order: str = "asc",
    db: Session = Depends(get_db)
):
    query = (
        db.query(
            Recommendation.id,
            Recommendation.product_id,
            Product.name.label("product_name"),
            Product.brand.label("brand"),
            Recommendation.recommended_qty,
            Recommendation.created_at,
            Recommendation.status
        )
        .join(Product, Recommendation.product_id == Product.id)
    )

    # Фильтр по бренду
    if brand:
        query = query.filter(Product.brand == brand)

    # Сортировка
    if sort == "recommended_qty":
        column = Recommendation.recommended_qty
        query = query.order_by(column.asc() if order == "asc" else column.desc())

    elif sort == "created_at":
        column = Recommendation.created_at
        query = query.order_by(column.asc() if order == "asc" else column.desc())

    # Пагинация
    total = query.count()
    rows = query.offset((page - 1) * limit).limit(limit).all()

    items = [
        {
            "id": r.id,
            "product_id": r.product_id,
            "product_name": r.product_name,
            "brand": r.brand,
            "recommended_qty": r.recommended_qty,
            "created_at": r.created_at,
            "status": r.status,
        }
        for r in rows
    ]

    return {"items": items, "total": total}

@router.get("/brands")
def get_recommendation_brands(db: Session = Depends(get_db)):
    brands = (
        db.query(Product.brand)
        .join(Recommendation, Recommendation.product_id == Product.id)
        .distinct()
        .all()
    )
    return [b[0] for b in brands]

@router.patch("/{rec_id}/status")
def update_recommendation_status(
    rec_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    rec = db.query(Recommendation).filter(Recommendation.id == rec_id).first()

    if not rec:
        return {"error": "Recommendation not found"}

    rec.status = status
    db.commit()
    db.refresh(rec)

    return {"message": "Status updated", "status": rec.status}

@router.post("/generate")
def generate(db: Session = Depends(get_db)):
    """
    Расчёт рекомендаций по закупке:
    - определение товаров для склада
    - расчёт объёма закупки
    """
    generate_recommendations(db)
    return {"status": "ok", "message": "Recommendations generated"}
