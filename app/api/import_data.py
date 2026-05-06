from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.excel_import_service import import_sales_from_excel
from app.services.excel_import_service import import_products_from_excel


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/sales")
async def import_sales(file: UploadFile = File(...), db: Session = Depends(get_db)):
    await import_sales_from_excel(file, db)
    return {"status": "ok", "message": "Sales imported"}


@router.post("/products")
async def import_products(file: UploadFile = File(...), db: Session = Depends(get_db)):
    await import_products_from_excel(file, db)
    return {"status": "ok", "message": "Products imported"}
