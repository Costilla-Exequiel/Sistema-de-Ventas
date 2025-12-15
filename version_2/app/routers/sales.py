from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import database, schemas, crud, auth, models

router = APIRouter(
    prefix="/sales",
    tags=["Sales"],
    dependencies=[Depends(auth.get_current_user)]
)

@router.post("/", response_model=schemas.Sale)
def create_sale(sale: schemas.SaleCreate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(database.get_db)):
    try:
        return crud.create_sale(db=db, sale=sale, user_id=current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[schemas.Sale])
def read_sales(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    return crud.get_sales(db, skip=skip, limit=limit)
