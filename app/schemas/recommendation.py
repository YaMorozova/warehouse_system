from pydantic import BaseModel
from datetime import datetime


class RecommendationRead(BaseModel):
    id: int
    product_id: int
    recommended_qty: float
    created_at: datetime
    status: str

    class Config:
        from_attributes = True
