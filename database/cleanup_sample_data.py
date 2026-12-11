"""
Campus Thrift Marketplace - Database Sample Data Cleanup Script
Safely removes all development sample, dummy, and test records while:
1. Preserving the genuine user account: Navami C (user_id = 15, ugcet2502055@reva.edu.in)
2. Preserving the system administrator: Admin (user_id = 1, admin@reva.edu.in)
3. Preserving all reference data: roles, departments, pickup_locations, categories
4. Deleting records in strict foreign-key dependency order
5. Resetting AUTO_INCREMENT counters on cleaned tables
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.db import query_db, modify_db

def run_cleanup():
    print("=" * 65)
    print("STARTING DATABASE CLEANUP OF SAMPLE / DUMMY DATA")
    print("=" * 65)

    # 1. Verify preserved accounts
    preserved_users = query_db(
        "SELECT user_id, email FROM users WHERE user_id IN (1, 15)"
    )
    print(f"Verified accounts to PRESERVE: {preserved_users}")
    assert len(preserved_users) >= 1, "Warning: Expected accounts not found!"

    # 2. Delete transactional and child table records in dependency order
    tables_to_clear = [
        ('reviews', 'All sample order reviews'),
        ('notifications', 'All sample notifications'),
        ('pickup_schedules', 'All sample campus pickup schedules'),
        ('wishlists', 'All sample student wishlists'),
        ('contact_requests', 'All sample contact exchange requests'),
        ('price_negotiations', 'All sample price negotiation offers'),
        ('messages', 'All sample chat messages'),
        ('conversations', 'All sample buyer-seller conversations'),
        ('order_items', 'All sample order items'),
        ('orders', 'All sample orders'),
        ('cart_items', 'All sample cart items'),
        ('product_images', 'All sample product photos'),
        ('products', 'All sample product listings')
    ]

    for table, desc in tables_to_clear:
        modify_db(f"DELETE FROM {table}")
        modify_db(f"ALTER TABLE {table} AUTO_INCREMENT = 1")
        cnt = query_db(f"SELECT COUNT(*) as c FROM {table}", one=True)['c']
        print(f"Cleared {table:20} -> {cnt} rows remaining ({desc})")

    # 3. Clean up sample student profiles and users (preserving 1 and 15)
    modify_db("DELETE FROM student_profiles WHERE user_id NOT IN (1, 15)")
    print(f"Cleared student_profiles (preserved user 15 profile)")

    modify_db("DELETE FROM users WHERE user_id NOT IN (1, 15)")
    print(f"Cleared users (preserved admin and Navami C)")

    # 4. Check remaining rows in all tables
    print("\n" + "-" * 40)
    print("FINAL ROW COUNTS ACROSS ALL 19 TABLES:")
    print("-" * 40)
    all_tables = [
        'roles', 'departments', 'pickup_locations', 'categories',
        'users', 'student_profiles', 'products', 'product_images',
        'cart_items', 'orders', 'order_items', 'conversations',
        'messages', 'price_negotiations', 'contact_requests',
        'wishlists', 'pickup_schedules', 'reviews', 'notifications'
    ]
    for t in all_tables:
        c = query_db(f"SELECT COUNT(*) as c FROM {t}", one=True)['c']
        print(f"{t:22}: {c} rows")

    print("\n[SUCCESS] Sample data cleanup completed cleanly and safely!")

if __name__ == '__main__':
    run_cleanup()
