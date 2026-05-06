import pandas as pd
import numpy as np
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.sale import Sale
from app.models.analytics import Analytics


def calculate_abc_class(total_sales: float, quantiles: dict) -> str:
    """
    Присваивает ABC-класс на основе кумулятивной доли продаж
    """
    if total_sales >= quantiles["A"]:
        return "A"
    elif total_sales >= quantiles["B"]:
        return "B"
    return "C"

def get_abc_class(cum):
    """
    ABC-класс
    """
    if cum <= 0.8:
        return "A"
    elif cum <= 0.95:
        return "B"
    return "C"


def calculate_xyz_class(std: float, mean: float) -> str:
    """
    XYZ-класс на основе коэффициента вариации
    """
    if mean == 0:
        return "Z"

    cv = std / mean

    if cv <= 0.3:
        return "X"
    elif cv <= 0.7:
        return "Y"
    return "Z"


# Основная функция аналитики
def run_full_analytics(db: Session):
    """
    Выполняет полный ABC-XYZ анализ + расчёт SS и ROP.
    """

    # Загрузка данных из БД
    products = db.query(Product).all()
    sales = db.query(Sale).all()

    if not products or not sales:
        return

    # Преобразование продаж в DataFrame
    df_sales = pd.DataFrame([{
        "product_id": s.product_id,
        "month": s.month,
        "quantity": s.quantity
    } for s in sales])

    # Группировка продаж по товарам
    grouped = df_sales.groupby("product_id")["quantity"]

    counts = grouped.count()
    mean_demand = grouped.mean()
    # std_demand = grouped.std().fillna(0)
    std_demand = grouped.std(ddof=0).fillna(0)
    total_sales = grouped.sum()

    # ABC-анализ
    total_sum = total_sales.sum()
    share = total_sales / total_sum

    sorted_share = share.sort_values(ascending=False)
    cumulative = sorted_share.cumsum()

    # Словарь: product_id → cumulative share
    cumulative_map = cumulative.to_dict()

    # Расчёт ABC/XYZ + SS + ROP
    for product in products:
        pid = product.id

        if pid not in mean_demand:
            continue

        mean_val = float(mean_demand[pid])
        std_val = float(std_demand[pid])
        total_val = float(total_sales[pid])

        # ABC
        cum_val = cumulative_map[pid]
        abc_class = get_abc_class(cum_val)

        # XYZ
        count_val = int(counts[pid])

        if count_val < 3:
            xyz_class = "Z"
        elif mean_val < 1:
            xyz_class = "Z"
        else:
            xyz_class = calculate_xyz_class(std_val, mean_val)

        # Расчёт SS и ROP
        L = 2 / 30  # lead time = 2 дня
        Z = 1.65    # уровень сервиса 95%

        sigma_L = std_val * np.sqrt(L)
        safety_stock = Z * sigma_L
        reorder_point = mean_val * L + safety_stock

        # Сохранение в БД
        existing = db.query(Analytics).filter(Analytics.product_id == pid).first()

        if existing:
            existing.abc_class = abc_class
            existing.xyz_class = xyz_class
            existing.mean_demand = mean_val
            existing.std_demand = std_val
            existing.safety_stock = safety_stock
            existing.reorder_point = reorder_point
        else:
            new_row = Analytics(
                product_id=pid,
                abc_class=abc_class,
                xyz_class=xyz_class,
                mean_demand=mean_val,
                std_demand=std_val,
                safety_stock=safety_stock,
                reorder_point=reorder_point
            )
            db.add(new_row)

    db.commit()
