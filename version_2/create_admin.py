from app.database import SessionLocal, engine, Base
from app import models, auth

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

def create_admin():
    db = SessionLocal()
    try:
        username = input("Ingrese nombre de usuario admin: ")
        password = input("Ingrese contraseña: ")
        
        existing_user = auth.crud.get_user_by_username(db, username)
        if existing_user:
            print("El usuario ya existe.")
            return

        user = models.User(username=username, password_hash=auth.get_password_hash(password))
        db.add(user)
        db.commit()
        print(f"Usuario {username} creado exitosamente.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()
