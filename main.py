#!/usr/bin/env python3

import asyncio
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from pathlib import Path
from datetime import datetime, timezone
import uuid

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / 'backend/.env')

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password):
    return pwd_context.hash(password)


def prepare_for_mongo(data):
    """Convert datetime objects to ISO strings for MongoDB storage"""
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
    return data


async def create_demo_users():
    # MongoDB connection
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]

    # Demo users data
    demo_users = [
        {
            "id": str(uuid.uuid4()),
            "username": "admin",
            "email": "admin@supermarket.com",
            "role": "manager",
            "hashed_password": get_password_hash("admin123"),
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "username": "staff",
            "email": "staff@supermarket.com",
            "role": "staff",
            "hashed_password": get_password_hash("staff123"),
            "created_at": datetime.now(timezone.utc)
        }
    ]

    # Demo products data
    demo_products = [
        {
            "id": str(uuid.uuid4()),
            "name": "Apples",
            "category": "Fruits",
            "price": 2.99,
            "stock_quantity": 50,
            "min_stock_level": 10,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Bananas",
            "category": "Fruits",
            "price": 1.49,
            "stock_quantity": 8,  # Low stock for demo
            "min_stock_level": 15,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Milk",
            "category": "Dairy",
            "price": 3.49,
            "stock_quantity": 25,
            "min_stock_level": 10,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Bread",
            "category": "Bakery",
            "price": 2.99,
            "stock_quantity": 30,
            "min_stock_level": 15,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Eggs",
            "category": "Dairy",
            "price": 4.99,
            "stock_quantity": 5,  # Low stock for demo
            "min_stock_level": 12,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Chicken Breast",
            "category": "Meat",
            "price": 8.99,
            "stock_quantity": 20,
            "min_stock_level": 8,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Rice",
            "category": "Grains",
            "price": 5.99,
            "stock_quantity": 40,
            "min_stock_level": 10,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Pasta",
            "category": "Grains",
            "price": 1.99,
            "stock_quantity": 6,  # Low stock for demo
            "min_stock_level": 20,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        }
    ]

    try:
        # Clear existing data
        await db.users.delete_many({})
        await db.products.delete_many({})
        await db.sales.delete_many({})

        print("Cleared existing data...")

        # Insert demo users
        for user in demo_users:
            prepared_user = prepare_for_mongo(user)
            await db.users.insert_one(prepared_user)

        print(f"Created {len(demo_users)} demo users")

        # Insert demo products
        for product in demo_products:
            prepared_product = prepare_for_mongo(product)
            await db.products.insert_one(prepared_product)

        print(f"Created {len(demo_products)} demo products")

        # Create a demo sale
        demo_sale = {
            "id": str(uuid.uuid4()),
            "items": [
                {
                    "product_id": demo_products[0]["id"],
                    "product_name": "Apples",
                    "quantity": 2,
                    "unit_price": 2.99,
                    "total": 5.98
                },
                {
                    "product_id": demo_products[2]["id"],
                    "product_name": "Milk",
                    "quantity": 1,
                    "unit_price": 3.49,
                    "total": 3.49
                }
            ],
            "total_amount": 9.47,
            "payment_method": "cash",
            "cashier_id": demo_users[0]["id"],
            "cashier_name": "admin",
            "created_at": datetime.now(timezone.utc)
        }

        prepared_sale = prepare_for_mongo(demo_sale)
        await db.sales.insert_one(prepared_sale)
        print("Created 1 demo sale")

        print("\
✅ Demo data created successfully!")
        print("\
Login credentials:")
        print("Manager: admin / admin123")
        print("Staff: staff / staff123")

    except Exception as e:
        print(f"❌ Error creating demo data: {e}")

    finally:
        client.close()


if __name__ == "__main__":
    asyncio.run(create_demo_users())