"""
=============================================================================
Campus Thrift Marketplace - Ratings and Reviews Routes
Enforces: ONLY completed purchases can receive reviews (Requirement 11).
=============================================================================
"""

from flask import Blueprint, request, jsonify, session
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

review_bp = Blueprint('review_bp', __name__, url_prefix='/api/reviews')

@review_bp.route('', methods=['POST'])
@login_required
def create_review():
    """
    Submits a rating and written feedback review for a transaction.
    Enforces:
    1. Order must have status = 'completed'.
    2. Reviewer must be a participant (buyer or seller).
    3. Rating must be an integer between 1 and 5.
    4. Each participant can review only once per order (preventing duplicate reviews).
    """
    reviewer_id = session['user_id']
    data = request.get_json() or {}
    order_id = data.get('order_id')
    rating = data.get('rating')
    comment = data.get('comment', '').strip()

    if not order_id or rating is None:
        return jsonify({"success": False, "error": "Order ID and rating are required."}), 400

    try:
        rating_int = int(rating)
        if rating_int < 1 or rating_int > 5:
            return jsonify({"success": False, "error": "Rating must be an integer between 1 and 5."}), 400
    except ValueError:
        return jsonify({"success": False, "error": "Rating must be a valid number."}), 400

    # 1. Fetch order details
    order = query_db(
        "SELECT order_id, buyer_id, seller_id, order_status FROM orders WHERE order_id = %s",
        (order_id,),
        one=True
    )
    if not order:
        return jsonify({"success": False, "error": "Order not found."}), 404

    # 2. Enforce only completed orders can receive reviews
    if order['order_status'] != 'completed':
        return jsonify({
            "success": False, 
            "error": f"Reviews are restricted to completed exchanges. Order status is currently '{order['order_status']}'."
        }), 400

    # 3. Determine reviewee
    if reviewer_id == order['buyer_id']:
        reviewee_id = order['seller_id']
    elif reviewer_id == order['seller_id']:
        reviewee_id = order['buyer_id']
    else:
        return jsonify({"success": False, "error": "Unauthorized. You are not a participant in this order."}), 403

    # 4. Check if review already submitted
    existing = query_db(
        "SELECT review_id FROM reviews WHERE order_id = %s AND reviewer_id = %s",
        (order_id, reviewer_id),
        one=True
    )
    if existing:
        return jsonify({"success": False, "error": "You have already submitted a review for this order."}), 409

    review_id = modify_db(
        """
        INSERT INTO reviews (order_id, reviewer_id, reviewee_id, rating, comment)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (order_id, reviewer_id, reviewee_id, rating_int, comment or None),
        return_id=True
    )

    # Notify reviewee
    modify_db(
        """
        INSERT INTO notifications (user_id, title, message, notification_type, reference_id)
        VALUES (%s, 'New Rating Received', %s, 'system', %s)
        """,
        (reviewee_id, f"A student rated your recent exchange {rating_int} stars.", review_id)
    )

    return jsonify({"success": True, "message": "Review submitted successfully!", "review_id": review_id}), 201

@review_bp.route('/user/<int:user_id>', methods=['GET'])
def get_user_reviews(user_id):
    """
    Returns all reviews received by a student along with average rating score.
    """
    reviews = query_db(
        """
        SELECT r.review_id, r.order_id, r.rating, r.comment, r.created_at,
               sp.full_name AS reviewer_name, sp.roll_number AS reviewer_roll
        FROM reviews r
        JOIN student_profiles sp ON r.reviewer_id = sp.user_id
        WHERE r.reviewee_id = %s
        ORDER BY r.created_at DESC
        """,
        (user_id,)
    )

    avg_data = query_db(
        "SELECT COUNT(*) AS total_reviews, COALESCE(ROUND(AVG(rating), 2), 0.0) AS avg_rating FROM reviews WHERE reviewee_id = %s",
        (user_id,),
        one=True
    )

    return jsonify({
        "success": True, 
        "summary": avg_data,
        "reviews": reviews
    }), 200
