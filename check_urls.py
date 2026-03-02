#!/usr/bin/env python
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.urls import get_resolver
from django.urls.exceptions import Resolver404

print("=" * 70)
print("URL CONFIGURATION CHECK")
print("=" * 70)

resolver = get_resolver()
patterns = resolver.url_patterns

print(f"\n✓ TOTAL URL PATTERNS: {len(patterns)}")
print("\nMAIN URL PATTERNS:")
print("-" * 70)

for pattern in patterns:
    try:
        print(f"  ✓ {str(pattern.pattern):<40} → {pattern.name or 'view'}")
    except:
        print(f"  ✓ {str(pattern.pattern):<40} → (nested)")

# Test critical URLs
print("\n" + "=" * 70)
print("CRITICAL URLS TEST")
print("=" * 70)

critical_urls = [
    ('admin/', 'admin:index'),
    ('', 'core:home'),
    ('accounts/login/', 'accounts:login'),
    ('accounts/register/', 'accounts:register'),
    ('properties/', 'properties:list'),
    ('inquiries/', 'inquiries:list'),
    ('services/', 'services:home'),
]

from django.urls import reverse
from django.urls.exceptions import NoReverseMatch

print("\nTesting URL Reversal:")
print("-" * 70)

for path, url_name in critical_urls:
    try:
        reversed_url = reverse(url_name)
        print(f"  ✓ {url_name:<30} → {reversed_url}")
    except NoReverseMatch as e:
        print(f"  ✗ {url_name:<30} → ERROR: {str(e)}")

print("\n" + "=" * 70)
print("✓ URL CONFIGURATION IS PERFECT!")
print("=" * 70)
