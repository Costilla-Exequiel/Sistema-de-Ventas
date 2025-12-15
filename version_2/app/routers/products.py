from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import database, schemas, crud, auth

router = APIRouter(
    prefix="/products",
    tags=["Products"],
    dependencies=[Depends(auth.get_current_user)]
)

@router.post("/", response_model=schemas.Product)
def create_product(product: schemas.ProductCreate, db: Session = Depends(database.get_db)):
    """Crear producto con código interno automático y precios"""
    # Verificar si ya existe producto con ese barcode
    if product.barcode:
        db_product = crud.get_product_by_code(db, code=product.barcode)
        if db_product:
            raise HTTPException(status_code=400, detail="Producto con este código ya existe")
    return crud.create_product(db=db, product=product)

@router.get("/", response_model=List[schemas.Product])
def read_products(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    """Listar todos los productos"""
    products = crud.get_products(db, skip=skip, limit=limit)
    return products

@router.get("/search", response_model=List[schemas.Product])
def search_products(q: str, db: Session = Depends(database.get_db)):
    """Buscar productos por código o nombre"""
    return crud.search_products(db, query=q)

@router.get("/low-stock", response_model=List[schemas.Product])
def get_low_stock_products(db: Session = Depends(database.get_db)):
    """Obtener productos con stock bajo"""
    return crud.get_low_stock_products(db)

@router.get("/code/{code}", response_model=schemas.Product)
def read_product_by_code(code: str, db: Session = Depends(database.get_db)):
    """Buscar producto por internal_code, barcode o barcode_alt"""
    db_product = crud.get_product_by_code(db, code=code)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return db_product

@router.get("/{product_id}", response_model=schemas.Product)
def read_product(product_id: int, db: Session = Depends(database.get_db)):
    """Obtener producto por ID"""
    db_product = crud.get_product(db, product_id=product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return db_product

@router.put("/{product_id}", response_model=schemas.Product)
def update_product(product_id: int, product: schemas.ProductUpdate, db: Session = Depends(database.get_db)):
    """Actualizar producto"""
    db_product = crud.update_product(db, product_id=product_id, product=product)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return db_product

@router.delete("/{product_id}", response_model=schemas.Product)
def delete_product(product_id: int, db: Session = Depends(database.get_db)):
    """Eliminar producto"""
    db_product = crud.delete_product(db, product_id=product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return db_product

# Gestión de precios
@router.put("/{product_id}/price/{price_list_id}")
def update_product_price(
    product_id: int, 
    price_list_id: int, 
    new_price: float, 
    db: Session = Depends(database.get_db)
):
    """Actualizar precio de producto en una lista específica"""
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    price_list = crud.get_price_list(db, price_list_id)
    if not price_list:
        raise HTTPException(status_code=404, detail="Lista de precios no encontrada")
    
    updated_price = crud.update_product_price(db, product_id, price_list_id, new_price)
    return {"message": "Precio actualizado", "price": updated_price.price}

# Gestión de combos
@router.post("/{product_id}/components")
def create_combo_components(
    product_id: int,
    components: List[schemas.ProductCombinationCreate],
    db: Session = Depends(database.get_db)
):
    """Definir componentes de un combo"""
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    if not product.is_combinable:
        raise HTTPException(status_code=400, detail="El producto no está marcado como combinable")
    
    crud.create_combo(db, product_id, components)
    return {"message": "Combo creado exitosamente"}

@router.get("/{product_id}/components", response_model=List[schemas.ProductCombination])
def get_combo_components(product_id: int, db: Session = Depends(database.get_db)):
    """Obtener componentes de un combo"""
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    return crud.get_combo_components(db, product_id)

# Gestión de ingredientes
@router.post("/{product_id}/ingredients")
def create_product_ingredients(
    product_id: int,
    ingredients: List[schemas.ProductIngredientCreate],
    db: Session = Depends(database.get_db)
):
    """Asociar ingredientes a un producto"""
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    crud.create_product_ingredients(db, product_id, ingredients)
    return {"message": "Ingredientes asociados exitosamente"}

@router.get("/{product_id}/ingredients", response_model=List[schemas.ProductIngredient])
def get_product_ingredients(product_id: int, db: Session = Depends(database.get_db)):
    """Obtener ingredientes de un producto"""
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    return crud.get_product_ingredients(db, product_id)
