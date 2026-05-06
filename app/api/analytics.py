from app.database import SessionLocal
from app.services.analytics_service import run_full_analytics
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from app.models.analytics import Analytics
from app.models.product import Product


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/")
def get_analytics(
    page: int = 1,
    limit: int = 50,
    search: str | None = None,
    sort: str | None = None,
    order: str = "asc",
    db: Session = Depends(get_db)
):
    # JOIN с продуктами
    query = (
        db.query(
            Analytics.id,
            Analytics.product_id,
            Product.name.label("product_name"),
            Analytics.abc_class,
            Analytics.xyz_class,
            Analytics.mean_demand,
            Analytics.std_demand,
            Analytics.safety_stock,
            Analytics.reorder_point
        )
        .join(Product, Analytics.product_id == Product.id)
    )

    # Поиск по названию товара
    if search:
        s = search.lower()
        query = query.filter(func.lower(Product.name).like(f"%{s}%"))

    # Сортировка
    if sort == "abc_class":
        # A → B → C
        order_expr = case(
            (Analytics.abc_class == "A", 1),
            (Analytics.abc_class == "B", 2),
            (Analytics.abc_class == "C", 3),
            else_=4
        )
        query = query.order_by(order_expr.asc() if order == "asc" else order_expr.desc())

    elif sort == "xyz_class":
        # X → Y → Z
        order_expr = case(
            (Analytics.xyz_class == "X", 1),
            (Analytics.xyz_class == "Y", 2),
            (Analytics.xyz_class == "Z", 3),
            else_=4
        )
        query = query.order_by(order_expr.asc() if order == "asc" else order_expr.desc())

    elif sort:
        # Обычная сортировка по числовым полям
        column = getattr(Analytics, sort, None)
        if column is not None:
            query = query.order_by(column.asc() if order == "asc" else column.desc())

    # Пагинация
    total = query.count()
    rows = query.offset((page - 1) * limit).limit(limit).all()

    items = [
        {
            "id": r.id,
            "product_id": r.product_id,
            "product_name": r.product_name,
            "abc_class": r.abc_class,
            "xyz_class": r.xyz_class,
            "mean_demand": r.mean_demand,
            "std_demand": r.std_demand,
            "safety_stock": r.safety_stock,
            "reorder_point": r.reorder_point,
        }
        for r in rows
    ]
    return {"items": items, "total": total}


@router.post("/run")
def run_analytics(db: Session = Depends(get_db)):
    """
    Запуск ABC и XYZ анализа и расчёта SS и ROP
    """
    run_full_analytics(db)
    return {"status": "ok", "message": "Analytics updated"}
