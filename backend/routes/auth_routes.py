"""
=============================================================================
Campus Thrift Marketplace - Authentication & Verification Routes
Handles registration, secure login/logout, and expiring email verification.
=============================================================================
"""

import os
from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from backend.db import query_db, modify_db
from backend.auth_middleware import (
    generate_verification_token, 
    verify_token, 
    login_required
)

auth_bp = Blueprint('auth_bp', __name__, url_prefix='/api/auth')

def get_college_domain():
    """Returns the configured institutional email domain, defaulting to reva.edu.in."""
    return os.getenv('COLLEGE_EMAIL_DOMAIN', 'reva.edu.in').strip().lower()

@auth_bp.route('/config', methods=['GET'])
def get_auth_config():
    """
    Returns public institutional configuration (e.g. university name and email domain).
    Ensures frontend and backend email domain rules remain centralized and consistent.
    """
    domain = get_college_domain()
    return jsonify({
        "success": True,
        "college_name": os.getenv('COLLEGE_NAME', 'REVA University'),
        "college_domain": domain,
        "allowed_email_suffix": f"@{domain}"
    }), 200

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Registers a new student user and creates their academic profile.
    Enforces college domain email restriction and issues an expiring verification token.
    """
    domain = get_college_domain()
    data = request.get_json() or {}
    
    # Required core registration fields
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    full_name = data.get('full_name', '').strip()
    roll_number = data.get('roll_number', '').strip().upper()
    department_id = data.get('department_id')
    academic_year = data.get('academic_year')
    semester = data.get('semester')
    hostel_or_day_scholar = data.get('hostel_or_day_scholar', 'day_scholar')
    phone_number = data.get('phone_number', '').strip()
    bio = data.get('bio', '').strip()

    # 1. Validation
    if not email or not password or not full_name or not roll_number or not department_id:
        return jsonify({"success": False, "error": "Missing required fields."}), 400

    expected_suffix = f"@{domain}"
    if not email.endswith(expected_suffix) or len(email) <= len(expected_suffix):
        return jsonify({
            "success": False, 
            "error": f"Registration is restricted to REVA University institutional emails ending with @{domain}"
        }), 400

    if len(password) < 6:
        return jsonify({"success": False, "error": "Password must be at least 6 characters long."}), 400

    # 2. Check if email or roll number already exists
    existing_user = query_db("SELECT user_id FROM users WHERE email = %s", (email,), one=True)
    if existing_user:
        return jsonify({"success": False, "error": "An account with this college email already exists."}), 409

    existing_roll = query_db("SELECT profile_id FROM student_profiles WHERE roll_number = %s", (roll_number,), one=True)
    if existing_roll:
        return jsonify({"success": False, "error": "A profile with this roll number already exists."}), 409

    # 3. Hash password and generate expiring verification token
    password_hash = generate_password_hash(password)
    verification_token = generate_verification_token(email)

    try:
        # Student role_id is 2
        user_id = modify_db(
            """
            INSERT INTO users (role_id, email, password_hash, is_verified, verification_token, account_status)
            VALUES (2, %s, %s, FALSE, %s, 'pending_verification')
            """,
            (email, password_hash, verification_token),
            return_id=True
        )

        modify_db(
            """
            INSERT INTO student_profiles 
            (user_id, department_id, full_name, roll_number, academic_year, semester, hostel_or_day_scholar, phone_number, bio)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (user_id, department_id, full_name, roll_number, academic_year or 1, semester or 1, hostel_or_day_scholar, phone_number or None, bio or None)
        )

        return jsonify({
            "success": True,
            "message": "Registration successful! Please verify your college email using the verification token.",
            "user_id": user_id,
            "verification_token": verification_token  # Provided for local testing and demo
        }), 201

    except Exception as e:
        return jsonify({"success": False, "error": f"Database error during registration: {str(e)}"}), 500

@auth_bp.route('/verify-email', methods=['POST'])
def verify_email():
    """
    Validates an expiring verification token and activates the student's account.
    """
    data = request.get_json() or {}
    token = data.get('token', '').strip()

    if not token:
        return jsonify({"success": False, "error": "Verification token is required."}), 400

    # Check cryptographic signature & expiration (24h)
    is_valid, result = verify_token(token)
    if not is_valid:
        return jsonify({"success": False, "error": result}), 400

    email = result
    user = query_db("SELECT user_id, is_verified, verification_token FROM users WHERE email = %s", (email,), one=True)

    if not user:
        return jsonify({"success": False, "error": "User record not found."}), 404

    if user['is_verified']:
        return jsonify({"success": True, "message": "Email is already verified. You may log in."}), 200

    if user['verification_token'] != token:
        return jsonify({"success": False, "error": "Invalid or expired verification token."}), 400

    # Mark user active and clear the one-time token
    modify_db(
        "UPDATE users SET is_verified = TRUE, account_status = 'active', verification_token = NULL WHERE user_id = %s",
        (user['user_id'],)
    )

    return jsonify({
        "success": True, 
        "message": "College email verified successfully! Your account is now active."
    }), 200

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Authenticates students and administrators, initializing a secure session.
    """
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({"success": False, "error": "Email and password are required."}), 400

    user = query_db(
        """
        SELECT u.user_id, u.email, u.password_hash, u.is_verified, u.account_status, r.role_name
        FROM users u
        JOIN roles r ON u.role_id = r.role_id
        WHERE u.email = %s
        """,
        (email,),
        one=True
    )

    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({"success": False, "error": "Invalid college email or password."}), 401

    if not user['is_verified']:
        return jsonify({
            "success": False, 
            "error": "Account not verified. Please verify your college email before logging in."
        }), 403

    if user['account_status'] == 'suspended':
        return jsonify({
            "success": False, 
            "error": "Your account has been suspended by the campus administrator."
        }), 403

    # Establish session
    session['user_id'] = user['user_id']
    session['email'] = user['email']
    session['role'] = user['role_name']

    return jsonify({
        "success": True,
        "message": f"Welcome back! Logged in as {user['role_name']}.",
        "user": {
            "user_id": user['user_id'],
            "email": user['email'],
            "role": user['role_name']
        }
    }), 200

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """
    Clears current user session.
    """
    session.clear()
    return jsonify({"success": True, "message": "Successfully logged out."}), 200

@auth_bp.route('/me', methods=['GET'])
@login_required
def get_current_user():
    """
    Retrieves the currently authenticated user's session profile.
    """
    user_id = session['user_id']
    user = query_db(
        """
        SELECT u.user_id, u.email, u.is_verified, u.account_status, r.role_name,
               sp.full_name, sp.roll_number, sp.academic_year, sp.semester,
               sp.hostel_or_day_scholar, d.department_name, d.department_code
        FROM users u
        JOIN roles r ON u.role_id = r.role_id
        LEFT JOIN student_profiles sp ON u.user_id = sp.user_id
        LEFT JOIN departments d ON sp.department_id = d.department_id
        WHERE u.user_id = %s
        """,
        (user_id,),
        one=True
    )
    return jsonify({"success": True, "user": user}), 200
