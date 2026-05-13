# its used for structured output and format for its LLM output its library used like json to normal struct
# structurised format
from pydantic import BaseModel

class Product(BaseModel):
    id: int
    name: str
    price: float
    in_stock: bool

product = Product(
    id=101,
    name="Laptop",
    price=55000.50,
    in_stock=True
)

print(product.name)
print(product.price)