"""
=============================================================================
Campus Thrift Marketplace - Secure Admin Account Setup / Management Tool
Allows creating or updating the administrator account securely without
exposing passwords in plain-text or version-controlled code.
Usage:
    python backend/setup_admin.py
    python backend/setup_admin.py --email admin@reva.edu.in --password "MyPassword123"
=============================================================================
"""

import sys
import os
import argparse
import getpass
from pathlib import Path

# Add project root to sys.path
base_dir = Path(__file__).resolve().parent
project_root = base_dir.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

load_dotenv(base_dir / '.env', override=True)
load_dotenv(project_root / '.env', override=True)

from backend.db import query_db, modify_db

def setup_admin(email=None, password=None, force=False):
    college_domain = os.getenv('COLLEGE_EMAIL_DOMAIN', 'reva.edu.in').strip().lower()
    
    if not email:
        default_email = f"admin@{college_domain}"
        email = input(f"Enter administrator email [{default_email}]: ").strip() or default_email
    
    if not email.endswith(f"@{college_domain}"):
        print(f"[ERROR] Admin email must end with institutional domain: @{college_domain}")
        return False
        
    existing_admin = query_db("SELECT user_id, email FROM users WHERE role_id = 1", one=True)
    if existing_admin and not force:
        print(f"\n[INFO] An administrator account already exists: '{existing_admin['email']}' (user_id={existing_admin['user_id']})")
        update = input("Do you wish to update the administrator password? (y/N): ").strip().lower()
        if update != 'y':
            print("Operation cancelled. Existing administrator retained.")
            return True
        email = existing_admin['email']

    if not password:
        password = getpass.getpass("Enter secure password for administrator: ").strip()
        confirm = getpass.getpass("Confirm password: ").strip()
        if password != confirm:
            print("[ERROR] Passwords do not match. Aborting.")
            return False

    if len(password) < 8:
        print("[ERROR] Password must be at least 8 characters long.")
        return False

    password_hash = generate_password_hash(password)

    if existing_admin:
        modify_db(
            "UPDATE users SET email = %s, password_hash = %s, is_verified = TRUE, account_status = 'active' WHERE user_id = %s",
            (email, password_hash, existing_admin['user_id'])
        )
        print(f"[SUCCESS] Administrator account '{email}' (ID {existing_admin['user_id']}) updated successfully!")
    else:
        user_id = modify_db(
            """
            INSERT INTO users (role_id, email, password_hash, is_verified, account_status)
            VALUES (1, %s, %s, TRUE, 'active')
            """,
            (email, password_hash),
            return_id=True
        )
        print(f"[SUCCESS] New administrator account created with user_id={user_id} and email='{email}'!")

    return True

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Campus Thrift Marketplace - Admin Setup Tool")
    parser.add_argument('--email', help="Administrator college email")
    parser.add_argument('--password', help="Administrator password")
    parser.add_argument('--force', action='store_true', help="Force update existing admin without interactive prompt")
    args = parser.parse_args()

    success = setup_admin(email=args.email, password=args.password, force=args.force)
    sys.exit(0 if success else 1)
