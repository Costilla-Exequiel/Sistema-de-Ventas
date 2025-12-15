from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import schemas, crud

router = APIRouter(prefix="/locations", tags=["locations"])

@router.post("/", response_model=schemas.ProductLocation)
def create_location(location: schemas.ProductLocationCreate, db: Session = Depends(get_db)):
    """Crear nueva ubicación física"""
    return crud.create_location(db, location)

@router.get("/", response_model=List[schemas.ProductLocation])
def list_locations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Listar todas las ubicaciones"""
    return crud.get_locations(db, skip=skip, limit=limit)

@router.get("/{location_id}", response_model=schemas.ProductLocation)
def get_location(location_id: int, db: Session = Depends(get_db)):
    """Obtener ubicación por ID"""
    location = crud.get_location(db, location_id)
    if not location:
        raise HTTPException(status_code=404, detail="Ubicación no encontrada")
    return location

@router.put("/{location_id}", response_model=schemas.ProductLocation)
def update_location(location_id: int, location: schemas.ProductLocationUpdate, db: Session = Depends(get_db)):
    """Actualizar ubicación"""
    updated = crud.update_location(db, location_id, location)
    if not updated:
        raise HTTPException(status_code=404, detail="Ubicación no encontrada")
    return updated
