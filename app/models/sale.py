from sqlalchemy import Column, Integer, Float, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), index=True)
    month = Column(String(20), index=True)
    quantity = Column(Float)
    cost = Column(Float)

    product = relationship("Product", back_populates="sales")
