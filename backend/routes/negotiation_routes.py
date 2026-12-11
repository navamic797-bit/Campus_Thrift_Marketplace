"""
=============================================================================
Campus Thrift Marketplace - Price Negotiation Routes
Structured offer and counter-offer tracking between students.
=============================================================================
"""

from flask import Blueprint, request, jsonify, session
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

negotiation_bp = Blueprint('negotiation_bp', __name__, url_prefix='/api/negotiations')

@negotiation_bp.route('', methods=['POST'])
@login_required
def make_offer():
    """
    Submits a formal price offer for an available product.
    """
    buyer_id = session['user_id']
    data = request.get_json() or {}
    product_id = data.get('product_id')
    offered_price = data.get('offered_price')

    if not product_id or offered_price is None:
        return jsonify({"success": False, "error": "Product ID and offered price are required."}), 400

    try:
        offer_val = float(offered_price)
        if offer_val <= 0:
            return jsonify({"success": False, "error": "Offer price must be greater than zero."}), 400
    except ValueError:
        return jsonify({"success": False, "error": "Invalid price format."}), 400

    product = query_db("SELECT seller_id, title, price, status FROM products WHERE product_id = %s", (product_id,), one=True)
    if not product:
        return jsonify({"success": False, "error": "Product not found."}), 404

    seller_id = product['seller_id']
    if buyer_id == seller_id:
        return jsonify({"success": False, "error": "You cannot negotiate a price on your own listing."}), 400

    if product['status'] != 'available':
        return jsonify({"success": False, "error": f"Cannot make an offer on a {product['status']} product."}), 400

    neg_id = modify_db(
        """
        INSERT INTO price_negotiations (product_id, buyer_id, seller_id, offered_price, status)
        VALUES (%s, %s, %s, %s, 'pending')
        """,
        (product_id, buyer_id, seller_id, offer_val),
        return_id=True
    )

    # Notify seller
    modify_db(
        """
        INSERT INTO notifications (user_id, title, message, notification_type, reference_id)
        VALUES (%s, 'New Price Offer', %s, 'offer', %s)
        """,
        (seller_id, f"A student offered ₹{offer_val:.2f} for '{product['title']}'.", neg_id)
    )

    return jsonify({
        "success": True, 
        "message": "Offer submitted successfully!",
        "negotiation_id": neg_id
    }), 201

@negotiation_bp.route('', methods=['GET'])
@login_required
def list_offers():
    """
    Lists all negotiation offers involving the current student.
    """
    user_id = session['user_id']
    offers = query_db(
        """
        SELECT pn.negotiation_id, pn.product_id, pn.offered_price, pn.counter_price,
               pn.status, pn.created_at, pn.updated_at,
               p.title AS product_title, p.price AS original_price,
               bp.full_name AS buyer_name, sp.full_name AS seller_name
        FROM price_negotiations pn
        JOIN products p ON pn.product_id = p.product_id
        JOIN student_profiles bp ON pn.buyer_id = bp.user_id
        JOIN student_profiles sp ON pn.seller_id = sp.user_id
        WHERE pn.buyer_id = %s OR pn.seller_id = %s
        ORDER BY pn.updated_at DESC
        """,
        (user_id, user_id)
    )

    return jsonify({"success": True, "count": len(offers), "offers": offers}), 200

@negotiation_bp.route('/<int:neg_id>/respond', methods=['PUT'])
@login_required
def respond_to_offer(neg_id):
    """
    Allows a seller (or buyer in counter-offers) to accept, reject, or counter.
    """
    user_id = session['user_id']
    data = request.get_json() or {}
    action = data.get('action')  # 'accept', 'reject', 'counter'
    counter_price = data.get('counter_price')

    negotiation = query_db(
        "SELECT negotiation_id, product_id, buyer_id, seller_id, offered_price, status FROM price_negotiations WHERE negotiation_id = %s",
        (neg_id,),
        one=True
    )
    if not negotiation:
        return jsonify({"success": False, "error": "Negotiation offer not found."}), 404

    buyer_id = negotiation['buyer_id']
    seller_id = negotiation['seller_id']

    if action == 'accept':
        # Seller accepts buyer's offer
        if user_id != seller_id and user_id != buyer_id:
            return jsonify({"success": False, "error": "Unauthorized action on offer."}), 403

        modify_db("UPDATE price_negotiations SET status = 'accepted' WHERE negotiation_id = %s", (neg_id,))
        
        # Notify the other party
        target_notify = buyer_id if user_id == seller_id else seller_id
        modify_db(
            "INSERT INTO notifications (user_id, title, message, notification_type, reference_id) VALUES (%s, 'Offer Accepted', 'Your price offer was accepted! You can proceed to reserve the order.', 'offer', %s)",
            (target_notify, neg_id)
        )
        return jsonify({"success": True, "message": "Offer accepted."}), 200

    elif action == 'reject':
        modify_db("UPDATE price_negotiations SET status = 'rejected' WHERE negotiation_id = %s", (neg_id,))
        target_notify = buyer_id if user_id == seller_id else seller_id
        modify_db(
            "INSERT INTO notifications (user_id, title, message, notification_type, reference_id) VALUES (%s, 'Offer Rejected', 'Your price offer was declined.', 'offer', %s)",
            (target_notify, neg_id)
        )
        return jsonify({"success": True, "message": "Offer rejected."}), 200

    elif action == 'counter':
        if not counter_price or float(counter_price) <= 0:
            return jsonify({"success": False, "error": "Valid counter price is required."}), 400

        counter_val = float(counter_price)
        modify_db(
            "UPDATE price_negotiations SET counter_price = %s, status = 'countered' WHERE negotiation_id = %s",
            (counter_val, neg_id)
        )
        target_notify = buyer_id if user_id == seller_id else seller_id
        modify_db(
            "INSERT INTO notifications (user_id, title, message, notification_type, reference_id) VALUES (%s, 'Counter Offer Received', %s, 'offer', %s)",
            (target_notify, f"A counter offer of ₹{counter_val:.2f} was proposed.", neg_id)
        )
        return jsonify({"success": True, "message": "Counter offer sent."}), 200

    return jsonify({"success": False, "error": "Invalid action. Must be 'accept', 'reject', or 'counter'."}), 400
