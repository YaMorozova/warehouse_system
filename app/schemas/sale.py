from pydantic import BaseModel


class SaleBase(BaseModel):
    product_id: int
    month: str
    quantity: float
    cost: float | None = None


class SaleCreate(SaleBase):
    pass


class SaleRead(SaleBase):
    id: int

    class Config:
        from_attributes = True
