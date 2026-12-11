"""
=============================================================================
Campus Thrift Marketplace - Consent-Based Contact Sharing Routes
Guarantees student phone privacy: phone numbers are disclosed ONLY
when the target student explicitly approves a contact request.
=============================================================================
"""

from flask import Blueprint, request, jsonify, session
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

contact_bp = Blueprint('contact_bp', __name__, url_prefix='/api/contacts')

@contact_bp.route('/request', methods=['POST'])
@login_required
def request_contact():
    """
    Submits a formal request to share phone contact details with another student.
    """
    requester_id = session['user_id']
    data = request.get_json() or {}
    target_user_id = data.get('target_user_id')
    product_id = data.get('product_id')

    if not target_user_id:
        return jsonify({"success": False, "error": "Target student user ID is required."}), 400

    if requester_id == target_user_id:
        return jsonify({"success": False, "error": "You cannot request your own contact details."}), 400

    # Check if request already exists
    existing = query_db(
        """
        SELECT request_id, status FROM contact_requests
        WHERE requester_id = %s AND target_user_id = %s AND (product_id = %s OR product_id IS NULL)
        """,
        (requester_id, target_user_id, product_id),
        one=True
    )
    if existing:
        return jsonify({"success": True, "message": f"Contact request is already {existing['status']}."}), 200

    req_id = modify_db(
        """
        INSERT INTO contact_requests (requester_id, target_user_id, product_id, status)
        VALUES (%s, %s, %s, 'pending')
        """,
        (requester_id, target_user_id, product_id),
        return_id=True
    )

    # Notify target student
    modify_db(
        """
        INSERT INTO notifications (user_id, title, message, notification_type, reference_id)
        VALUES (%s, 'Contact Sharing Request', 'A student has requested your phone contact details.', 'system', %s)
        """,
        (target_user_id, req_id)
    )

    return jsonify({"success": True, "message": "Contact sharing request sent.", "request_id": req_id}), 201

@contact_bp.route('/requests', methods=['GET'])
@login_required
def list_contact_requests():
    """
    Retrieves all incoming and outgoing contact exchange requests.
    """
    user_id = session['user_id']
    incoming = query_db(
        """
        SELECT cr.request_id, cr.status, cr.requested_at, cr.responded_at,
               sp.full_name AS requester_name, sp.roll_number AS requester_roll,
               p.title AS product_title
        FROM contact_requests cr
        JOIN student_profiles sp ON cr.requester_id = sp.user_id
        LEFT JOIN products p ON cr.product_id = p.product_id
        WHERE cr.target_user_id = %s
        ORDER BY cr.requested_at DESC
        """,
        (user_id,)
    )

    outgoing = query_db(
        """
        SELECT cr.request_id, cr.status, cr.requested_at, cr.responded_at,
               sp.full_name AS target_name, sp.roll_number AS target_roll,
               p.title AS product_title
        FROM contact_requests cr
        JOIN student_profiles sp ON cr.target_user_id = sp.user_id
        LEFT JOIN products p ON cr.product_id = p.product_id
        WHERE cr.requester_id = %s
        ORDER BY cr.requested_at DESC
        """,
        (user_id,)
    )

    return jsonify({"success": True, "incoming_requests": incoming, "outgoing_requests": outgoing}), 200

@contact_bp.route('/requests/<int:req_id>', methods=['PUT'])
@login_required
def respond_contact_request(req_id):
    """
    Approves or declines an incoming contact sharing request.
    """
    user_id = session['user_id']
    data = request.get_json() or {}
    action = data.get('action')  # 'accept' or 'reject'

    if action not in ['accept', 'reject']:
        return jsonify({"success": False, "error": "Action must be 'accept' or 'reject'."}), 400

    req = query_db("SELECT requester_id, target_user_id FROM contact_requests WHERE request_id = %s", (req_id,), one=True)
    if not req or req['target_user_id'] != user_id:
        return jsonify({"success": False, "error": "Unauthorized or request not found."}), 403

    status_str = 'accepted' if action == 'accept' else 'rejected'
    modify_db(
        "UPDATE contact_requests SET status = %s, responded_at = CURRENT_TIMESTAMP WHERE request_id = %s",
        (status_str, req_id)
    )

    # Notify requester
    modify_db(
        """
        INSERT INTO notifications (user_id, title, message, notification_type, reference_id)
        VALUES (%s, 'Contact Request Update', %s, 'system', %s)
        """,
        (req['requester_id'], f"Your contact sharing request was {status_str}.", req_id)
    )

    return jsonify({"success": True, "message": f"Contact request {status_str}."}), 200

@contact_bp.route('/shared/<int:target_user_id>', methods=['GET'])
@login_required
def get_shared_contact(target_user_id):
    """
    Returns the target student's phone number ONLY IF an approved request exists.
    """
    user_id = session['user_id']

    if user_id == target_user_id:
        profile = query_db("SELECT phone_number FROM student_profiles WHERE user_id = %s", (user_id,), one=True)
        return jsonify({"success": True, "phone_number": profile['phone_number'] if profile else None}), 200

    # Verify approved consent
    consent = query_db(
        """
        SELECT request_id FROM contact_requests
        WHERE status = 'accepted' 
          AND ((requester_id = %s AND target_user_id = %s)
            OR (requester_id = %s AND target_user_id = %s))
        """,
        (user_id, target_user_id, target_user_id, user_id),
        one=True
    )

    if not consent:
        return jsonify({
            "success": False, 
            "error": "Access denied. Contact details have not been shared by this student."
        }), 403

    profile = query_db("SELECT full_name, phone_number FROM student_profiles WHERE user_id = %s", (target_user_id,), one=True)
    return jsonify({
        "success": True, 
        "student_name": profile['full_name'],
        "phone_number": profile['phone_number']
    }), 200
