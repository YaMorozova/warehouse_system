from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), index=True)

    recommended_qty = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), default="new")

    product = relationship("Product", back_populates="recommendations")
