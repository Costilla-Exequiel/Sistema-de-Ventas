from sqlalchemy.orm import Session
from .database import SessionLocal, engine, Base
from .models import User, Product
from .auth import get_password_hash

def seed_data():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Check if admin exists
        if not db.query(User).filter(User.username == "admin").first():
            admin_user = User(
                username="admin",
                password_hash=get_password_hash("admin123")
            )
            db.add(admin_user)
            print("Admin user created (admin/admin123)")

        # Products
        products_data = [
            {"barcode": "7791234567890", "name": "Coca Cola 1.5L", "price": 1500.0, "stock": 50, "category": "Bebidas"},
            {"barcode": "7799876543210", "name": "Papas Lays 150g", "price": 1200.0, "stock": 30, "category": "Snacks"},
            {"barcode": "7791111111111", "name": "Galletitas Oreo", "price": 800.0, "stock": 100, "category": "Snacks"},
            {"barcode": "7792222222222", "name": "Agua Mineral 2L", "price": 600.0, "stock": 40, "category": "Bebidas"},
            {"barcode": "7793333333333", "name": "Arroz 1kg", "price": 950.0, "stock": 20, "category": "Almacen"},
        ]

        for p_data in products_data:
            if not db.query(Product).filter(Product.barcode == p_data["barcode"]).first():
                product = Product(**p_data)
                db.add(product)
                print(f"Product created: {p_data['name']}")
        
        db.commit()
        print("Seeding completed successfully!")

    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
