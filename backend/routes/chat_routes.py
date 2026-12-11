"""
=============================================================================
Campus Thrift Marketplace - In-App Chat Routes
Facilitates buyer-seller discussions linked strictly to a product.
=============================================================================
"""

from flask import Blueprint, request, jsonify, session
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

chat_bp = Blueprint('chat_bp', __name__, url_prefix='/api/chat')

@chat_bp.route('/conversations', methods=['GET'])
@login_required
def get_conversations():
    """
    Lists all chat conversations where the student is either the buyer or seller.
    """
    user_id = session['user_id']
    conversations = query_db(
        """
        SELECT c.conversation_id, c.product_id, c.buyer_id, c.seller_id, c.created_at,
               p.title AS product_title, p.price AS product_price, p.status AS product_status,
               bp.full_name AS buyer_name, sp.full_name AS seller_name,
               (SELECT message_text FROM messages WHERE conversation_id = c.conversation_id ORDER BY sent_at DESC LIMIT 1) AS last_message,
               (SELECT sent_at FROM messages WHERE conversation_id = c.conversation_id ORDER BY sent_at DESC LIMIT 1) AS last_message_time,
               (SELECT COUNT(*) FROM messages WHERE conversation_id = c.conversation_id AND sender_id <> %s AND is_read = FALSE) AS unread_count
        FROM conversations c
        JOIN products p ON c.product_id = p.product_id
        JOIN student_profiles bp ON c.buyer_id = bp.user_id
        JOIN student_profiles sp ON c.seller_id = sp.user_id
        WHERE c.buyer_id = %s OR c.seller_id = %s
        ORDER BY last_message_time DESC, c.created_at DESC
        """,
        (user_id, user_id, user_id)
    )

    return jsonify({"success": True, "conversations": conversations}), 200

@chat_bp.route('/conversations', methods=['POST'])
@login_required
def start_or_get_conversation():
    """
    Initiates a new conversation thread or returns an existing one.
    Enforces: buyer cannot message themselves.
    """
    buyer_id = session['user_id']
    data = request.get_json() or {}
    product_id = data.get('product_id')

    if not product_id:
        return jsonify({"success": False, "error": "Product ID is required."}), 400

    product = query_db("SELECT seller_id FROM products WHERE product_id = %s", (product_id,), one=True)
    if not product:
        return jsonify({"success": False, "error": "Product not found."}), 404

    seller_id = product['seller_id']
    if buyer_id == seller_id:
        return jsonify({"success": False, "error": "You cannot start a conversation with yourself."}), 400

    # Check if conversation already exists
    existing = query_db(
        "SELECT conversation_id FROM conversations WHERE product_id = %s AND buyer_id = %s",
        (product_id, buyer_id),
        one=True
    )

    if existing:
        return jsonify({
            "success": True, 
            "conversation_id": existing['conversation_id'],
            "is_new": False
        }), 200

    # Create new conversation
    conv_id = modify_db(
        "INSERT INTO conversations (product_id, buyer_id, seller_id) VALUES (%s, %s, %s)",
        (product_id, buyer_id, seller_id),
        return_id=True
    )

    return jsonify({
        "success": True, 
        "conversation_id": conv_id,
        "is_new": True
    }), 201

@chat_bp.route('/conversations/<int:conv_id>/messages', methods=['GET'])
@login_required
def get_messages(conv_id):
    """
    Retrieves chronological messages for a conversation and marks unread messages as read.
    """
    user_id = session['user_id']

    # Validate participation
    conv = query_db(
        "SELECT buyer_id, seller_id FROM conversations WHERE conversation_id = %s",
        (conv_id,),
        one=True
    )
    if not conv or (user_id != conv['buyer_id'] and user_id != conv['seller_id'] and session.get('role') != 'admin'):
        return jsonify({"success": False, "error": "Conversation not found or unauthorized."}), 403

    # Mark incoming unread messages as read
    modify_db(
        "UPDATE messages SET is_read = TRUE WHERE conversation_id = %s AND sender_id <> %s AND is_read = FALSE",
        (conv_id, user_id)
    )

    messages = query_db(
        """
        SELECT m.message_id, m.sender_id, m.message_text, m.is_read, m.sent_at,
               sp.full_name AS sender_name
        FROM messages m
        JOIN student_profiles sp ON m.sender_id = sp.user_id
        WHERE m.conversation_id = %s
        ORDER BY m.sent_at ASC
        """,
        (conv_id,)
    )

    return jsonify({"success": True, "messages": messages}), 200

@chat_bp.route('/conversations/<int:conv_id>/messages', methods=['POST'])
@login_required
def send_message(conv_id):
    """
    Sends a new message in the conversation and notifies the recipient.
    """
    user_id = session['user_id']
    data = request.get_json() or {}
    message_text = data.get('message_text', '').strip()

    if not message_text:
        return jsonify({"success": False, "error": "Message content cannot be empty."}), 400

    conv = query_db(
        "SELECT buyer_id, seller_id, product_id FROM conversations WHERE conversation_id = %s",
        (conv_id,),
        one=True
    )
    if not conv or (user_id != conv['buyer_id'] and user_id != conv['seller_id']):
        return jsonify({"success": False, "error": "Unauthorized to send messages in this conversation."}), 403

    recipient_id = conv['seller_id'] if user_id == conv['buyer_id'] else conv['buyer_id']

    # Insert message
    msg_id = modify_db(
        "INSERT INTO messages (conversation_id, sender_id, message_text, is_read) VALUES (%s, %s, %s, FALSE)",
        (conv_id, user_id, message_text),
        return_id=True
    )

    # Trigger notification
    modify_db(
        """
        INSERT INTO notifications (user_id, title, message, notification_type, reference_id)
        VALUES (%s, 'New Message', %s, 'message', %s)
        """,
        (recipient_id, f"You have a new message: '{message_text[:40]}...'", conv_id)
    )

    return jsonify({"success": True, "message_id": msg_id, "message": "Message sent."}), 201
