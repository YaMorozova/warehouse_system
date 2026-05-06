from sqlalchemy import Column, Integer, Float, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Analytics(Base):
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), unique=True, index=True)

    abc_class = Column(String(5))
    xyz_class = Column(String(5))

    mean_demand = Column(Float)
    std_demand = Column(Float)

    safety_stock = Column(Float)
    reorder_point = Column(Float)

    product = relationship("Product", back_populates="analytics")
