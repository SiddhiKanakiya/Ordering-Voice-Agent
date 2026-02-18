from dataclasses import dataclass
from order_item import OrderItem
from typing import List
from customer import Customer

@dataclass
class Orders:
    customer: Customer
    order_items: List[OrderItem]
    delivery_address: str
    total_amount:float
        