from fastapi import FastAPI, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import List
from database import engine, get_session
from models import SQLModel, Product, Order, OrderItem
from schemas import (
    ProductCreate, ProductRead, 
    OrderCreate, OrderRead, OrderReadWithProduct, OrderPagination
)

app = FastAPI(title="Sistema de Órdenes API")

@app.on_event("startup")
def on_startup():
    # Inicializa las tablas al arrancar el servidor
    SQLModel.metadata.create_all(engine)


# --- RUTAS DE PRODUCTOS ---
@app.post("/products", response_model=ProductRead)
def create_product(product: ProductCreate, session: Session = Depends(get_session)):
    db_product = Product(**product.dict())
    session.add(db_product)
    session.commit()
    session.refresh(db_product)
    return db_product


# --- RUTAS DE ÓRDENES ---
@app.post("/orders", response_model=OrderRead)
def create_order(order: OrderCreate, session: Session = Depends(get_session)):
    # Inicializa la orden vacía
    db_order = Order(user_email=order.user_email)
    session.add(db_order)
    
    total_amount = 0.0
    
    # Valida y procesa cada producto en la orden
    for item in order.items:
        product = session.get(Product, item.product_id)
        if not product:
            # Automáticamente hace rollback del UnitOfWork (Dependencia) al lanzar la excepción HTTP
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        
        # Calcular el monto de cada producto y sumarlo al total
        total_amount += product.price * item.quantity
        
        # Relacionar el OrderItem
        db_item = OrderItem(
            order=db_order,
            product_id=product.id,
            quantity=item.quantity,
            unit_price=product.price
        )
        session.add(db_item)
    
    # Asignar el total calculado en backend y guardar todo junto (Transaccionalidad)
    db_order.total_amount = total_amount
    session.commit()
    session.refresh(db_order)
    
    return db_order


@app.get("/orders/{order_id}", response_model=OrderReadWithProduct)
def get_order(order_id: int, session: Session = Depends(get_session)):
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Orden no encontrada")
    return order


@app.get("/orders", response_model=OrderPagination)
def get_orders(
    offset: int = Query(0, ge=0),
    limit: int = Query(10, gt=0, le=100),
    session: Session = Depends(get_session)
):
    # Calcula el total de registros en DB para la paginación
    total_query = select(func.count(Order.id))
    total_records = session.exec(total_query).one()
    
    # Obtiene los registros paginados
    orders_query = select(Order).offset(offset).limit(limit)
    orders = session.exec(orders_query).all()
    
    return {"total": total_records, "data": orders}
