"""
Create default admin user in Supabase
"""

import uuid
from datetime import datetime
from config.database import supabase_service
import bcrypt

# Default admin credentials
admin_email = "admin@arsnepal.com"
admin_password = "admin123"
admin_name = "Super Admin"

# Hash the password
hashed = bcrypt.hashpw(admin_password.encode("utf-8"), bcrypt.gensalt())
hashed_str = hashed.decode("utf-8")

# Check if admin already exists
try:
    existing = (
        supabase_service.table("admins").select("id").eq("email", admin_email).execute()
    )
    if existing.data:
        print(f"Admin already exists: {admin_email}")
    else:
        # Create admin
        admin_data = {
            "id": str(uuid.uuid4()),
            "name": admin_name,
            "email": admin_email,
            "password": hashed_str,
            "role": "super_admin",
            "is_active": True,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }
        result = supabase_service.table("admins").insert(admin_data).execute()
        if result.data:
            print(f"✓ Created default admin: {admin_email}")
            print(f"  Password: {admin_password}")
        else:
            print("Failed to create admin")
except Exception as e:
    print(f"Error: {e}")
