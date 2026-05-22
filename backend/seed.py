"""
Seed script to populate database with sample shops in Ghaziabad area
Run: python -m backend.seed
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from geoalchemy2.elements import WKTElement
import random

from app.config import settings
from app.models.shop import Shop


# Sample shop data for Ghaziabad, UP (lat ~28.66, lng ~77.43)
SAMPLE_SHOPS = [
    # Medical stores
    {
        "name": "Sharma Medical Store",
        "category": "medical",
        "lat": 28.6692,
        "lng": 77.4538,
        "address": "Shop 12, Raj Nagar, Ghaziabad",
        "pincode": "201001",
        "phone": "+919876543210",
        "verified": True
    },
    {
        "name": "Apollo Pharmacy",
        "category": "medical",
        "lat": 28.6612,
        "lng": 77.4389,
        "address": "Kaushambi Metro Station, Ghaziabad",
        "pincode": "201010",
        "phone": "+919876543211",
        "verified": True
    },
    {
        "name": "जीवन मेडिकल स्टोर",
        "category": "medical",
        "lat": 28.6745,
        "lng": 77.4612,
        "address": "Vaishali Sector 4, Ghaziabad",
        "pincode": "201012",
        "phone": "+919876543212",
        "verified": True
    },
    {
        "name": "HealthPlus Pharmacy",
        "category": "medical",
        "lat": 28.6589,
        "lng": 77.4456,
        "address": "Indirapuram, Ghaziabad",
        "pincode": "201014",
        "phone": "+919876543213",
        "verified": False
    },
    
    # Grocery stores
    {
        "name": "Reliance Fresh",
        "category": "grocery",
        "lat": 28.6678,
        "lng": 77.4501,
        "address": "Raj Nagar Extension, Ghaziabad",
        "pincode": "201001",
        "phone": "+919876543214",
        "verified": True
    },
    {
        "name": "गुप्ता किराना स्टोर",
        "category": "grocery",
        "lat": 28.6623,
        "lng": 77.4412,
        "address": "Kaushambi, Ghaziabad",
        "pincode": "201010",
        "phone": "+919876543215",
        "verified": True
    },
    {
        "name": "Big Bazaar",
        "category": "grocery",
        "lat": 28.6734,
        "lng": 77.4589,
        "address": "Vaishali, Ghaziabad",
        "pincode": "201012",
        "phone": "+919876543216",
        "verified": True
    },
    {
        "name": "Fresh Vegetables & Fruits",
        "category": "grocery",
        "lat": 28.6601,
        "lng": 77.4478,
        "address": "Indirapuram Market, Ghaziabad",
        "pincode": "201014",
        "phone": "+919876543217",
        "verified": False
    },
    {
        "name": "Mother Dairy",
        "category": "grocery",
        "lat": 28.6712,
        "lng": 77.4523,
        "address": "Vasundhara Sector 3, Ghaziabad",
        "pincode": "201012",
        "phone": "+919876543218",
        "verified": True
    },
    
    # Food/Restaurants
    {
        "name": "Domino's Pizza",
        "category": "food",
        "lat": 28.6689,
        "lng": 77.4512,
        "address": "Raj Nagar, Ghaziabad",
        "pincode": "201001",
        "phone": "+919876543219",
        "verified": True
    },
    {
        "name": "शर्मा स्वीट्स",
        "category": "food",
        "lat": 28.6634,
        "lng": 77.4423,
        "address": "Kaushambi, Ghaziabad",
        "pincode": "201010",
        "phone": "+919876543220",
        "verified": True
    },
    {
        "name": "Haldiram's",
        "category": "food",
        "lat": 28.6756,
        "lng": 77.4601,
        "address": "Vaishali, Ghaziabad",
        "pincode": "201012",
        "phone": "+919876543221",
        "verified": True
    },
    {
        "name": "Biryani House",
        "category": "food",
        "lat": 28.6612,
        "lng": 77.4467,
        "address": "Indirapuram, Ghaziabad",
        "pincode": "201014",
        "phone": "+919876543222",
        "verified": False
    },
    {
        "name": "Cafe Coffee Day",
        "category": "food",
        "lat": 28.6701,
        "lng": 77.4534,
        "address": "Vasundhara, Ghaziabad",
        "pincode": "201012",
        "phone": "+919876543223",
        "verified": True
    },
    
    # Services
    {
        "name": "Quick Repair Electronics",
        "category": "service",
        "lat": 28.6695,
        "lng": 77.4545,
        "address": "Raj Nagar, Ghaziabad",
        "pincode": "201001",
        "phone": "+919876543224",
        "verified": False
    },
    {
        "name": "राज हेयर सैलून",
        "category": "service",
        "lat": 28.6645,
        "lng": 77.4434,
        "address": "Kaushambi, Ghaziabad",
        "pincode": "201010",
        "phone": "+919876543225",
        "verified": True
    },
    {
        "name": "Laundry Express",
        "category": "service",
        "lat": 28.6767,
        "lng": 77.4623,
        "address": "Vaishali Sector 5, Ghaziabad",
        "pincode": "201012",
        "phone": "+919876543226",
        "verified": True
    },
    {
        "name": "Mobile Repair Center",
        "category": "service",
        "lat": 28.6623,
        "lng": 77.4489,
        "address": "Indirapuram, Ghaziabad",
        "pincode": "201014",
        "phone": "+919876543227",
        "verified": False
    },
    {
        "name": "Fitness First Gym",
        "category": "service",
        "lat": 28.6723,
        "lng": 77.4556,
        "address": "Vasundhara, Ghaziabad",
        "pincode": "201012",
        "phone": "+919876543228",
        "verified": True
    },
    {
        "name": "Kumar Plumbing Services",
        "category": "service",
        "lat": 28.6656,
        "lng": 77.4501,
        "address": "Raj Nagar Extension, Ghaziabad",
        "pincode": "201001",
        "phone": "+919876543229",
        "verified": False
    }
]


async def seed_database():
    """Seed the database with sample shops"""
    
    # Create async engine
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with AsyncSessionLocal() as db:
        try:
            print("Starting database seeding...")
            
            # Check if shops already exist
            from sqlalchemy import select, func
            result = await db.execute(select(func.count(Shop.id)))
            count = result.scalar()
            
            if count > 0:
                print(f"Database already has {count} shops. Skipping seed.")
                return
            
            # Insert sample shops
            for shop_data in SAMPLE_SHOPS:
                location = WKTElement(
                    f'POINT({shop_data["lng"]} {shop_data["lat"]})',
                    srid=4326
                )
                
                shop = Shop(
                    name=shop_data["name"],
                    category=shop_data["category"],
                    location=location,
                    address=shop_data["address"],
                    pincode=shop_data["pincode"],
                    phone=shop_data["phone"],
                    is_open=random.choice([True, True, True, False]),  # 75% open
                    verified=shop_data["verified"]
                )
                
                db.add(shop)
                print(f"Added: {shop_data['name']} ({shop_data['category']})")
            
            await db.commit()
            print(f"\n✅ Successfully seeded {len(SAMPLE_SHOPS)} shops!")
            
        except Exception as e:
            print(f"❌ Error seeding database: {e}")
            await db.rollback()
        finally:
            await db.close()
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_database())
