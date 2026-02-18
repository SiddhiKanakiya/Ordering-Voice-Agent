from sqlalchemy import String, Integer
from database import Base
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Customer(Base):
    __tablename__ = "customer"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_name: Mapped[str] = mapped_column(String(30))
    customer_contactNo: Mapped[str] = mapped_column(String(30), unique = True)
    customer_email: Mapped[str] = mapped_column(String(30), unique=True)
    customer_address: Mapped[str] = mapped_column(String(30))