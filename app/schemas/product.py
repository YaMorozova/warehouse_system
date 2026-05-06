from pydantic import BaseModel


class ProductBase(BaseModel):
    article: int | None = None
    name: str | None = None
    brand: str | None = None
    price: float | None = None
    stock: float | None = None
    length: float | None = None
    width: float | None = None
    height: float | None = None
    weight: float | None = None


class ProductCreate(ProductBase):
    pass


class ProductRead(ProductBase):
    id: int

    class Config:
        from_attributes = True
