import mercadopago
import json

# TEST-00000000-0000-0000-0000-000000000000
ACCESS_TOKEN = "TEST-7434591963762066-102416-6469274d643d66144883584852920259-204996963" 

sdk = mercadopago.SDK(ACCESS_TOKEN)

preference_data = {
    "items": [
        {
            "title": "Test Item",
            "quantity": 1,
            "unit_price": 10.0,
            "currency_id": "ARS"
        }
    ],
    "back_urls": {
        "success": "http://localhost:8000/dashboard?status=success",
        "failure": "http://localhost:8000/dashboard?status=failure",
        "pending": "http://localhost:8000/dashboard?status=pending"
    },
    "auto_return": "approved"
}

print("Sending request to Mercado Pago...")
try:
    preference_response = sdk.preference().create(preference_data)
    print(f"Status: {preference_response.get('status')}")
    print(f"Response keys: {preference_response.keys()}")
    if 'response' in preference_response:
        print(f"Response: {json.dumps(preference_response['response'], indent=2)}")
    else:
        print("No 'response' key found.")
except Exception as e:
    print(f"Error: {e}")
