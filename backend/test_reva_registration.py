"""
End-to-End Registration & Verification Test for REVA University (@reva.edu.in)
Validates:
1. Rejection of non-institutional emails (@gmail.com, @college.edu, @yahoo.com)
2. Acceptance of valid @reva.edu.in student email
3. Correct insertion into MySQL 'users' and 'student_profiles' tables
4. Expiring email verification token workflow and account activation
5. Successful login of the newly verified student
"""

import urllib.request
import urllib.error
import json
import os
import sys

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.db import query_db, modify_db

BASE_URL = "http://127.0.0.1:5000/api"

def api_post(endpoint, payload):
    url = f"{BASE_URL}{endpoint}"
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode('utf-8'))

def api_get(endpoint):
    url = f"{BASE_URL}{endpoint}"
    req = urllib.request.Request(url, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode('utf-8'))

def run_tests():
    print("=" * 65)
    print("REVA UNIVERSITY REGISTRATION FLOW VERIFICATION TEST")
    print("=" * 65)

    # Clean up any leftover test student from previous runs
    test_email = "tejas.kumar@reva.edu.in"
    test_roll = "22REVA099"
    existing = query_db("SELECT user_id FROM users WHERE email = %s", (test_email,), one=True)
    if existing:
        modify_db("DELETE FROM student_profiles WHERE user_id = %s", (existing['user_id'],))
        modify_db("DELETE FROM users WHERE user_id = %s", (existing['user_id'],))
        print(f"[PRE-TEST CLEANUP] Removed prior test user {test_email}")

    # 1. Test Auth Config endpoint
    print("\n--- TEST 1: Check Auth Config Endpoint ---")
    status, config = api_get("/auth/config")
    print(f"Status: {status}")
    print(f"Config: {config}")
    assert status == 200, f"Expected 200, got {status}"
    assert config.get('college_domain') == 'reva.edu.in', f"Unexpected domain: {config.get('college_domain')}"
    assert config.get('allowed_email_suffix') == '@reva.edu.in', f"Unexpected suffix: {config.get('allowed_email_suffix')}"
    print("[PASS] Centralized auth config correctly serves @reva.edu.in!")

    # 2. Test rejection of unrelated domains
    print("\n--- TEST 2: Rejection of Non-REVA Domains ---")
    bad_domains = [
        "outsider@gmail.com",
        "intruder@yahoo.com",
        "former_student@college.edu",
        "random@outlook.com"
    ]
    for bad_email in bad_domains:
        payload = {
            "email": bad_email,
            "password": "Password@123",
            "full_name": "Test Outsider",
            "roll_number": "BAD001",
            "department_id": 1
        }
        st, res = api_post("/auth/register", payload)
        print(f"Testing '{bad_email}': HTTP {st} -> {res.get('error')}")
        assert st == 400, f"Expected 400 for {bad_email}, got {st}"
        assert "restricted to REVA University" in res.get('error', ''), f"Unexpected error message: {res.get('error')}"
    print("[PASS] All non-reva.edu.in domains strictly rejected!")

    # 3. Test successful registration with @reva.edu.in
    print("\n--- TEST 3: Register Valid Student with @reva.edu.in ---")
    student_payload = {
        "email": test_email,
        "password": "Password@123",
        "full_name": "Tejas Kumar",
        "roll_number": test_roll,
        "department_id": 1,
        "academic_year": 3,
        "semester": 5,
        "hostel_or_day_scholar": "hosteller",
        "phone_number": "9845012345",
        "bio": "3rd year CSE student interested in robotics and web tech."
    }
    st, res = api_post("/auth/register", student_payload)
    print(f"Status: {st}")
    print(f"Response: {res}")
    assert st == 201, f"Expected 201, got {st}"
    assert res.get('success') is True, "Registration response was not success: True"
    verification_token = res.get('verification_token')
    user_id = res.get('user_id')
    assert verification_token is not None, "Missing verification token"
    assert user_id is not None, "Missing user_id"
    print(f"[PASS] Registered user_id={user_id} with verification token generated.")

    # 4. Check MySQL Database Records directly
    print("\n--- TEST 4: Verify Direct MySQL Insertion ---")
    db_user = query_db(
        "SELECT user_id, role_id, email, is_verified, verification_token, account_status FROM users WHERE email = %s",
        (test_email,),
        one=True
    )
    print(f"MySQL Users Record: {db_user}")
    assert db_user is not None, "User record not found in MySQL Users table!"
    assert db_user['role_id'] == 2, f"Expected student role (2), got {db_user['role_id']}"
    assert db_user['is_verified'] == 0, f"Expected is_verified=0 before token verification, got {db_user['is_verified']}"
    assert db_user['account_status'] == 'pending_verification', f"Unexpected status: {db_user['account_status']}"
    assert db_user['verification_token'] == verification_token, "Stored token does not match generated token"

    db_profile = query_db(
        "SELECT profile_id, full_name, roll_number, department_id, hostel_or_day_scholar, phone_number FROM student_profiles WHERE user_id = %s",
        (user_id,),
        one=True
    )
    print(f"MySQL Student Profile Record: {db_profile}")
    assert db_profile is not None, "Student profile record not found in MySQL!"
    assert db_profile['full_name'] == "Tejas Kumar"
    assert db_profile['roll_number'] == test_roll
    print("[PASS] User and Academic Profile successfully inserted into MySQL tables!")

    # 5. Test Email Verification
    print("\n--- TEST 5: Verify Email Token Activation ---")
    v_st, v_res = api_post("/auth/verify-email", {"token": verification_token})
    print(f"Verification Status: {v_st}")
    print(f"Verification Response: {v_res}")
    assert v_st == 200, f"Expected 200, got {v_st}"
    assert v_res.get('success') is True, "Token verification failed"

    # Verify updated MySQL status
    db_user_after = query_db(
        "SELECT is_verified, verification_token, account_status FROM users WHERE user_id = %s",
        (user_id,),
        one=True
    )
    print(f"MySQL Users Record After Verification: {db_user_after}")
    assert db_user_after['is_verified'] == 1, "is_verified should now be 1 (True)"
    assert db_user_after['account_status'] == 'active', "account_status should now be 'active'"
    assert db_user_after['verification_token'] is None, "verification_token should be cleared"
    print("[PASS] Email verified and account marked active in MySQL!")

    # 6. Test Login with Verified User
    print("\n--- TEST 6: Student Login Authentication ---")
    login_st, login_res = api_post("/auth/login", {"email": test_email, "password": "Password@123"})
    print(f"Login Status: {login_st}")
    print(f"Login Response: {login_res}")
    assert login_st == 200, f"Expected 200, got {login_st}"
    assert login_res.get('success') is True, "Login failed"
    assert login_res.get('user', {}).get('email') == test_email
    assert login_res.get('user', {}).get('role') == 'student'
    print("[PASS] Student successfully logged in!")

    print("\n" + "=" * 65)
    print("ALL TESTS PASSED! Registration with @reva.edu.in is 100% verified!")
    print("=" * 65)

if __name__ == '__main__':
    run_tests()
