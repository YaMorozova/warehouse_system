from pydantic import BaseModel


class AnalyticsRead(BaseModel):
    id: int
    product_id: int

    abc_class: str | None = None
    xyz_class: str | None = None

    mean_demand: float | None = None
    std_demand: float | None = None

    safety_stock: float | None = None
    reorder_point: float | None = None

    class Config:
        from_attributes = True
