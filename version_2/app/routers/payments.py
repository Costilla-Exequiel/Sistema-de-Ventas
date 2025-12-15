import mercadopago
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

router = APIRouter(
    prefix="/payments",
    tags=["payments"]
)

# Replace with your Access Token
# TEST-00000000-0000-0000-0000-000000000000
ACCESS_TOKEN = "TEST-7434591963762066-102416-6469274d643d66144883584852920259-204996963" 

sdk = mercadopago.SDK(ACCESS_TOKEN)

class Item(BaseModel):
    title: str
    quantity: int
    unit_price: float

class PaymentRequest(BaseModel):
    items: List[Item]

@router.post("/create_preference")
async def create_preference(payment_request: PaymentRequest):
    try:
        items_list = []
        for item in payment_request.items:
            items_list.append({
                "title": item.title,
                "quantity": item.quantity,
                "unit_price": float(item.unit_price),
                "currency_id": "ARS"
            })

        preference_data = {
            "items": items_list,
            "back_urls": {
                "success": "http://localhost:8000/dashboard?status=success",
                "failure": "http://localhost:8000/dashboard?status=failure",
                "pending": "http://localhost:8000/dashboard?status=pending"
            },
            "auto_return": "approved"
        }

        preference_response = sdk.preference().create(preference_data)
        
        if preference_response["status"] not in [200, 201]:
            error_msg = preference_response.get("response", {}).get("message", "Unknown error from Mercado Pago")
            raise HTTPException(status_code=400, detail=f"Mercado Pago Error: {error_msg}")

        preference = preference_response["response"]

        return {"init_point": preference["init_point"], "sandbox_init_point": preference["sandbox_init_point"]}

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
