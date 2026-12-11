"""
=============================================================================
Campus Thrift Marketplace - Campus Pickup Scheduling Routes
Coordinates safe, on-campus physical handoffs at pre-approved landmarks.
=============================================================================
"""

from flask import Blueprint, request, jsonify, session
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

pickup_bp = Blueprint('pickup_bp', __name__, url_prefix='/api/pickups')

@pickup_bp.route('/locations', methods=['GET'])
def get_locations():
    """
    Returns list of pre-approved, safe campus pickup locations.
    """
    locations = query_db(
        "SELECT location_id, location_name, landmark_description FROM pickup_locations WHERE is_active = TRUE"
    )
    return jsonify({"success": True, "locations": locations}), 200

@pickup_bp.route('/schedule', methods=['POST'])
@login_required
def schedule_pickup():
    """
    Proposes an in-person meeting date/time and campus location for an order.
    """
    user_id = session['user_id']
    data = request.get_json() or {}
    order_id = data.get('order_id')
    location_id = data.get('location_id')
    scheduled_time = data.get('scheduled_time')
    notes = data.get('notes', '').strip()

    if not order_id or not location_id or not scheduled_time:
        return jsonify({"success": False, "error": "Order ID, location ID, and scheduled time are required."}), 400

    order = query_db("SELECT buyer_id, seller_id, order_status FROM orders WHERE order_id = %s", (order_id,), one=True)
    if not order:
        return jsonify({"success": False, "error": "Order not found."}), 404

    if user_id != order['buyer_id'] and user_id != order['seller_id']:
        return jsonify({"success": False, "error": "Unauthorized to schedule pickup for this order."}), 403

    schedule_id = modify_db(
        """
        INSERT INTO pickup_schedules (order_id, location_id, proposed_by, scheduled_time, status, notes)
        VALUES (%s, %s, %s, %s, 'proposed', %s)
        """,
        (order_id, location_id, user_id, scheduled_time, notes),
        return_id=True
    )

    # Notify counter-party
    recipient_id = order['seller_id'] if user_id == order['buyer_id'] else order['buyer_id']
    modify_db(
        """
        INSERT INTO notifications (user_id, title, message, notification_type, reference_id)
        VALUES (%s, 'Pickup Schedule Proposed', %s, 'pickup', %s)
        """,
        (recipient_id, f"A pickup time has been proposed for order #{order_id}.", schedule_id)
    )

    return jsonify({"success": True, "message": "Pickup schedule proposed.", "schedule_id": schedule_id}), 201

@pickup_bp.route('/schedule/<int:schedule_id>', methods=['PUT'])
@login_required
def update_schedule(schedule_id):
    """
    Confirms, reschedules, or marks a pickup as completed.
    """
    user_id = session['user_id']
    data = request.get_json() or {}
    status = data.get('status')  # 'confirmed', 'completed', 'rescheduled', 'cancelled'
    new_time = data.get('scheduled_time')

    schedule = query_db(
        """
        SELECT ps.schedule_id, ps.order_id, o.buyer_id, o.seller_id
        FROM pickup_schedules ps
        JOIN orders o ON ps.order_id = o.order_id
        WHERE ps.schedule_id = %s
        """,
        (schedule_id,),
        one=True
    )
    if not schedule:
        return jsonify({"success": False, "error": "Schedule not found."}), 404

    if user_id != schedule['buyer_id'] and user_id != schedule['seller_id'] and session.get('role') != 'admin':
        return jsonify({"success": False, "error": "Unauthorized."}), 403

    modify_db(
        """
        UPDATE pickup_schedules 
        SET status = COALESCE(%s, status),
            scheduled_time = COALESCE(%s, scheduled_time)
        WHERE schedule_id = %s
        """,
        (status, new_time, schedule_id)
    )

    # Notify counter-party
    recipient_id = schedule['seller_id'] if user_id == schedule['buyer_id'] else schedule['buyer_id']
    modify_db(
        """
        INSERT INTO notifications (user_id, title, message, notification_type, reference_id)
        VALUES (%s, 'Pickup Schedule Updated', %s, 'pickup', %s)
        """,
        (recipient_id, f"Pickup schedule was updated to '{status}'.", schedule_id)
    )

    return jsonify({"success": True, "message": f"Pickup schedule updated to '{status}'."}), 200

@pickup_bp.route('/order/<int:order_id>', methods=['GET'])
@login_required
def get_order_pickup(order_id):
    """
    Fetches the pickup schedule for a specific order.
    """
    schedule = query_db(
        """
        SELECT ps.schedule_id, ps.order_id, ps.scheduled_time, ps.status, ps.notes,
               pl.location_name, pl.landmark_description, sp.full_name AS proposed_by_name
        FROM pickup_schedules ps
        JOIN pickup_locations pl ON ps.location_id = pl.location_id
        JOIN student_profiles sp ON ps.proposed_by = sp.user_id
        WHERE ps.order_id = %s
        ORDER BY ps.created_at DESC
        LIMIT 1
        """,
        (order_id,),
        one=True
    )
    return jsonify({"success": True, "schedule": schedule}), 200
