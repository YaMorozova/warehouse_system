import pandas as pd
from sqlalchemy.orm import Session
from app.models.product import Product
from app.models.sale import Sale
from io import BytesIO


MONTHS = [
    ("Январь", "Кол-во деталей Январь", "Закупочная стоимость Январь"),
    ("Февраль", "Кол-во деталей Февраль", "Закупочная стоимость Февраль"),
    ("Март", "Кол-во деталей Март", "Закупочная стоимость Март"),
    ("Апрель", "Кол-во деталей Апрель", "Закупочная стоимость Апрель"),
    ("Май", "Кол-во деталей Май", "Закупочная стоимость Май"),
    ("Июнь", "Кол-во деталей Июнь", "Закупочная стоимость Июнь"),
    ("Июль", "Кол-во деталей Июль", "Закупочная стоимость Июль"),
    ("Август", "Кол-во деталей Август", "Закупочная стоимость Август"),
    ("Сентябрь", "Кол-во деталей Сентябрь", "Закупочная стоимость Сентябрь"),
    ("Октябрь", "Кол-во деталей Октябрь", "Закупочная стоимость Октябрь"),
    ("Ноябрь", "Кол-во деталей Ноябрь", "Закупочная стоимость Ноябрь"),
    ("Декабрь", "Кол-во деталей Декабрь", "Закупочная стоимость Декабрь"),
]


async def import_sales_from_excel(file, db: Session):
    content = await file.read()
    df = pd.read_excel(BytesIO(content))

    # Проверка наличия обязательных колонок
    if "Артикул" not in df.columns:
        raise ValueError("В файле отсутствует колонка 'Артикул'")

    for _, row in df.iterrows():
        article = row["Артикул"]

        # Нахождение товара по артикулу
        product = db.query(Product).filter(Product.article == article).first()
        if not product:
            continue

        # Преобразование широкой таблицы в длинную
        for month_name, qty_col, cost_col in MONTHS:
            if qty_col not in df.columns:
                continue

            quantity = row.get(qty_col, 0)
            cost = row.get(cost_col, 0)

            if pd.isna(quantity) or quantity == 0:
                continue  # нет продаж в этом месяце

            sale = Sale(
                product_id=product.id,
                month=month_name,
                quantity=float(quantity),
                cost=float(cost) if not pd.isna(cost) else 0
            )

            db.add(sale)

    db.commit()


async def import_products_from_excel(file, db: Session):
    content = await file.read()
    df = pd.read_excel(BytesIO(content))

    required_columns = {
        "Артикул",
        "Наименование товара",
        "Бренд",
        "цена",
        "Остаток",
        "Длина",
        "Ширина",
        "Высота",
        "Вес"
    }

    if not required_columns.issubset(df.columns):
        raise ValueError("Некорректный формат файла товаров")

    for _, row in df.iterrows():
        article = row["Артикул"]

        # Проверка, есть ли товар в базе
        product = db.query(Product).filter(Product.article == article).first()

        if product:
            # Обновление существующего товара
            product.name = row["Наименование товара"]
            product.brand = row["Бренд"]
            product.price = float(row["цена"])
            product.stock = float(row["Остаток"])
            product.length = float(row["Длина"])
            product.width = float(row["Ширина"])
            product.height = float(row["Высота"])
            product.weight = float(row["Вес"])
        else:
            # Создание нового товара
            new_product = Product(
                article=article,
                name=row["Наименование товара"],
                brand=row["Бренд"],
                price=float(row["цена"]),
                stock=float(row["Остаток"]),
                length=float(row["Длина"]),
                width=float(row["Ширина"]),
                height=float(row["Высота"]),
                weight=float(row["Вес"])
            )
            db.add(new_product)

    db.commit()
