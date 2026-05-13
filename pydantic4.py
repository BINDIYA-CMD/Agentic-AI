from pydantic import BaseModel

class Address(BaseModel):
    city: str
    state: str
    pincode: int

class User(BaseModel):
    name: str
    email: str
    address: Address

user = User(
    name="Priya",
    email="priya@example.com",
    address={
        "city": "Bengaluru",
        "state": "Karnataka",
        "pincode": 560001
    }
)

print(user.address.city)