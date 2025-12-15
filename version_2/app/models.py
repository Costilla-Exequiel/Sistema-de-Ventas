from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)

class Category(Base):
    """Categorías jerárquicas (Rubro/Subrubro)"""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    parent_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    description = Column(String, nullable=True)
    
    # Relación jerárquica
    parent = relationship("Category", remote_side=[id], backref="subcategories")
    products = relationship("Product", back_populates="category")

class PriceList(Base):
    """Listas de precios (Minorista, Mayorista, etc.)"""
    __tablename__ = "price_lists"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    is_default = Column(Boolean, default=False)
    active = Column(Boolean, default=True)
    
    prices = relationship("ProductPrice", back_populates="price_list")
    sales = relationship("Sale", back_populates="price_list")

class ProductLocation(Base):
    """Ubicaciones físicas de productos"""
    __tablename__ = "product_locations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    zone = Column(String, nullable=True)
    
    products = relationship("Product", back_populates="location")

class Product(Base):
    """Productos con soporte para múltiples códigos y precios"""
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    
    # Códigos de identificación
    internal_code = Column(String, unique=True, index=True, nullable=False)
    barcode = Column(String, unique=True, index=True, nullable=True)
    barcode_alt = Column(String, unique=True, index=True, nullable=True)
    
    # Información básica
    name = Column(String, index=True, nullable=False)
    description = Column(String, nullable=True)
    
    # Tipo de producto
    product_type = Column(String, default="sale")  # "sale" o "ingredient"
    is_combinable = Column(Boolean, default=False)
    
    # Stock y ubicación
    stock = Column(Float, default=0)
    min_stock = Column(Integer, default=0)
    location_id = Column(Integer, ForeignKey("product_locations.id"), nullable=True)
    
    # Categorización
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    
    # Relaciones
    category = relationship("Category", back_populates="products")
    location = relationship("ProductLocation", back_populates="products")
    prices = relationship("ProductPrice", back_populates="product", cascade="all, delete-orphan")
    
    # Relaciones para combos
    combo_components = relationship(
        "ProductCombination",
        foreign_keys="ProductCombination.combo_product_id",
        back_populates="combo_product",
        cascade="all, delete-orphan"
    )
    
    # Relaciones para ingredientes
    ingredients = relationship(
        "ProductIngredient",
        foreign_keys="ProductIngredient.final_product_id",
        back_populates="final_product",
        cascade="all, delete-orphan"
    )

class ProductPrice(Base):
    """Precios de productos por lista"""
    __tablename__ = "product_prices"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    price_list_id = Column(Integer, ForeignKey("price_lists.id"), nullable=False)
    price = Column(Float, nullable=False)
    
    product = relationship("Product", back_populates="prices")
    price_list = relationship("PriceList", back_populates="prices")

class ProductCombination(Base):
    """Productos combinables (combos)"""
    __tablename__ = "product_combinations"
    
    id = Column(Integer, primary_key=True, index=True)
    combo_product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    component_product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Float, default=1.0)
    
    combo_product = relationship("Product", foreign_keys=[combo_product_id], back_populates="combo_components")
    component_product = relationship("Product", foreign_keys=[component_product_id])

class ProductIngredient(Base):
    """Ingredientes de productos (descuento automático de stock)"""
    __tablename__ = "product_ingredients"
    
    id = Column(Integer, primary_key=True, index=True)
    final_product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    ingredient_product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity_needed = Column(Float, nullable=False)
    
    final_product = relationship("Product", foreign_keys=[final_product_id], back_populates="ingredients")
    ingredient_product = relationship("Product", foreign_keys=[ingredient_product_id])

class Sale(Base):
    """Ventas con lista de precios"""
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.utcnow)
    total = Column(Float)
    payment_method = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))
    price_list_id = Column(Integer, ForeignKey("price_lists.id"), nullable=False)

    user = relationship("User")
    price_list = relationship("PriceList", back_populates="sales")
    items = relationship("SaleItem", back_populates="sale")

class SaleItem(Base):
    """Items de venta"""
    __tablename__ = "sale_items"

    id = Column(Integer, primary_key=True, index=True)
    sale_id = Column(Integer, ForeignKey("sales.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer)
    price_at_sale = Column(Float)

    sale = relationship("Sale", back_populates="items")
    product = relationship("Product")
