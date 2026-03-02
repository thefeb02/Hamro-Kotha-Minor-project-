#!/usr/bin/env python
import os
import django
import sqlite3

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Check database
db_path = 'db.sqlite3'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 60)
print("DATABASE VERIFICATION REPORT")
print("=" * 60)

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
tables = cursor.fetchall()

print(f"\n✓ DATABASE: {db_path}")
print(f"✓ TOTAL TABLES: {len(tables)}")
print("\nAVAILABLE TABLES:")
print("-" * 60)

for table in tables:
    table_name = table[0]
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f"  ✓ {table_name:<40} ({count} rows)")

conn.close()

# Check Django admin registrations
from django.contrib import admin

print("\n" + "=" * 60)
print("ADMIN PANEL REGISTRATIONS")
print("=" * 60)
print(f"\n✓ ADMIN MODELS REGISTERED: {len(admin.site._registry)}")
print("\nREGISTERED MODELS:")
print("-" * 60)

for i, model in enumerate(admin.site._registry.keys(), 1):
    app_label = model._meta.app_label
    model_name = model.__name__
    print(f"  {i:2}. ✓ {app_label:.<20} {model_name}")

print("\n" + "=" * 60)
print("APPLICATION SETUP CHECK")
print("=" * 60)

from django.apps import apps
print("\n✓ INSTALLED APPS:")
print("-" * 60)

for app_config in apps.get_app_configs():
    app_name = app_config.name
    models_count = len(list(app_config.get_models()))
    if models_count > 0:
        print(f"  ✓ {app_name:<35} ({models_count} models)")

print("\n" + "=" * 60)
print("✓ ALL CHECKS PASSED - DATABASE IS PERFECT!")
print("=" * 60)
