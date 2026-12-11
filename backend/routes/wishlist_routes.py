"""
=============================================================================
Campus Thrift Marketplace - Wishlist Routes
Allows students to bookmark and track items of interest.
=============================================================================
"""

from flask import Blueprint, jsonify, session
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

wishlist_bp = Blueprint('wishlist_bp', __name__, url_prefix='/api/wishlist')

@wishlist_bp.route('', methods=['GET'])
@login_required
def get_wishlist():
    """
    Returns all products bookmarked in the authenticated student's wishlist.
    """
    user_id = session['user_id']
    items = query_db(
        """
        SELECT w.wishlist_id, w.added_at, p.product_id, p.title, p.price,
               p.item_condition, p.status, c.category_name,
               sp.full_name AS seller_name, img.image_url AS primary_image_url
        FROM wishlists w
        JOIN products p ON w.product_id = p.product_id
        JOIN categories c ON p.category_id = c.category_id
        JOIN student_profiles sp ON p.seller_id = sp.user_id
        LEFT JOIN product_images img ON p.product_id = img.product_id AND img.is_primary = TRUE
        WHERE w.user_id = %s
        ORDER BY w.added_at DESC
        """,
        (user_id,)
    )

    return jsonify({"success": True, "count": len(items), "wishlist": items}), 200

@wishlist_bp.route('/<int:product_id>', methods=['POST'])
@login_required
def add_to_wishlist(product_id):
    """
    Adds a product to the student's wishlist.
    """
    user_id = session['user_id']

    product = query_db("SELECT product_id FROM products WHERE product_id = %s", (product_id,), one=True)
    if not product:
        return jsonify({"success": False, "error": "Product not found."}), 404

    existing = query_db("SELECT wishlist_id FROM wishlists WHERE user_id = %s AND product_id = %s", (user_id, product_id), one=True)
    if existing:
        return jsonify({"success": True, "message": "Product is already in your wishlist."}), 200

    modify_db("INSERT INTO wishlists (user_id, product_id) VALUES (%s, %s)", (user_id, product_id))
    return jsonify({"success": True, "message": "Product added to wishlist."}), 201

@wishlist_bp.route('/<int:product_id>', methods=['DELETE'])
@login_required
def remove_from_wishlist(product_id):
    """
    Removes a product from the student's wishlist.
    """
    user_id = session['user_id']
    modify_db("DELETE FROM wishlists WHERE user_id = %s AND product_id = %s", (user_id, product_id))
    return jsonify({"success": True, "message": "Product removed from wishlist."}), 200
