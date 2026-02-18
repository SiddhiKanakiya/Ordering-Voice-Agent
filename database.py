from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Replace with your actual MySQL credentials
# Format: mysql+aiomysql://user:password@host:port/dbname
DATABASE_URL = "mysql+aiomysql://root:Siddhi@localhost:3306/OrderingAgent"

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

engine = create_async_engine(DATABASE_URL, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(autocommit=False, autoflush=False, bind=engine, class_=AsyncSession)

class Base(DeclarativeBase):
    pass

# Utility function to get a DB session
async def get_db():
    async with AsyncSessionLocal() as db:
        yield db
    try:
        yield db
    finally:
        db.close()