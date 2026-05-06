from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    article = Column(Integer, index=True)
    name = Column(String(255))
    brand = Column(String(255))
    price = Column(Float)
    stock = Column(Float)
    length = Column(Float)
    width = Column(Float)
    height = Column(Float)
    weight = Column(Float)

    sales = relationship("Sale", back_populates="product")
    analytics = relationship("Analytics", back_populates="product", uselist=False)
    recommendations = relationship("Recommendation", back_populates="product")
