"""
Add 5 test users to Supabase
"""

import uuid
from datetime import datetime
from config.database import supabase_service

# Create 5 test users (only using available columns)
test_users = [
    {
        "id": str(uuid.uuid4()),
        "email": "ram@example.com",
        "username": "ram_kumar",
        "display_name": "Ram Kumar",
        "created_at": datetime.now().isoformat(),
    },
    {
        "id": str(uuid.uuid4()),
        "email": "sita@example.com",
        "username": "sita_pooja",
        "display_name": "Sita Pooja",
        "created_at": datetime.now().isoformat(),
    },
    {
        "id": str(uuid.uuid4()),
        "email": "hari@example.com",
        "username": "hari_sharma",
        "display_name": "Hari Sharma",
        "created_at": datetime.now().isoformat(),
    },
    {
        "id": str(uuid.uuid4()),
        "email": "gita@example.com",
        "username": "gita_ranjit",
        "display_name": "Gita Ranjit",
        "created_at": datetime.now().isoformat(),
    },
    {
        "id": str(uuid.uuid4()),
        "email": "milan@example.com",
        "username": "milan_nepal",
        "display_name": "Milan Nepal",
        "created_at": datetime.now().isoformat(),
    },
]

# Insert users into Supabase
try:
    for user in test_users:
        response = supabase_service.table("users").insert(user).execute()
        print(f"✓ Added user: {user['display_name']} ({user['email']})")

    print("\n✅ All 5 test users added successfully!")
except Exception as e:
    print(f"Error: {e}")
