from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import model, schems
from database import SessionLocal, engine

model.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency - DB Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# CREATE a product
@app.post("/products/", response_model=schems.Product)
def create_product(product: schems.ProductCreate, db: Session = Depends(get_db)):
    db_product = model.Product(
        name=product.name,
        price=product.price,
        quantity=product.quantity
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


# READ all products
@app.get("/products/", response_model=list[schems.Product])
def get_products(db: Session = Depends(get_db)):
    return db.query(model.Product).all()


# READ single product
@app.get("/products/{product_id}", response_model=schems.Product)
def get_product(product_id: int, db: Session = Depends(get_db)):
    return db.query(model.Product).filter(model.Product.id == product_id).first()


# UPDATE a product
@app.put("/products/{product_id}", response_model=schems.Product)
def update_product(product_id: int, product: schems.ProductCreate, db: Session = Depends(get_db)):
    db_product = db.query(model.Product).filter(model.Product.id == product_id).first()
    db_product.name = product.name
    db_product.price = product.price
    db_product.quantity = product.quantity

    db.commit()
    db.refresh(db_product)
    return db_product


# DELETE a product
@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    db_product = db.query(model.Product).filter(model.Product.id == product_id).first()
    db.delete(db_product)
    db.commit()
    return {"message": "Product deleted"}
