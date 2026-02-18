from dataclasses import dataclass

@dataclass
class OrderItem:
    item_name: str = ""
    item_price: str = ""
    item_quantity: int = 0
    special_notes = ""


    
    
