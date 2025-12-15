"""
Script de prueba para demostrar las nuevas funcionalidades
Crea productos de ejemplo usando todas las características nuevas
"""
from app.database import SessionLocal
from app import crud, schemas

def create_example_products():
    """Crea productos de ejemplo con todas las funcionalidades"""
    db = SessionLocal()
    
    try:
        print("\n" + "="*60)
        print("  CREANDO PRODUCTOS DE EJEMPLO")
        print("="*60)
        
        # Obtener IDs necesarios
        default_price_list = crud.get_default_price_list(db)
        price_lists = crud.get_price_lists(db)
        categories = crud.get_categories(db)
        locations = crud.get_locations(db)
        
        # 1. Producto con código de barras
        print("\n[1] Creando producto con codigo de barras...")
        product1 = schemas.ProductCreate(
            name="Coca-Cola 500ml",
            description="Bebida gaseosa sabor cola",
            barcode="7790895001239",
            product_type="sale",
            is_combinable=True,
            stock=48,
            min_stock=12,
            category_id=categories[1].id if len(categories) > 1 else None,
            location_id=locations[3].id if len(locations) > 3 else None,
            prices=[
                schemas.ProductPriceCreate(price_list_id=price_lists[0].id, price=350.00),
                schemas.ProductPriceCreate(price_list_id=price_lists[1].id, price=320.00),
                schemas.ProductPriceCreate(price_list_id=price_lists[2].id, price=280.00),
            ]
        )
        db_product1 = crud.create_product(db, product1)
        print(f"   [OK] Producto creado: ID={db_product1.id}, Codigo={db_product1.internal_code}")
        
        # 2. Producto SIN código de barras (código genérico)
        print("\n[2] Creando producto SIN codigo de barras (codigo generico)...")
        product2 = schemas.ProductCreate(
            name="Empanada de Carne",
            description="Empanada casera de carne cortada a cuchillo",
            product_type="sale",
            is_combinable=True,
            stock=24,
            min_stock=10,
            category_id=categories[3].id if len(categories) > 3 else None,
            location_id=locations[0].id if len(locations) > 0 else None,
            prices=[
                schemas.ProductPriceCreate(price_list_id=price_lists[0].id, price=450.00),
                schemas.ProductPriceCreate(price_list_id=price_lists[1].id, price=400.00),
            ]
        )
        db_product2 = crud.create_product(db, product2)
        print(f"   [OK] Producto creado: ID={db_product2.id}, Codigo={db_product2.internal_code}")
        
        # 3. Producto con código QR adicional
        print("\n[3] Creando producto con codigo QR adicional...")
        product3 = schemas.ProductCreate(
            name="Aceite de Oliva Premium 500ml",
            barcode="7798123456789",
            barcode_alt="QR-ACEITE-PREMIUM-001",
            product_type="sale",
            stock=15,
            min_stock=5,
            category_id=categories[0].id if len(categories) > 0 else None,
            location_id=locations[1].id if len(locations) > 1 else None,
            prices=[
                schemas.ProductPriceCreate(price_list_id=price_lists[0].id, price=2500.00),
                schemas.ProductPriceCreate(price_list_id=price_lists[1].id, price=2300.00),
            ]
        )
        db_product3 = crud.create_product(db, product3)
        print(f"   [OK] Producto creado: ID={db_product3.id}, Codigo={db_product3.internal_code}")
        print(f"        Codigo alternativo: {db_product3.barcode_alt}")
        
        # 4. Producto ingrediente
        print("\n[4] Creando producto ingrediente (harina)...")
        product4 = schemas.ProductCreate(
            name="Harina 000 - 1kg",
            barcode="7790310051234",
            product_type="ingredient",
            stock=50,
            min_stock=10,
            category_id=categories[3].id if len(categories) > 3 else None,
            location_id=locations[5].id if len(locations) > 5 else None,
            prices=[
                schemas.ProductPriceCreate(price_list_id=price_lists[0].id, price=800.00),
            ]
        )
        db_product4 = crud.create_product(db, product4)
        print(f"   [OK] Ingrediente creado: ID={db_product4.id}, Tipo={db_product4.product_type}")
        
        # 5. Producto con ingredientes
        print("\n[5] Creando producto con ingredientes (pizza)...")
        product5 = schemas.ProductCreate(
            name="Pizza Muzzarella Grande",
            product_type="sale",
            stock=0,
            min_stock=0,
            category_id=categories[3].id if len(categories) > 3 else None,
            prices=[
                schemas.ProductPriceCreate(price_list_id=price_lists[0].id, price=3500.00),
                schemas.ProductPriceCreate(price_list_id=price_lists[1].id, price=3200.00),
            ]
        )
        db_product5 = crud.create_product(db, product5)
        
        # Asociar ingredientes
        ingredients = [
            schemas.ProductIngredientCreate(
                ingredient_product_id=db_product4.id,
                quantity_needed=0.5
            )
        ]
        crud.create_product_ingredients(db, db_product5.id, ingredients)
        print(f"   [OK] Producto con ingredientes creado: ID={db_product5.id}")
        print(f"        Usa 0.5kg de harina por unidad")
        
        # 6. Combo
        print("\n[6] Creando combo (Combo Desayuno)...")
        product6 = schemas.ProductCreate(
            name="Combo Desayuno",
            description="2 medialunas + cafe con leche",
            product_type="sale",
            is_combinable=True,
            stock=0,
            category_id=categories[3].id if len(categories) > 3 else None,
            prices=[
                schemas.ProductPriceCreate(price_list_id=price_lists[0].id, price=1200.00),
            ]
        )
        db_product6 = crud.create_product(db, product6)
        
        # Asociar componentes (usando productos ya creados)
        components = [
            schemas.ProductCombinationCreate(
                component_product_id=db_product2.id,
                quantity=2
            ),
            schemas.ProductCombinationCreate(
                component_product_id=db_product1.id,
                quantity=1
            )
        ]
        crud.create_combo(db, db_product6.id, components)
        print(f"   [OK] Combo creado: ID={db_product6.id}")
        print(f"        Incluye: 2x Empanadas + 1x Coca-Cola")
        
        print("\n" + "="*60)
        print("  RESUMEN DE PRODUCTOS CREADOS")
        print("="*60)
        
        all_products = crud.get_products(db)
        for p in all_products:
            print(f"\n  [{p.id}] {p.name}")
            print(f"      Codigo interno: {p.internal_code}")
            if p.barcode:
                print(f"      Codigo de barras: {p.barcode}")
            if p.barcode_alt:
                print(f"      Codigo alternativo: {p.barcode_alt}")
            print(f"      Tipo: {p.product_type}")
            print(f"      Stock: {p.stock}")
            print(f"      Precios: {len(p.prices)} lista(s)")
        
        print("\n" + "="*60)
        print("[SUCCESS] Productos de ejemplo creados exitosamente")
        print("="*60)
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_example_products()
