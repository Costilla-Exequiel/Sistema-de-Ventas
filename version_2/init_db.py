"""
Script de inicialización de datos para el sistema mejorado
Crea listas de precios, categorías y ubicaciones por defecto
"""
from app.database import SessionLocal, engine
from app.models import Base, PriceList, Category, ProductLocation
from app import models

def init_database():
    """Inicializa la base de datos con datos básicos"""
    
    # Crear todas las tablas
    print("Creando tablas...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # 1. Crear Listas de Precios
        print("\n[*] Creando listas de precios...")
        existing_lists = db.query(PriceList).count()
        if existing_lists == 0:
            price_lists = [
                PriceList(name="Minorista", description="Precio de venta al público", is_default=True, active=True),
                PriceList(name="Mayorista", description="Precio para compras al por mayor (6+ unidades)", is_default=False, active=True),
                PriceList(name="Distribuidor", description="Precio especial para distribuidores", is_default=False, active=True),
                PriceList(name="Promocional", description="Precios en oferta", is_default=False, active=False),
            ]
            
            for pl in price_lists:
                db.add(pl)
            db.commit()
            print(f"[OK] {len(price_lists)} listas de precios creadas")
        else:
            print(f"[!] Ya existen {existing_lists} listas de precios")
        
        # 2. Crear Categorías (Rubros y Subrubros)
        print("\n[*] Creando categorias jerarquicas...")
        existing_categories = db.query(Category).count()
        if existing_categories == 0:
            categories_data = [
                {"name": "Alimentos", "parent": None, "subs": [
                    "Bebidas", "Snacks", "Lacteos", "Panaderia", "Congelados"
                ]},
                {"name": "Limpieza", "parent": None, "subs": [
                    "Hogar", "Personal", "Lavanderia"
                ]},
                {"name": "Electronica", "parent": None, "subs": [
                    "Accesorios", "Audio", "Cables"
                ]},
                {"name": "Bazar", "parent": None, "subs": [
                    "Cocina", "Decoracion", "Organizacion"
                ]},
            ]
            
            total_categories = 0
            for cat_data in categories_data:
                # Crear rubro principal
                parent_cat = Category(name=cat_data["name"], description=f"Rubro {cat_data['name']}")
                db.add(parent_cat)
                db.flush()
                total_categories += 1
                
                # Crear subrubros
                for sub_name in cat_data["subs"]:
                    sub_cat = Category(
                        name=sub_name,
                        parent_id=parent_cat.id,
                        description=f"Subrubro de {cat_data['name']}"
                    )
                    db.add(sub_cat)
                    total_categories += 1
            
            db.commit()
            print(f"[OK] {total_categories} categorias creadas (rubros y subrubros)")
        else:
            print(f"[!] Ya existen {existing_categories} categorias")
        
        # 3. Crear Ubicaciones Físicas
        print("\n[*] Creando ubicaciones fisicas...")
        existing_locations = db.query(ProductLocation).count()
        if existing_locations == 0:
            locations = [
                ProductLocation(name="Gondola A", zone="Salon", description="Gondola principal entrada"),
                ProductLocation(name="Gondola B", zone="Salon", description="Gondola lateral derecha"),
                ProductLocation(name="Gondola C", zone="Salon", description="Gondola lateral izquierda"),
                ProductLocation(name="Freezer 1", zone="Salon", description="Freezer de bebidas"),
                ProductLocation(name="Freezer 2", zone="Salon", description="Freezer de helados"),
                ProductLocation(name="Estanteria 1", zone="Deposito", description="Estanteria deposito principal"),
                ProductLocation(name="Estanteria 2", zone="Deposito", description="Estanteria deposito secundaria"),
                ProductLocation(name="Caja Registradora", zone="Salon", description="Productos junto a caja"),
                ProductLocation(name="Vitrina", zone="Salon", description="Vitrina de productos especiales"),
            ]
            
            for loc in locations:
                db.add(loc)
            db.commit()
            print(f"[OK] {len(locations)} ubicaciones fisicas creadas")
        else:
            print(f"[!] Ya existen {existing_locations} ubicaciones")
        
        print("\n[SUCCESS] Base de datos inicializada correctamente")
        print("\n[RESUMEN]")
        print(f"   - Listas de precios: {db.query(PriceList).count()}")
        print(f"   - Categorias: {db.query(Category).count()}")
        print(f"   - Ubicaciones: {db.query(ProductLocation).count()}")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("="*60)
    print("  INICIALIZACION DE BASE DE DATOS")
    print("  Sistema de Gestion de Productos v2.0")
    print("="*60)
    init_database()
    print("\n" + "="*60)
