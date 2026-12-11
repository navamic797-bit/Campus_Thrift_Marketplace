"""
=============================================================================
Campus Thrift Marketplace - Order Management Routes
Handles product reservations, order status lifecycles, and handoff tracking.
Enforces: One order belongs strictly to one buyer and one seller.
Note: No payment gateway or Payments table involved.
=============================================================================
"""

import time
import random
from flask import Blueprint, request, jsonify, session
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

order_bp = Blueprint('order_bp', __name__, url_prefix='/api/orders')

def generate_order_number():
    """Generates a human-readable unique order tracking number."""
    timestamp = time.strftime('%Y%m%d')
    random_digits = random.randint(1000, 9999)
    return f"ORD-{timestamp}-{random_digits}"

@order_bp.route('', methods=['POST'])
@login_required
def create_order():
    """
    Creates an order reservation for a product.
    Guarantees:
    1. Buyer cannot buy their own product.
    2. One order belongs to exactly one buyer and one seller.
    3. Product status updates from 'available' to 'reserved'.
    """
    buyer_id = session['user_id']
    data = request.get_json() or {}
    product_id = data.get('product_id')
    agreed_price = data.get('agreed_price')  # Optional if negotiated

    if not product_id:
        return jsonify({"success": False, "error": "Product ID is required."}), 400

    product = query_db(
        "SELECT product_id, seller_id, title, price, status FROM products WHERE product_id = %s",
        (product_id,),
        one=True
    )

    if not product:
        return jsonify({"success": False, "error": "Product not found."}), 404

    seller_id = product['seller_id']

    if seller_id == buyer_id:
        return jsonify({"success": False, "error": "Self-purchase is forbidden by college rules."}), 400

    if product['status'] != 'available':
        return jsonify({"success": False, "error": f"Product is currently {product['status']} and cannot be reserved."}), 400

    final_price = float(agreed_price) if agreed_price is not None else float(product['price'])
    order_number = generate_order_number()

    try:
        # 1. Create order record
        order_id = modify_db(
            """
            INSERT INTO orders (order_number, buyer_id, seller_id, total_amount, order_status)
            VALUES (%s, %s, %s, %s, 'pending')
            """,
            (order_number, buyer_id, seller_id, final_price),
            return_id=True
        )

        # 2. Create order line item
        modify_db(
            "INSERT INTO order_items (order_id, product_id, agreed_price) VALUES (%s, %s, %s)",
            (order_id, product_id, final_price)
        )

        # 3. Reserve product
        modify_db("UPDATE products SET status = 'reserved' WHERE product_id = %s", (product_id,))

        # 4. Remove from buyer cart if present
        modify_db("DELETE FROM cart_items WHERE buyer_id = %s AND product_id = %s", (buyer_id, product_id))

        # 5. Notify the seller
        modify_db(
            """
            INSERT INTO notifications (user_id, title, message, notification_type, reference_id)
            VALUES (%s, 'New Order Reservation', %s, 'order', %s)
            """,
            (seller_id, f"A student has placed an order reservation for '{product['title']}'.", order_id)
        )

        return jsonify({
            "success": True,
            "message": "Order reservation placed successfully! Awaiting seller confirmation.",
            "order_id": order_id,
            "order_number": order_number
        }), 201

    except Exception as e:
        return jsonify({"success": False, "error": f"Failed to place order: {str(e)}"}), 500

@order_bp.route('', methods=['GET'])
@login_required
def list_user_orders():
    """
    Returns all orders associated with the student (both as buyer and seller).
    """
    user_id = session['user_id']
    role_view = request.args.get('role', 'all')  # 'buyer', 'seller', or 'all'

    sql = """
        SELECT o.order_id, o.order_number, o.order_status, o.total_amount, o.created_at,
               o.buyer_id, o.seller_id,
               bp.full_name AS buyer_name, sp.full_name AS seller_name,
               p.product_id, p.title AS product_title
        FROM orders o
        JOIN student_profiles bp ON o.buyer_id = bp.user_id
        JOIN student_profiles sp ON o.seller_id = sp.user_id
        JOIN order_items oi ON o.order_id = oi.order_id
        JOIN products p ON oi.product_id = p.product_id
        WHERE 1=1
    """
    params = []

    if role_view == 'buyer':
        sql += " AND o.buyer_id = %s"
        params.append(user_id)
    elif role_view == 'seller':
        sql += " AND o.seller_id = %s"
        params.append(user_id)
    else:
        sql += " AND (o.buyer_id = %s OR o.seller_id = %s)"
        params.extend([user_id, user_id])

    sql += " ORDER BY o.created_at DESC"
    orders = query_db(sql, params)

    return jsonify({"success": True, "count": len(orders), "orders": orders}), 200

