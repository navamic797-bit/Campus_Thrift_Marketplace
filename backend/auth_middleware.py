"""
=============================================================================
Campus Thrift Marketplace - Authentication & Access Control Middleware
Provides session-based login guards, role-based admin checks,
and cryptographically secure expiring verification tokens.
=============================================================================
"""

import os
from functools import wraps
from flask import session, jsonify
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadTimeSignature

# Secret key used for cryptographic token signing
SECRET_KEY = os.getenv('SECRET_KEY', 'campus_thrift_dev_secret_key_change_in_production_2026')
TOKEN_EXPIRATION_HOURS = int(os.getenv('TOKEN_EXPIRATION_HOURS', 24))

serializer = URLSafeTimedSerializer(SECRET_KEY)

def generate_verification_token(email):
    """
    Generates a cryptographically signed, expiring token for college email verification.
    """
    return serializer.dumps(email, salt='email-verification-salt')

def verify_token(token, max_age_seconds=None):
    """
    Validates the token signature and verifies it has not expired.
    
    :param token: The verification token string
    :param max_age_seconds: Max validity duration in seconds (defaults to TOKEN_EXPIRATION_HOURS)
    :return: (is_valid, email_or_error_message)
    """
    if max_age_seconds is None:
        max_age_seconds = TOKEN_EXPIRATION_HOURS * 3600

    try:
        email = serializer.loads(token, salt='email-verification-salt', max_age=max_age_seconds)
        return True, email
    except SignatureExpired:
        return False, "Verification token has expired. Please request a new one."
    except BadTimeSignature:
        return False, "Invalid verification token signature."
    except Exception as e:
        return False, f"Invalid token: {str(e)}"

def login_required(f):
    """
    Decorator to protect routes that require authenticated student or admin sessions.
    Returns 401 Unauthorized if no active session exists.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({
                "success": False,
                "error": "Authentication required. Please log in to continue."
            }), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """
    Decorator to restrict access exclusively to users with the 'admin' role.
    Returns 403 Forbidden if the user is authenticated but not an administrator.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({
                "success": False,
                "error": "Authentication required. Please log in as an administrator."
            }), 401
        
        if session.get('role') != 'admin':
            return jsonify({
                "success": False,
                "error": "Access denied. Administrator privileges required."
            }), 403
            
        return f(*args, **kwargs)
    return decorated_function
