"""
=============================================================================
Campus Thrift Marketplace - Notification Routes
Provides in-app notification feed for messages, offers, and order events.
=============================================================================
"""

from flask import Blueprint, jsonify, session
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

notification_bp = Blueprint('notification_bp', __name__, url_prefix='/api/notifications')

@notification_bp.route('', methods=['GET'])
@login_required
def get_notifications():
    """
    Fetches real-time notifications for the current authenticated student.
    """
    user_id = session['user_id']
    notifications = query_db(
        """
        SELECT notification_id, title, message, notification_type, reference_id,
               is_read, created_at
        FROM notifications
        WHERE user_id = %s
        ORDER BY created_at DESC
        """,
        (user_id,)
    )

    unread_count = sum(1 for n in notifications if not n['is_read'])

    return jsonify({
        "success": True, 
        "unread_count": unread_count,
        "notifications": notifications
    }), 200

@notification_bp.route('/<int:notif_id>/read', methods=['PUT'])
@login_required
def mark_as_read(notif_id):
    """
    Marks a single notification as read.
    """
    user_id = session['user_id']
    modify_db(
        "UPDATE notifications SET is_read = TRUE WHERE notification_id = %s AND user_id = %s",
        (notif_id, user_id)
    )
    return jsonify({"success": True, "message": "Notification marked as read."}), 200

@notification_bp.route('/read-all', methods=['PUT'])
@login_required
def mark_all_as_read():
    """
    Marks all notifications for the user as read.
    """
    user_id = session['user_id']
    modify_db("UPDATE notifications SET is_read = TRUE WHERE user_id = %s", (user_id,))
    return jsonify({"success": True, "message": "All notifications marked as read."}), 200