@order_bp.route('/<int:order_id>', methods=['GET'])
@login_required
def get_order_details(order_id):
    """
    Returns order details including line items and campus pickup schedule.
    """
    user_id = session['user_id']
    order = query_db(
        """
        SELECT o.order_id, o.order_number, o.order_status, o.total_amount, o.created_at,
               o.buyer_id, o.seller_id,
               bp.full_name AS buyer_name, bp.roll_number AS buyer_roll,
               sp.full_name AS seller_name, sp.roll_number AS seller_roll
        FROM orders o
        JOIN student_profiles bp ON o.buyer_id = bp.user_id
        JOIN student_profiles sp ON o.seller_id = sp.user_id
        WHERE o.order_id = %s
        """,
        (order_id,),
        one=True
    )

    if not order:
        return jsonify({"success": False, "error": "Order not found."}), 404

    if order['buyer_id'] != user_id and order['seller_id'] != user_id and session.get('role') != 'admin':
        return jsonify({"success": False, "error": "Unauthorized access to order details."}), 403

    items = query_db(
        """
        SELECT oi.order_item_id, oi.agreed_price, p.product_id, p.title, p.item_condition
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        WHERE oi.order_id = %s
        """,
        (order_id,)
    )
    order['items'] = items

    # Pickup schedule
    pickup = query_db(
        """
        SELECT ps.schedule_id, ps.scheduled_time, ps.status, ps.notes,
               pl.location_name, pl.landmark_description
        FROM pickup_schedules ps
        JOIN pickup_locations pl ON ps.location_id = pl.location_id
        WHERE ps.order_id = %s
        """,
        (order_id,),
        one=True
    )
    order['pickup_schedule'] = pickup

    return jsonify({"success": True, "order": order}), 200

@order_bp.route('/<int:order_id>/status', methods=['PUT'])
@login_required
def update_order_status(order_id):
    """
    Updates the lifecycle status of an order ('confirmed', 'completed', 'cancelled').
    """
    user_id = session['user_id']
    data = request.get_json() or {}
    new_status = data.get('status')

    valid_statuses = ['confirmed', 'completed', 'cancelled']
    if new_status not in valid_statuses:
        return jsonify({"success": False, "error": f"Invalid status. Must be one of {valid_statuses}."}), 400

    order = query_db(
        "SELECT order_id, buyer_id, seller_id, order_status FROM orders WHERE order_id = %s",
        (order_id,),
        one=True
    )
    if not order:
        return jsonify({"success": False, "error": "Order not found."}), 404

    buyer_id = order['buyer_id']
    seller_id = order['seller_id']

    if user_id != buyer_id and user_id != seller_id and session.get('role') != 'admin':
        return jsonify({"success": False, "error": "Unauthorized to update this order."}), 403

    # Business rules:
    # If cancelled -> products return to 'available'
    # If completed -> products update to 'sold'
    items = query_db("SELECT product_id FROM order_items WHERE order_id = %s", (order_id,))

    modify_db("UPDATE orders SET order_status = %s WHERE order_id = %s", (new_status, order_id))

    if new_status == 'cancelled':
        for item in items:
            modify_db("UPDATE products SET status = 'available' WHERE product_id = %s", (item['product_id'],))
        
        # Notify the other party
        recipient = buyer_id if user_id == seller_id else seller_id
        modify_db(
            "INSERT INTO notifications (user_id, title, message, notification_type, reference_id) VALUES (%s, 'Order Cancelled', 'An order reservation was cancelled.', 'order', %s)",
            (recipient, order_id)
        )

    elif new_status == 'completed':
        for item in items:
            modify_db("UPDATE products SET status = 'sold' WHERE product_id = %s", (item['product_id'],))

        # Notify buyer to leave a review
        modify_db(
            "INSERT INTO notifications (user_id, title, message, notification_type, reference_id) VALUES (%s, 'Order Completed! Leave a Review', 'Your campus exchange is complete. Please rate the experience.', 'order', %s)",
            (buyer_id, order_id)
        )

    elif new_status == 'confirmed':
        # Notify buyer
        modify_db(
            "INSERT INTO notifications (user_id, title, message, notification_type, reference_id) VALUES (%s, 'Order Confirmed', 'The seller has confirmed your reservation. Schedule a campus pickup now.', 'order', %s)",
            (buyer_id, order_id)
        )

    return jsonify({"success": True, "message": f"Order status updated to '{new_status}'."}), 200
