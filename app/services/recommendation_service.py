from sqlalchemy.orm import Session
from datetime import datetime

from app.models.product import Product
from app.models.analytics import Analytics
from app.models.recommendation import Recommendation


def should_store_on_warehouse(abc: str, xyz: str) -> bool:
    """
    Определяет, стоит ли хранить товар на складе
    """

    # Товары, которые всегда нужно хранить
    if abc == "A" and xyz in ("X", "Y"):
        return True

    # Значимые, но нестабильные — хранить
    if abc == "A" and xyz == "Z":
        return True

    # Средняя значимость, стабильный спрос
    if abc == "B" and xyz == "X":
        return True

    # Всё остальное — кросс-докинг
    return False


# Основная функция генерации рекомендаций
def generate_recommendations(db: Session):
    """
    Формирует рекомендации по закупке:
    - определяет, какие товары хранить на складе
    - рассчитывает объём закупки
    """

    products = db.query(Product).all()
    analytics = {a.product_id: a for a in db.query(Analytics).all()}

    if not products or not analytics:
        return

    # Удаление старых рекомендаций
    db.query(Recommendation).delete()

    for product in products:
        if product.id not in analytics:
            continue

        a = analytics[product.id]

        # Определение стратегии: склад или кросс-докинг
        store = should_store_on_warehouse(a.abc_class, a.xyz_class)

        if not store:
            continue

        # Расчёт объёма закупки
        current_stock = product.stock or 0
        rop = a.reorder_point or 0
        ss = a.safety_stock or 0

        # Если запас выше ROP — закупка не нужна
        if current_stock > rop:
            continue

        # Объём закупки
        recommended_qty = rop + ss - current_stock

        if recommended_qty <= 0:
            continue

        # Создание записи рекомендации
        rec = Recommendation(
            product_id=product.id,
            recommended_qty=recommended_qty,
            created_at=datetime.utcnow(),
            status="new"
        )

        db.add(rec)

    db.commit()
