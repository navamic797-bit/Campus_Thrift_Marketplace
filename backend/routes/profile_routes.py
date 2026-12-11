"""
=============================================================================
Campus Thrift Marketplace - Student Academic Profile Routes
Allows students to view peer academic profiles and update personal info.
=============================================================================
"""

from flask import Blueprint, request, jsonify, session
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

profile_bp = Blueprint('profile_bp', __name__, url_prefix='/api/profile')

@profile_bp.route('/<int:user_id>', methods=['GET'])
def get_student_profile(user_id):
    """
    Returns public student profile and seller ratings.
    Does NOT leak phone number unless consent has been granted.
    """
    profile = query_db(
        """
        SELECT sp.user_id, sp.full_name, sp.roll_number, sp.academic_year, sp.semester,
               sp.hostel_or_day_scholar, sp.bio, sp.profile_pic_url,
               d.department_name, d.department_code,
               (SELECT COUNT(*) FROM products WHERE seller_id = sp.user_id AND status = 'available') AS active_listings,
               (SELECT COUNT(*) FROM products WHERE seller_id = sp.user_id AND status = 'sold') AS sold_items_count,
               (SELECT COALESCE(ROUND(AVG(rating), 2), 0.0) FROM reviews WHERE reviewee_id = sp.user_id) AS avg_rating,
               (SELECT COUNT(*) FROM reviews WHERE reviewee_id = sp.user_id) AS total_reviews
        FROM student_profiles sp
        JOIN departments d ON sp.department_id = d.department_id
        WHERE sp.user_id = %s
        """,
        (user_id,),
        one=True
    )

    if not profile:
        return jsonify({"success": False, "error": "Student profile not found."}), 404

    # Determine if phone number should be disclosed
    current_user_id = session.get('user_id')
    can_see_phone = False

    if current_user_id:
        if current_user_id == user_id:
            can_see_phone = True
        else:
            # Check if an approved contact request exists
            consent = query_db(
                """
                SELECT request_id FROM contact_requests
                WHERE status = 'accepted' 
                  AND ((requester_id = %s AND target_user_id = %s) 
                    OR (requester_id = %s AND target_user_id = %s))
                """,
                (current_user_id, user_id, user_id, current_user_id),
                one=True
            )
            if consent:
                can_see_phone = True

    if can_see_phone:
        phone_record = query_db("SELECT phone_number FROM student_profiles WHERE user_id = %s", (user_id,), one=True)
        profile['phone_number'] = phone_record['phone_number'] if phone_record else None
    else:
        profile['phone_number'] = None
        profile['phone_masked'] = True

    return jsonify({"success": True, "profile": profile}), 200

@profile_bp.route('/update', methods=['PUT'])
@login_required
def update_profile():
    """
    Allows a student to update their own bio, semester, year, hostel status, and phone number.
    """
    user_id = session['user_id']
    data = request.get_json() or {}

    bio = data.get('bio')
    academic_year = data.get('academic_year')
    semester = data.get('semester')
    hostel_or_day_scholar = data.get('hostel_or_day_scholar')
    phone_number = data.get('phone_number')

    modify_db(
        """
        UPDATE student_profiles
        SET bio = COALESCE(%s, bio),
            academic_year = COALESCE(%s, academic_year),
            semester = COALESCE(%s, semester),
            hostel_or_day_scholar = COALESCE(%s, hostel_or_day_scholar),
            phone_number = COALESCE(%s, phone_number)
        WHERE user_id = %s
        """,
        (bio, academic_year, semester, hostel_or_day_scholar, phone_number, user_id)
    )

    return jsonify({"success": True, "message": "Profile updated successfully."}), 200
