from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import schemas, crud

router = APIRouter(prefix="/price-lists", tags=["price_lists"])

@router.post("/", response_model=schemas.PriceList)
def create_price_list(price_list: schemas.PriceListCreate, db: Session = Depends(get_db)):
    """Crear nueva lista de precios"""
    return crud.create_price_list(db, price_list)

@router.get("/", response_model=List[schemas.PriceList])
def list_price_lists(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Listar todas las listas de precios"""
    return crud.get_price_lists(db, skip=skip, limit=limit)

@router.get("/default", response_model=schemas.PriceList)
def get_default_price_list(db: Session = Depends(get_db)):
    """Obtener lista de precios por defecto"""
    default_list = crud.get_default_price_list(db)
    if not default_list:
        raise HTTPException(status_code=404, detail="No hay lista de precios por defecto")
    return default_list

@router.get("/{price_list_id}", response_model=schemas.PriceList)
def get_price_list(price_list_id: int, db: Session = Depends(get_db)):
    """Obtener lista de precios por ID"""
    price_list = crud.get_price_list(db, price_list_id)
    if not price_list:
        raise HTTPException(status_code=404, detail="Lista de precios no encontrada")
    return price_list

@router.put("/{price_list_id}", response_model=schemas.PriceList)
def update_price_list(price_list_id: int, price_list: schemas.PriceListUpdate, db: Session = Depends(get_db)):
    """Actualizar lista de precios"""
    updated = crud.update_price_list(db, price_list_id, price_list)
    if not updated:
        raise HTTPException(status_code=404, detail="Lista de precios no encontrada")
    return updated
