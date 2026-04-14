from pydantic import BaseModel, Field
from typing import List

# --- PRODUCTS ---
class ProductCreate(BaseModel):
    name: str
    price: float

class ProductRead(BaseModel):
    id: int
    name: str
    price: float

# --- ORDER ITEMS ---
class OrderItemCreate(BaseModel):
    product_id: int
    # Validación: la cantidad debe ser mayor a 0 para que coincida con el caso de prueba esperado
    quantity: int = Field(gt=0, description="Input should be greater than 0")

class OrderItemRead(BaseModel):
    product_id: int
    quantity: int
    unit_price: float

class OrderItemWithProductRead(BaseModel):
    quantity: int
    unit_price: float
    product: ProductRead  # Se asocia el schema del producto anidado

# --- ORDERS ---
class OrderCreate(BaseModel):
    user_email: str
    items: List[OrderItemCreate]

class OrderRead(BaseModel):
    id: int
    user_email: str
    total_amount: float
    items: List[OrderItemRead]

class OrderReadWithProduct(BaseModel):
    id: int
    user_email: str
    total_amount: float
    items: List[OrderItemWithProductRead]

# --- PAGINATION ---
class OrderPagination(BaseModel):
    total: int
    data: List[OrderRead]
