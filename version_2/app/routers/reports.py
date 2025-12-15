from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from .. import database, auth, models

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
    dependencies=[Depends(auth.get_current_user)]
)

@router.get("/summary")
def get_summary(db: Session = Depends(database.get_db)):
    today = datetime.utcnow().date()
    start_of_day = datetime(today.year, today.month, today.day)
    
    # Daily sales
    daily_sales = db.query(func.sum(models.Sale.total)).filter(models.Sale.date >= start_of_day).scalar() or 0.0
    
    # Monthly sales
    start_of_month = datetime(today.year, today.month, 1)
    monthly_sales = db.query(func.sum(models.Sale.total)).filter(models.Sale.date >= start_of_month).scalar() or 0.0
    
    # Total products
    total_products = db.query(func.count(models.Product.id)).scalar()
    
    # Low stock products
    low_stock = db.query(func.count(models.Product.id)).filter(models.Product.stock < 5).scalar()
    
    return {
        "daily_sales": daily_sales,
        "monthly_sales": monthly_sales,
        "total_products": total_products,
        "low_stock_products": low_stock
    }

@router.get("/top-products")
def get_top_products(limit: int = 5, db: Session = Depends(database.get_db)):
    # Simple query to get top selling products
    # Note: This might need optimization for large datasets
    results = db.query(
        models.Product.name,
        func.sum(models.SaleItem.quantity).label("total_sold")
    ).join(models.SaleItem).group_by(models.Product.id).order_by(func.sum(models.SaleItem.quantity).desc()).limit(limit).all()
    
    return [{"name": r[0], "total_sold": r[1]} for r in results]
