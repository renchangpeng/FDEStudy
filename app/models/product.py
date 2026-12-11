from sqlalchemy import String, Integer, Float, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

class Product(Base):
    __tablename__ = "product"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    brand: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    promotion_price: Mapped[float] = mapped_column(Float, nullable=True,default=None)
    sales: Mapped[float] = mapped_column(Float, nullable=True,default=0)
    stock: Mapped[int] = mapped_column(Integer, default=0)
    category: Mapped[str] = mapped_column(String(100), default="其他")
    description: Mapped[str] = mapped_column(String(500), default=None)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False)
