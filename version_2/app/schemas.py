from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    class Config:
       from_attributes = True

# Category Schemas
class CategoryBase(BaseModel):
    name: str
    parent_id: Optional[int] = None
    description: Optional[str] = None

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    parent_id: Optional[int] = None
    description: Optional[str] = None

class Category(CategoryBase):
    id: int
    
    class Config:
        from_attributes = True

# PriceList Schemas
class PriceListBase(BaseModel):
    name: str
    description: Optional[str] = None
    is_default: bool = False
    active: bool = True

class PriceListCreate(PriceListBase):
    pass

class PriceListUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_default: Optional[bool] = None
    active: Optional[bool] = None

class PriceList(PriceListBase):
    id: int
    
    class Config:
        from_attributes = True

# ProductLocation Schemas
class ProductLocationBase(BaseModel):
    name: str
    description: Optional[str] = None
    zone: Optional[str] = None

class ProductLocationCreate(ProductLocationBase):
    pass

class ProductLocationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    zone: Optional[str] = None

class ProductLocation(ProductLocationBase):
    id: int
    
    class Config:
        from_attributes = True

# ProductPrice Schemas
class ProductPriceBase(BaseModel):
    price_list_id: int
    price: float

class ProductPriceCreate(ProductPriceBase):
    pass

class ProductPrice(ProductPriceBase):
    id: int
    product_id: int
    
    class Config:
        from_attributes = True

# Product Schemas
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    barcode: Optional[str] = None
    barcode_alt: Optional[str] = None
    product_type: str = "sale"
    is_combinable: bool = False
    stock: float = 0
    min_stock: int = 0
    location_id: Optional[int] = None
    category_id: Optional[int] = None

class ProductCreate(ProductBase):
    prices: List[ProductPriceCreate]

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    barcode: Optional[str] = None
    barcode_alt: Optional[str] = None
    product_type: Optional[str] = None
    is_combinable: Optional[bool] = None
    stock: Optional[float] = None
    min_stock: Optional[int] = None
    location_id: Optional[int] = None
    category_id: Optional[int] = None

class Product(ProductBase):
    id: int
    internal_code: str
    prices: List[ProductPrice] = []
    
    class Config:
        from_attributes = True

# ProductCombination Schemas
class ProductCombinationBase(BaseModel):
    component_product_id: int
    quantity: float = 1.0

class ProductCombinationCreate(ProductCombinationBase):
    pass

class ProductCombination(ProductCombinationBase):
    id: int
    combo_product_id: int
    
    class Config:
        from_attributes = True

# ProductIngredient Schemas
class ProductIngredientBase(BaseModel):
    ingredient_product_id: int
    quantity_needed: float

class ProductIngredientCreate(ProductIngredientBase):
    pass

class ProductIngredient(ProductIngredientBase):
    id: int
    final_product_id: int
    
    class Config:
        from_attributes = True

# Sale Schemas
class SaleItemBase(BaseModel):
    product_id: int
    quantity: int

class SaleItemCreate(SaleItemBase):
    pass

class SaleItem(SaleItemBase):
    id: int
    price_at_sale: float
    class Config:
        from_attributes = True

class SaleBase(BaseModel):
    payment_method: str
    price_list_id: int

class SaleCreate(SaleBase):
    items: List[SaleItemCreate]

class Sale(SaleBase):
    id: int
    date: datetime
    total: float
    user_id: int
    items: List[SaleItem]
    class Config:
        from_attributes = True

# Token Schema
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
