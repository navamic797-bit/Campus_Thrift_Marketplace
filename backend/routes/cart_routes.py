"""
=============================================================================
Campus Thrift Marketplace - Shopping Cart Routes
Allows students to assemble items of interest before reserving an order.
=============================================================================
"""

from flask import Blueprint, jsonify, session
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

cart_bp = Blueprint('cart_bp', __name__, url_prefix='/api/cart')

@cart_bp.route('', methods=['GET'])
@login_required
def get_cart():
    """
    Retrieves all items in the authenticated student's shopping cart.
    """
    buyer_id = session['user_id']
    items = query_db(
        """
        SELECT c.cart_item_id, c.added_at, p.product_id, p.title, p.price,
               p.item_condition, p.status, p.seller_id,
               sp.full_name AS seller_name, d.department_code AS seller_dept,
               img.image_url AS primary_image_url
        FROM cart_items c
        JOIN products p ON c.product_id = p.product_id
        JOIN student_profiles sp ON p.seller_id = sp.user_id
        JOIN departments d ON sp.department_id = d.department_id
        LEFT JOIN product_images img ON p.product_id = img.product_id AND img.is_primary = TRUE
        WHERE c.buyer_id = %s
        ORDER BY c.added_at DESC
        """,
        (buyer_id,)
    )

    total_value = sum(item['price'] for item in items if item['status'] == 'available')

    return jsonify({
        "success": True, 
        "cart_items": items,
        "total_active_value": total_value,
        "count": len(items)
    }), 200

@cart_bp.route('/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    """
    Adds a product to the cart. Ensures buyer cannot add their own product.
    """
    buyer_id = session['user_id']

    product = query_db("SELECT seller_id, status FROM products WHERE product_id = %s", (product_id,), one=True)
    if not product:
        return jsonify({"success": False, "error": "Product does not exist."}), 404

    if product['seller_id'] == buyer_id:
        return jsonify({"success": False, "error": "You cannot add your own listed product to your cart."}), 400

    if product['status'] != 'available':
        return jsonify({"success": False, "error": f"Product is currently {product['status']} and cannot be added."}), 400

    # Check if already in cart
    existing = query_db("SELECT cart_item_id FROM cart_items WHERE buyer_id = %s AND product_id = %s", (buyer_id, product_id), one=True)
    if existing:
        return jsonify({"success": True, "message": "Product is already in your cart."}), 200

    modify_db(
        "INSERT INTO cart_items (buyer_id, product_id) VALUES (%s, %s)",
        (buyer_id, product_id)
    )

    return jsonify({"success": True, "message": "Product added to cart."}), 201

@cart_bp.route('/<int:product_id>', methods=['DELETE'])
@login_required
def remove_from_cart(product_id):
    """
    Removes a single item from the student's cart.
    """
    buyer_id = session['user_id']
    modify_db("DELETE FROM cart_items WHERE buyer_id = %s AND product_id = %s", (buyer_id, product_id))
    return jsonify({"success": True, "message": "Item removed from cart."}), 200

@cart_bp.route('/clear', methods=['DELETE'])
@login_required
def clear_cart():
    """
    Empties the student's entire shopping cart.
    """
    buyer_id = session['user_id']
    modify_db("DELETE FROM cart_items WHERE buyer_id = %s", (buyer_id,))
    return jsonify({"success": True, "message": "Shopping cart cleared."}), 200
