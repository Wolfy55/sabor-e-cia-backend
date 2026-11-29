from sqlalchemy import String, Integer, Boolean, ForeignKey
from sqlalchemy import Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from decimal import Decimal
from app.db.database import Base

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )
    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False
    )
    description: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )
    image: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    available: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id"),
        nullable=False
    )
    category = relationship(
        "Category",
        back_populates="products"
    )