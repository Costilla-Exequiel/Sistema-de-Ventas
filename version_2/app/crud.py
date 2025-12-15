from sqlalchemy.orm import Session
from sqlalchemy import or_
from . import models, schemas
from .utils import get_password_hash, verify_password
from datetime import datetime
from typing import Optional, List

# User
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(username=user.username, password_hash=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Category
def get_categories(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Category).offset(skip).limit(limit).all()

def get_category(db: Session, category_id: int):
    return db.query(models.Category).filter(models.Category.id == category_id).first()

def get_category_tree(db: Session):
    """Retorna categorías principales con sus subcategorías"""
    return db.query(models.Category).filter(models.Category.parent_id == None).all()

def create_category(db: Session, category: schemas.CategoryCreate):
    db_category = models.Category(**category.dict())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

def update_category(db: Session, category_id: int, category: schemas.CategoryUpdate):
    db_category = get_category(db, category_id)
    if not db_category:
        return None
    update_data = category.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_category, key, value)
    db.commit()
    db.refresh(db_category)
    return db_category

def delete_category(db: Session, category_id: int):
    db_category = get_category(db, category_id)
    if db_category:
        db.delete(db_category)
        db.commit()
    return db_category

# PriceList
def get_price_lists(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.PriceList).offset(skip).limit(limit).all()

def get_price_list(db: Session, price_list_id: int):
    return db.query(models.PriceList).filter(models.PriceList.id == price_list_id).first()

def get_default_price_list(db: Session):
    return db.query(models.PriceList).filter(models.PriceList.is_default == True).first()

def create_price_list(db: Session, price_list: schemas.PriceListCreate):
    # Si se marca como default, desmarcar otros
    if price_list.is_default:
        db.query(models.PriceList).update({"is_default": False})
    
    db_price_list = models.PriceList(**price_list.dict())
    db.add(db_price_list)
    db.commit()
    db.refresh(db_price_list)
    return db_price_list

def update_price_list(db: Session, price_list_id: int, price_list: schemas.PriceListUpdate):
    db_price_list = get_price_list(db, price_list_id)
    if not db_price_list:
        return None
    
    update_data = price_list.dict(exclude_unset=True)
    
    # Si se marca como default, desmarcar otros
    if update_data.get("is_default"):
        db.query(models.PriceList).filter(models.PriceList.id != price_list_id).update({"is_default": False})
    
    for key, value in update_data.items():
        setattr(db_price_list, key, value)
    db.commit()
    db.refresh(db_price_list)
    return db_price_list

# ProductLocation
def get_locations(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.ProductLocation).offset(skip).limit(limit).all()

def get_location(db: Session, location_id: int):
    return db.query(models.ProductLocation).filter(models.ProductLocation.id == location_id).first()

def create_location(db: Session, location: schemas.ProductLocationCreate):
    db_location = models.ProductLocation(**location.dict())
    db.add(db_location)
    db.commit()
    db.refresh(db_location)
    return db_location

def update_location(db: Session, location_id: int, location: schemas.ProductLocationUpdate):
    db_location = get_location(db, location_id)
    if not db_location:
        return None
    update_data = location.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_location, key, value)
    db.commit()
    db.refresh(db_location)
    return db_location

# Product
def generate_internal_code(db: Session) -> str:
    """Genera código interno único INT-XXXXXX"""
    last_product = db.query(models.Product).filter(
        models.Product.internal_code.like("INT-%")
    ).order_by(models.Product.internal_code.desc()).first()
    
    if last_product:
        try:
            last_number = int(last_product.internal_code.split("-")[1])
            new_number = last_number + 1
        except:
            new_number = 1
    else:
        new_number = 1
    
    return f"INT-{new_number:06d}"

def get_product(db: Session, product_id: int):
    return db.query(models.Product).filter(models.Product.id == product_id).first()

def get_product_by_code(db: Session, code: str):
    """Busca producto por internal_code, barcode o barcode_alt"""
    return db.query(models.Product).filter(
        or_(
            models.Product.internal_code == code,
            models.Product.barcode == code,
            models.Product.barcode_alt == code
        )
    ).first()

def get_products(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Product).offset(skip).limit(limit).all()

def search_products(db: Session, query: str):
    """Búsqueda flexible por código o nombre"""
    search_pattern = f"%{query}%"
    return db.query(models.Product).filter(
        or_(
            models.Product.internal_code.like(search_pattern),
            models.Product.barcode.like(search_pattern),
            models.Product.barcode_alt.like(search_pattern),
            models.Product.name.like(search_pattern)
        )
    ).all()

def create_product(db: Session, product: schemas.ProductCreate):
    """Crea producto con código interno automático y precios"""
    # Generar código interno
    internal_code = product.barcode or generate_internal_code(db)
    
    # Crear producto
    product_data = product.dict(exclude={"prices"})
    db_product = models.Product(internal_code=internal_code, **product_data)
    db.add(db_product)
    db.flush()  # Para obtener el ID
    
    # Crear precios
    for price_data in product.prices:
        db_price = models.ProductPrice(
            product_id=db_product.id,
            **price_data.dict()
        )
        db.add(db_price)
    
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(db: Session, product_id: int, product: schemas.ProductUpdate):
    db_product = get_product(db, product_id)
    if not db_product:
        return None
    update_data = product.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return db_product

def delete_product(db: Session, product_id: int):
    db_product = get_product(db, product_id)
    if db_product:
        db.delete(db_product)
        db.commit()
    return db_product

