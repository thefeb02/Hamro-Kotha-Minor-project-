import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

# Check if admin already exists
if User.objects.filter(username='admin').exists():
    print("✓ Admin user already exists!")
    print(f"Username: admin")
    admin = User.objects.get(username='admin')
    print(f"Email: {admin.email}")
    print(f"Is Staff: {admin.is_staff}")
    print(f"Is Superuser: {admin.is_superuser}")
else:
    # Create new admin
    admin = User.objects.create_superuser(
        username='admin',
        email='admin@hamrokotha.com',
        password='Admin@123456',
        first_name='Admin',
        last_name='User'
    )
    print("✅ Admin user created successfully!")
    print(f"\n📋 Admin Credentials:")
    print(f"   Username: admin")
    print(f"   Password: Admin@123456")
    print(f"   Email: admin@hamrokotha.com")
    print(f"\n🔗 Admin Panel: http://127.0.0.1:8000/admin/")
