from pydantic import BaseModel, ValidationError

class Product(BaseModel):
    id: int
    name: str
    price: float

try:
    product = Product(id=1, name="Laptop", price="jj")
    print(product)
    
except ValidationError as e:
    print(e)