def get_product_price(db: Session, product_id: int, price_list_id: int) -> float:
    """Obtiene precio de producto según lista"""
    price = db.query(models.ProductPrice).filter(
        models.ProductPrice.product_id == product_id,
        models.ProductPrice.price_list_id == price_list_id
    ).first()
    
    if not price:
        # Buscar en lista por defecto
        default_list = get_default_price_list(db)
        if default_list:
            price = db.query(models.ProductPrice).filter(
                models.ProductPrice.product_id == product_id,
                models.ProductPrice.price_list_id == default_list.id
            ).first()
    
    return price.price if price else 0.0

def update_product_price(db: Session, product_id: int, price_list_id: int, new_price: float):
    """Actualiza precio de producto en una lista"""
    price = db.query(models.ProductPrice).filter(
        models.ProductPrice.product_id == product_id,
        models.ProductPrice.price_list_id == price_list_id
    ).first()
    
    if price:
        price.price = new_price
    else:
        price = models.ProductPrice(
            product_id=product_id,
            price_list_id=price_list_id,
            price=new_price
        )
        db.add(price)
    
    db.commit()
    db.refresh(price)
    return price

# ProductCombination
def create_combo(db: Session, combo_product_id: int, components: List[schemas.ProductCombinationCreate]):
    """Crea combo con componentes"""
    for component in components:
        db_combo = models.ProductCombination(
            combo_product_id=combo_product_id,
            **component.dict()
        )
        db.add(db_combo)
    db.commit()
    return True

def get_combo_components(db: Session, combo_product_id: int):
    """Obtiene componentes de un combo"""
    return db.query(models.ProductCombination).filter(
        models.ProductCombination.combo_product_id == combo_product_id
    ).all()

# ProductIngredient
def create_product_ingredients(db: Session, final_product_id: int, ingredients: List[schemas.ProductIngredientCreate]):
    """Asocia ingredientes a un producto"""
    for ingredient in ingredients:
        db_ingredient = models.ProductIngredient(
            final_product_id=final_product_id,
            **ingredient.dict()
        )
        db.add(db_ingredient)
    db.commit()
    return True

def get_product_ingredients(db: Session, final_product_id: int):
    """Obtiene ingredientes de un producto"""
    return db.query(models.ProductIngredient).filter(
        models.ProductIngredient.final_product_id == final_product_id
    ).all()

def validate_ingredient_stock(db: Session, product_id: int, quantity: int) -> bool:
    """Verifica si hay stock suficiente de ingredientes"""
    ingredients = get_product_ingredients(db, product_id)
    
    for ingredient in ingredients:
        needed = ingredient.quantity_needed * quantity
        current_stock = ingredient.ingredient_product.stock
        
        if current_stock < needed:
            return False
    
    return True

def deduct_ingredient_stock(db: Session, product_id: int, quantity: int):
    """Descuenta stock de ingredientes al vender producto"""
    ingredients = get_product_ingredients(db, product_id)
    
    for ingredient in ingredients:
        needed = ingredient.quantity_needed * quantity
        ingredient.ingredient_product.stock -= needed
        db.add(ingredient.ingredient_product)
    
    db.commit()

# Sale
def create_sale(db: Session, sale: schemas.SaleCreate, user_id: int):
    total = 0.0
    sale_items = []
    
    # Calcular total y verificar stock
    for item in sale.items:
        product = get_product(db, item.product_id)
        if not product:
            raise ValueError(f"Producto {item.product_id} no encontrado")
        
        # Verificar stock del producto
        if product.stock < item.quantity:
            raise ValueError(f"Stock insuficiente para {product.name}")
        
        # Si tiene ingredientes, verificar stock de ingredientes
        if product.product_type == "sale":
            ingredients = get_product_ingredients(db, product.id)
            if ingredients and not validate_ingredient_stock(db, product.id, item.quantity):
                raise ValueError(f"Stock insuficiente de ingredientes para {product.name}")
        
        # Obtener precio según lista
        price = get_product_price(db, item.product_id, sale.price_list_id)
        if price == 0.0:
            raise ValueError(f"Precio no encontrado para {product.name} en la lista seleccionada")
        
        item_total = price * item.quantity
        total += item_total
        sale_items.append({
            "product_id": item.product_id,
            "quantity": item.quantity,
            "price_at_sale": price
        })
        
        # Descontar stock del producto
        product.stock -= item.quantity
        db.add(product)
        
        # Descontar stock de ingredientes si aplica
        ingredients = get_product_ingredients(db, product.id)
        if ingredients:
            deduct_ingredient_stock(db, product.id, item.quantity)

    # Crear venta
    db_sale = models.Sale(
        total=total,
        payment_method=sale.payment_method,
        price_list_id=sale.price_list_id,
        user_id=user_id,
        date=datetime.utcnow()
    )
    db.add(db_sale)
    db.commit()
    db.refresh(db_sale)

    # Crear items de venta
    for item_data in sale_items:
        db_item = models.SaleItem(sale_id=db_sale.id, **item_data)
        db.add(db_item)
    
    db.commit()
    db.refresh(db_sale)
    return db_sale

def get_sales(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Sale).offset(skip).limit(limit).all()

def get_low_stock_products(db: Session):
    """Obtiene productos con stock bajo"""
    return db.query(models.Product).filter(
        models.Product.stock <= models.Product.min_stock
    ).all()
