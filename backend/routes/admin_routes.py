"""
=============================================================================
Campus Thrift Marketplace - Administrative Control Routes
Protected by admin_required decorator for role-based access control.
=============================================================================
"""

from flask import Blueprint, request, jsonify
from backend.db import query_db, modify_db
from backend.auth_middleware import admin_required

admin_bp = Blueprint('admin_bp', __name__, url_prefix='/api/admin')

@admin_bp.route('/metrics', methods=['GET'])
@admin_required
def get_metrics():
    """
    Returns platform-wide aggregate metrics for the college administrator dashboard.
    Leverages the optimized view_admin_metrics.
    """
    metrics = query_db("SELECT * FROM view_admin_metrics", one=True)
    return jsonify({"success": True, "metrics": metrics}), 200

@admin_bp.route('/users', methods=['GET'])
@admin_required
def list_users():
    """
    Retrieves all registered students, their verification status, and academic details.
    """
    users = query_db(
        """
        SELECT u.user_id, u.email, u.is_verified, u.account_status, u.created_at,
               sp.full_name, sp.roll_number, sp.academic_year, sp.semester,
               d.department_name, d.department_code,
               (SELECT COUNT(*) FROM products WHERE seller_id = u.user_id) AS total_listings
        FROM users u
        LEFT JOIN student_profiles sp ON u.user_id = sp.user_id
        LEFT JOIN departments d ON sp.department_id = d.department_id
        WHERE u.role_id = 2
        ORDER BY u.created_at DESC
        """
    )
    return jsonify({"success": True, "count": len(users), "users": users}), 200

@admin_bp.route('/users/<int:user_id>/status', methods=['PUT'])
@admin_required
def update_user_status(user_id):
    """
    Suspends or reactivates a student account.
    """
    data = request.get_json() or {}
    new_status = data.get('status')  # 'active', 'suspended', 'pending_verification'

    if new_status not in ['active', 'suspended', 'pending_verification']:
        return jsonify({"success": False, "error": "Invalid account status value."}), 400

    modify_db("UPDATE users SET account_status = %s WHERE user_id = %s", (new_status, user_id))
    return jsonify({"success": True, "message": f"User status updated to '{new_status}'."}), 200

@admin_bp.route('/products', methods=['GET'])
@admin_required
def list_all_products():
    """
    Returns all product listings across all statuses for administrative moderation.
    """
    products = query_db(
        """
        SELECT p.product_id, p.title, p.price, p.status, p.created_at,
               c.category_name, sp.full_name AS seller_name, sp.roll_number AS seller_roll
        FROM products p
        JOIN categories c ON p.category_id = c.category_id
        JOIN student_profiles sp ON p.seller_id = sp.user_id
        ORDER BY p.created_at DESC
        """
    )
    return jsonify({"success": True, "count": len(products), "products": products}), 200

@admin_bp.route('/products/<int:product_id>/status', methods=['PUT'])
@admin_required
def moderate_product(product_id):
    """
    Moderates a product listing (e.g., marks prohibited items as 'archived').
    """
    data = request.get_json() or {}
    new_status = data.get('status')  # 'available', 'reserved', 'sold', 'archived'

    if new_status not in ['available', 'reserved', 'sold', 'archived']:
        return jsonify({"success": False, "error": "Invalid status value."}), 400

    modify_db("UPDATE products SET status = %s WHERE product_id = %s", (new_status, product_id))
    return jsonify({"success": True, "message": f"Product status set to '{new_status}'."}), 200

@admin_bp.route('/categories', methods=['POST'])
@admin_required
def add_category():
    """
    Adds a new product category to the college catalog.
    """
    data = request.get_json() or {}
    name = data.get('category_name', '').strip()
    description = data.get('description', '').strip()

    if not name:
        return jsonify({"success": False, "error": "Category name is required."}), 400

    cat_id = modify_db(
        "INSERT INTO categories (category_name, description, is_active) VALUES (%s, %s, TRUE)",
        (name, description or None),
        return_id=True
    )

    return jsonify({"success": True, "message": "Category added successfully.", "category_id": cat_id}), 201
