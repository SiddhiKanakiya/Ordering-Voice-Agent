from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.customer import Customer

class CustomerDatabaseService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_user(self, customer_name: str, customer_contactNo: str, customer_email: str, customer_address: str):
        new_caller= Customer(customer_name=customer_name, customer_contactNo=customer_contactNo, customer_email=customer_email, customer_address = customer_address)
        self.db.add(new_caller)
        await self.db.commit()
        return new_caller
    
        
    async def check_if_user_exsists(self, customer_contactNo: str = None, customer_email: str = None):

        if customer_contactNo is None and customer_email is None:
            return None

        stmt = select(Customer)

        if customer_contactNo is not None:
            stmt = stmt.where(Customer.customer_contactNo == customer_contactNo)

        if customer_email is not None:
            stmt = stmt.where(Customer.customer_email == customer_email)

        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()