from dataclasses import dataclass

@dataclass
class Address:
    room_numer:str
    building_name:str
    street1:str
    city:str
    country:str
    pincode:int
    
