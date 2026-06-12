from fastapi import FastAPI,HTTPException
from database import SessionLocal,engine,Base
from models import Product,Customer,Order
from schemes import ProductCreate,CustomerCreate,OrderCreate

Base.metadata.create_all(bind=engine)

app=FastAPI()

@app.post("/products")
def add_product(product:ProductCreate):
    db=SessionLocal()

    p=Product(
        name=product.name,
        sku=product.sku,
        price=product.price,
        stock=product.stock
    )

    db.add(p)
    db.commit()
    db.refresh(p)

    return p

@app.get("/products")
def get_products():
    db=SessionLocal()
    return db.query(Product).all()

@app.post("/customers")
def add_customer(customer:CustomerCreate):
    db=SessionLocal()

    c=Customer(
        name=customer.name,
        email=customer.email
    )

    db.add(c)
    db.commit()
    db.refresh(c)

    return c

@app.get("/customers")
def get_customers():
    db=SessionLocal()
    return db.query(Customer).all()

@app.post("/orders")
def create_order(order:OrderCreate):

    db=SessionLocal()

    product=db.query(Product).filter(
        Product.id==order.product_id
    ).first()

    if product.stock<order.quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock"
        )

    product.stock-=order.quantity

    new_order=Order(
        customer_id=order.customer_id,
        product_id=order.product_id,
        quantity=order.quantity
    )

    db.add(new_order)
    db.commit()

    return {"message":"Order Created"}
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@db:5432/inventory"
)

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
from sqlalchemy import Column,Integer,String,Float,ForeignKey
from database import Base

class Product(Base):
    __tablename__="products"

    id=Column(Integer,primary_key=True,index=True)
    name=Column(String)
    sku=Column(String,unique=True)
    price=Column(Float)
    stock=Column(Integer)


class Customer(Base):
    __tablename__="customers"

    id=Column(Integer,primary_key=True,index=True)
    name=Column(String)
    email=Column(String,unique=True)


class Order(Base):
    __tablename__="orders"

    id=Column(Integer,primary_key=True,index=True)
    customer_id=Column(Integer,ForeignKey("customers.id"))
    product_id=Column(Integer,ForeignKey("products.id"))
    quantity=Column(Integer)
from pydantic import BaseModel

class ProductCreate(BaseModel):
    name:str
    sku:str
    price:float
    stock:int

class CustomerCreate(BaseModel):
    name:str
    email:str

class OrderCreate(BaseModel):
    customer_id:int
    product_id:int
    quantity:int