from pydantic import BaseModel
from typing import Optional

class Customer(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    is_premium: bool = False

customer = Customer(
    name="Neha",
    email="neha@example.com"
)

print(customer)