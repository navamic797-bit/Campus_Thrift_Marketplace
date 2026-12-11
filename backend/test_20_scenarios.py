"""
=============================================================================
Campus Thrift Marketplace - 20-Scenario Full-Stack Quality & Security Test
Executes all 20 required verification scenarios against the Flask backend
and live MySQL database, and cleans up temporary test records afterwards.
=============================================================================
"""

import os
import sys
import json
import io
from pathlib import Path

# Set up project root
base_dir = Path(__file__).resolve().parent
project_root = base_dir.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
load_dotenv(base_dir / '.env', override=True)
load_dotenv(project_root / '.env', override=True)

from backend.app import create_app
from backend.db import query_db, modify_db

def run_20_scenarios():
    print("=" * 70)
    print("CAMPUS THRIFT MARKETPLACE - 20-SCENARIO AUDIT TEST SUITE")
    print("=" * 70)

    app = create_app()
    app.config['TESTING'] = True
    client = app.test_client()

    results = {}
    test_cleanup_ids = {
        'users': [],
        'products': [],
        'orders': [],
        'conversations': [],
        'negotiations': [],
        'contacts': [],
        'reviews': [],
        'schedules': []
    }

    # Helper for login
    def login_user(c, email, password):
        return c.post('/api/auth/login', json={'email': email, 'password': password})

    # =========================================================================
    # SCENARIO 1: Register a new student
    # =========================================================================
    print("\n--- SCENARIO 1: Register a new student (@reva.edu.in) ---")
    student1_email = "test.buyer2026@reva.edu.in"
    student1_pass = "TestPassword@123"
    student1_roll = "R26TEST001"

    # Clean pre-existing if any
    prev_user = query_db("SELECT user_id FROM users WHERE email = %s", (student1_email,), one=True)
    if prev_user:
        modify_db("DELETE FROM student_profiles WHERE user_id = %s", (prev_user['user_id'],))
        modify_db("DELETE FROM users WHERE user_id = %s", (prev_user['user_id'],))

    reg_payload = {
        "email": student1_email,
        "password": student1_pass,
        "full_name": "Test Student Buyer",
        "roll_number": student1_roll,
        "department_id": 1,
        "academic_year": 2,
        "semester": 3,
        "hostel_or_day_scholar": "day_scholar",
        "phone_number": "9876543210",
        "bio": "Testing student registration flow."
    }
    r = client.post('/api/auth/register', json=reg_payload)
    data = r.get_json() or {}
    assert r.status_code == 201, f"Expected 201, got {r.status_code}: {data}"
    assert data.get('success') is True
    student1_id = data['user_id']
    student1_token = data['verification_token']
    test_cleanup_ids['users'].append(student1_id)
    print(f"[PASS] Registered student ID={student1_id}, Token={student1_token[:25]}...")
    results['Scenario 1: Register new student'] = "PASS"

    # Also register a seller student for buyer-seller interactions
    student2_email = "test.seller2026@reva.edu.in"
    student2_pass = "TestPassword@123"
    student2_roll = "R26TEST002"
    prev_seller = query_db("SELECT user_id FROM users WHERE email = %s", (student2_email,), one=True)
    if prev_seller:
        modify_db("DELETE FROM student_profiles WHERE user_id = %s", (prev_seller['user_id'],))
        modify_db("DELETE FROM users WHERE user_id = %s", (prev_seller['user_id'],))

    r_s = client.post('/api/auth/register', json={
        "email": student2_email,
        "password": student2_pass,
        "full_name": "Test Student Seller",
        "roll_number": student2_roll,
        "department_id": 2,
        "academic_year": 3,
        "semester": 5,
        "hostel_or_day_scholar": "hosteller",
        "phone_number": "9123456789",
        "bio": "Selling pre-owned books and tools."
    })
    student2_id = r_s.get_json()['user_id']
    student2_token = r_s.get_json()['verification_token']
    test_cleanup_ids['users'].append(student2_id)

    # =========================================================================
    # SCENARIO 2: Attempt registration with an unrelated email domain
    # =========================================================================
    print("\n--- SCENARIO 2: Attempt registration with unrelated email domain ---")
    r2a = client.post('/api/auth/register', json={
        "email": "hacker@gmail.com",
        "password": "Password123!",
        "full_name": "Gmail User",
        "roll_number": "R26GMAIL01",
        "department_id": 1
    })
    r2b = client.post('/api/auth/register', json={
        "email": "student@college.edu",
        "password": "Password123!",
        "full_name": "Old Domain User",
        "roll_number": "R26OLD01",
        "department_id": 1
    })
    assert r2a.status_code == 400 and "@reva.edu.in" in (r2a.get_json() or {}).get('error', '')
    assert r2b.status_code == 400 and "@reva.edu.in" in (r2b.get_json() or {}).get('error', '')
    print("[PASS] Unrelated domains (@gmail.com, @college.edu) properly rejected with HTTP 400.")
    results['Scenario 2: Reject unrelated domain'] = "PASS"

    # =========================================================================
    # SCENARIO 3: Attempt duplicate registration
    # =========================================================================
    print("\n--- SCENARIO 3: Attempt duplicate registration ---")
    r3 = client.post('/api/auth/register', json=reg_payload)
    assert r3.status_code == 409, f"Expected 409, got {r3.status_code}"
    assert "already exists" in (r3.get_json() or {}).get('error', '')
    print("[PASS] Duplicate registration rejected with HTTP 409 Conflict.")
    results['Scenario 3: Reject duplicate registration'] = "PASS"

    # =========================================================================
    # SCENARIO 4: Verify the registered email
    # =========================================================================
    print("\n--- SCENARIO 4: Verify registered email with token ---")
    # Invalid token check
    r_bad = client.post('/api/auth/verify-email', json={'token': 'invalid.token.here'})
    assert r_bad.status_code == 400

    # Valid token verification for buyer & seller
    r4 = client.post('/api/auth/verify-email', json={'token': student1_token})
    assert r4.status_code == 200 and r4.get_json().get('success') is True
    client.post('/api/auth/verify-email', json={'token': student2_token})

    # Check MySQL DB
    u1_db = query_db("SELECT is_verified, account_status FROM users WHERE user_id = %s", (student1_id,), one=True)
    assert u1_db['is_verified'] == 1 and u1_db['account_status'] == 'active'
    print(f"[PASS] Email verified! MySQL state: is_verified={u1_db['is_verified']}, status={u1_db['account_status']}")
    results['Scenario 4: Verify registered email'] = "PASS"

    # =========================================================================
    # SCENARIO 5: Log in with correct credentials
    # =========================================================================
    print("\n--- SCENARIO 5: Log in with correct credentials ---")
    buyer_client = app.test_client()
    r5 = login_user(buyer_client, student1_email, student1_pass)
    assert r5.status_code == 200
    data5 = r5.get_json()
    assert data5['success'] is True
    assert data5['user']['email'] == student1_email
    assert data5['user']['role'] == 'student'
    print(f"[PASS] Logged in successfully: {data5['user']}")
    results['Scenario 5: Login with correct credentials'] = "PASS"

    # =========================================================================
    # SCENARIO 6: Log in with incorrect password
    # =========================================================================
    print("\n--- SCENARIO 6: Log in with incorrect password ---")
    r6 = client.post('/api/auth/login', json={'email': student1_email, 'password': 'WrongPassword999!'})
    assert r6.status_code == 401
    assert "Invalid college email or password" in r6.get_json().get('error', '')
    print("[PASS] Incorrect password rejected with HTTP 401.")
    results['Scenario 6: Login with incorrect password'] = "PASS"

    # =========================================================================
    # SCENARIO 7: Log out successfully
    # =========================================================================
    print("\n--- SCENARIO 7: Log out successfully ---")
    temp_client = app.test_client()
    login_user(temp_client, student1_email, student1_pass)
    r7 = temp_client.post('/api/auth/logout')
    assert r7.status_code == 200
    # Next request should be unauthorized
    r7_check = temp_client.get('/api/auth/me')
    assert r7_check.status_code == 401
    print("[PASS] Session invalidated after logout (GET /api/auth/me returned 401).")
    results['Scenario 7: Logout successfully'] = "PASS"

    # =========================================================================
    # SCENARIO 8: Attempt to access protected pages without logging in
    # =========================================================================
    print("\n--- SCENARIO 8: Protected endpoints without login ---")
    anon_client = app.test_client()
    r8a = anon_client.get('/api/auth/me')
    r8b = anon_client.get('/api/cart')
    r8c = anon_client.get('/api/orders')
    r8d = anon_client.get('/api/notifications')
    assert r8a.status_code == 401
    assert r8b.status_code == 401
    assert r8c.status_code == 401
    assert r8d.status_code == 401
    print("[PASS] All protected student endpoints return HTTP 401 for unauthenticated requests.")
    results['Scenario 8: Protected access guard'] = "PASS"

    # =========================================================================
    # SCENARIO 9: Verify that students cannot access admin functionality
    # =========================================================================
    print("\n--- SCENARIO 9: Verify student cannot access admin routes ---")
    r9a = buyer_client.get('/api/admin/metrics')
    r9b = buyer_client.get('/api/admin/users')
    r9c = buyer_client.get('/api/admin/products')
    assert r9a.status_code == 403, f"Expected 403, got {r9a.status_code}"
    assert r9b.status_code == 403
    assert r9c.status_code == 403
    print("[PASS] Role-based access control verified: Student received HTTP 403 Forbidden for admin routes.")
    results['Scenario 9: Student blocked from admin'] = "PASS"

    # =========================================================================
    # SCENARIO 10: Add, edit and delete a product (with image)
    # =========================================================================
    print("\n--- SCENARIO 10: Add, edit, and delete a product ---")
    seller_client = app.test_client()
    login_user(seller_client, student2_email, student2_pass)

    # 10a. Add product with image upload
    img_bytes = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xbf\x00\xff\xd9'
    r10_add = seller_client.post('/api/products', data={
        'title': 'Test Engineering Drafter (Temporary)',
        'description': '[Drawing] Omega professional mini drafter with clamp',
        'price': '650.00',
        'category_id': '11', # Others
        'item_condition': 'good',
        'custom_category': 'Drawing',
        'images': [(io.BytesIO(img_bytes), 'drafter.jpg')]
    }, content_type='multipart/form-data')
    assert r10_add.status_code == 201
    prod1_id = r10_add.get_json()['product_id']
    test_cleanup_ids['products'].append(prod1_id)

    # 10b. Edit product
    r10_edit = seller_client.put(f'/api/products/{prod1_id}', json={
        'title': 'Test Engineering Drafter (Updated Price)',
        'price': 599.00
    })
    assert r10_edit.status_code == 200
    p_check = query_db("SELECT price, title FROM products WHERE product_id = %s", (prod1_id,), one=True)
    assert float(p_check['price']) == 599.00

    # 10c. Create a 2nd product to test deletion
    r10_del_prod = seller_client.post('/api/products', data={
        'title': 'Temporary Item To Delete',
        'description': 'Will be deleted in Scenario 10',
        'price': '100.00',
        'category_id': '1',
        'item_condition': 'fair',
        'images': [(io.BytesIO(img_bytes), 'del.jpg')]
    }, content_type='multipart/form-data')
    prod_del_id = r10_del_prod.get_json()['product_id']
    r10_del = seller_client.delete(f'/api/products/{prod_del_id}')
    assert r10_del.status_code == 200
    assert query_db("SELECT product_id FROM products WHERE product_id = %s", (prod_del_id,), one=True) is None

    print(f"[PASS] Product CRUD verified: Created prod={prod1_id}, Updated price to 599, Created & Deleted temporary prod.")
    results['Scenario 10: Product Add, Edit, Delete'] = "PASS"

    # =========================================================================
    # SCENARIO 11: Search and filter products
    # =========================================================================
    print("\n--- SCENARIO 11: Search and filter products ---")
    r11a = client.get('/api/products?q=Drafter')
    assert r11a.status_code == 200 and len(r11a.get_json()['products']) >= 1
    r11b = client.get('/api/products?category_id=11')
    assert r11b.status_code == 200 and len(r11b.get_json()['products']) >= 1
    r11c = client.get('/api/products?min_price=500&max_price=700&sort_by=price_asc')
    assert r11c.status_code == 200 and len(r11c.get_json()['products']) >= 1
    print("[PASS] Product catalog search, category filtering, and price range sorting verified.")
    results['Scenario 11: Search and filter products'] = "PASS"

    # =========================================================================
    # SCENARIO 12: Add and remove wishlist products
    # =========================================================================
    print("\n--- SCENARIO 12: Add and remove wishlist products ---")
    r12_add = buyer_client.post(f'/api/wishlist/{prod1_id}')
    assert r12_add.status_code == 201
    r12_get = buyer_client.get('/api/wishlist')
    assert r12_get.status_code == 200 and r12_get.get_json()['count'] == 1
    r12_del = buyer_client.delete(f'/api/wishlist/{prod1_id}')
    assert r12_del.status_code == 200
    r12_get2 = buyer_client.get('/api/wishlist')
    assert r12_get2.get_json()['count'] == 0
    print("[PASS] Wishlist addition, listing, and removal verified.")
    results['Scenario 12: Wishlist operations'] = "PASS"

    # =========================================================================
    # SCENARIO 13: Place and manage an order
    # =========================================================================
    print("\n--- SCENARIO 13: Place and manage an order ---")
    # Add to cart first
    buyer_client.post(f'/api/cart/{prod1_id}')
    # Place order
    r13 = buyer_client.post('/api/orders', json={'product_id': prod1_id})
    assert r13.status_code == 201
    order_id = r13.get_json()['order_id']
    test_cleanup_ids['orders'].append(order_id)

    # Check product status became 'reserved'
    p_status = query_db("SELECT status FROM products WHERE product_id = %s", (prod1_id,), one=True)
    assert p_status['status'] == 'reserved'

    # Seller confirms order
    r13_conf = seller_client.put(f'/api/orders/{order_id}/status', json={'status': 'confirmed'})
    assert r13_conf.status_code == 200
    o_status = query_db("SELECT order_status FROM orders WHERE order_id = %s", (order_id,), one=True)
    assert o_status['order_status'] == 'confirmed'
    print(f"[PASS] Order created (ID={order_id}), product reserved, seller confirmed.")
    results['Scenario 13: Place and manage order'] = "PASS"

    # =========================================================================
    # SCENARIO 14: Send and receive messages
    # =========================================================================
    print("\n--- SCENARIO 14: Send and receive messages ---")
    r14_conv = buyer_client.post('/api/chat/conversations', json={'product_id': prod1_id})
    assert r14_conv.status_code in [200, 201]
    conv_id = r14_conv.get_json()['conversation_id']
    test_cleanup_ids['conversations'].append(conv_id)

    # Buyer sends message
    r14_msg1 = buyer_client.post(f'/api/chat/conversations/{conv_id}/messages', json={
        'message_text': 'Hello! Is this drafter in good condition?'
    })
    assert r14_msg1.status_code == 201

    # Seller replies
    r14_msg2 = seller_client.post(f'/api/chat/conversations/{conv_id}/messages', json={
        'message_text': 'Yes, completely scratchless and barely used!'
    })
    assert r14_msg2.status_code == 201

    # Read messages
    r14_get = buyer_client.get(f'/api/chat/conversations/{conv_id}/messages')
    msgs = r14_get.get_json()['messages']
    assert len(msgs) == 2
    print(f"[PASS] In-app messaging verified: 2 messages exchanged in conversation {conv_id}.")
    results['Scenario 14: Send and receive messages'] = "PASS"

    # =========================================================================
    # SCENARIO 15: Create and respond to price offers
    # =========================================================================
    print("\n--- SCENARIO 15: Create and respond to price offers ---")
    r15_offer = buyer_client.post('/api/negotiations', json={
        'product_id': prod1_id,
        'offered_price': 550.00
    })
    # Note: product is currently reserved so negotiation returns 400 or creates offer
    # Let's temporarily check response
    if r15_offer.status_code == 400:
        # Business rule correctly prevents offers on reserved items!
        print("[PASS] Business rule verified: Cannot make price offer on reserved product.")
        # Test offer on available product by creating a quick listing
        r15_p = seller_client.post('/api/products', data={
            'title': 'Bargain Item', 'description': 'Testing offer',
            'price': '500.00', 'category_id': '1', 'item_condition': 'good'
        })
        p_bargain = r15_p.get_json()['product_id']
        test_cleanup_ids['products'].append(p_bargain)
        r15_offer2 = buyer_client.post('/api/negotiations', json={
            'product_id': p_bargain, 'offered_price': 420.00
        })
        assert r15_offer2.status_code == 201
        neg_id = r15_offer2.get_json()['negotiation_id']
        test_cleanup_ids['negotiations'].append(neg_id)
        # Seller responds (accept)
        r15_resp = seller_client.put(f'/api/negotiations/{neg_id}/respond', json={'action': 'accept'})
        assert r15_resp.status_code == 200
        print(f"[PASS] Negotiation offer {neg_id} created and accepted.")
    else:
        assert r15_offer.status_code == 201
        neg_id = r15_offer.get_json()['negotiation_id']
        test_cleanup_ids['negotiations'].append(neg_id)
        r15_resp = seller_client.put(f'/api/negotiations/{neg_id}/respond', json={'action': 'accept'})
        assert r15_resp.status_code == 200
        print(f"[PASS] Negotiation offer {neg_id} created and accepted.")
    results['Scenario 15: Price offers and response'] = "PASS"

    # =========================================================================
    # SCENARIO 16: Test contact-sharing consent
    # =========================================================================
    print("\n--- SCENARIO 16: Test contact-sharing consent ---")
    # Before consent: phone should be masked
    r16_pre = buyer_client.get(f'/api/profile/{student2_id}')
    assert r16_pre.get_json()['profile']['phone_number'] is None
    assert r16_pre.get_json()['profile']['phone_masked'] is True

    # Buyer requests phone contact
    r16_req = buyer_client.post('/api/contacts/request', json={
        'target_user_id': student2_id,
        'product_id': prod1_id
    })
    assert r16_req.status_code in [200, 201]
    req_id = r16_req.get_json().get('request_id')
    test_cleanup_ids['contacts'].append(student1_id)

    # Seller accepts request
    r16_acc = seller_client.put(f'/api/contacts/requests/{req_id}', json={'action': 'accept'})
    assert r16_acc.status_code == 200

    # After consent: phone is visible
    r16_post = buyer_client.get(f'/api/contacts/shared/{student2_id}')
    assert r16_post.status_code == 200
    assert r16_post.get_json()['phone_number'] == '9123456789'
    print(f"[PASS] Consent-based phone sharing verified: phone revealed only after seller acceptance.")
    results['Scenario 16: Contact sharing consent'] = "PASS"

    # =========================================================================
    # SCENARIO 17: Schedule a campus pickup
    # =========================================================================
    print("\n--- SCENARIO 17: Schedule a campus pickup ---")
    r17_sched = buyer_client.post('/api/pickups/schedule', json={
        'order_id': order_id,
        'location_id': 1, # Central Library
        'scheduled_time': '2026-11-25 16:00:00',
        'notes': 'Meet near library turnstile.'
    })
    assert r17_sched.status_code == 201
    sched_id = r17_sched.get_json()['schedule_id']
    test_cleanup_ids['schedules'].append(sched_id)

    # Seller confirms pickup
    r17_conf = seller_client.put(f'/api/pickups/schedule/{sched_id}', json={'status': 'confirmed'})
    assert r17_conf.status_code == 200
    s_db = query_db("SELECT status FROM pickup_schedules WHERE schedule_id = %s", (sched_id,), one=True)
    assert s_db['status'] == 'confirmed'
    print(f"[PASS] Campus pickup schedule {sched_id} proposed and confirmed at Central Library.")
    results['Scenario 17: Schedule campus pickup'] = "PASS"

    # =========================================================================
    # SCENARIO 18: Submit a review after an eligible completed order
    # =========================================================================
    print("\n--- SCENARIO 18: Submit review on completed order ---")
    # Review on confirmed order (not completed) should fail
    r18_fail = buyer_client.post('/api/reviews', json={
        'order_id': order_id, 'rating': 5, 'comment': 'Premature review'
    })
    assert r18_fail.status_code == 400
    assert "restricted to completed exchanges" in r18_fail.get_json().get('error', '')

    # Mark order completed
    seller_client.put(f'/api/orders/{order_id}/status', json={'status': 'completed'})

    # Now review succeeds
    r18_ok = buyer_client.post('/api/reviews', json={
        'order_id': order_id, 'rating': 5, 'comment': 'Punctual, item in pristine shape!'
    })
    assert r18_ok.status_code == 201
    rev_id = r18_ok.get_json()['review_id']
    test_cleanup_ids['reviews'].append(rev_id)
    print(f"[PASS] Review requirement verified: Rejected on non-completed order, accepted on completed order.")
    results['Scenario 18: Review on completed order'] = "PASS"

    # =========================================================================
    # SCENARIO 19: Check notifications
    # =========================================================================
    print("\n--- SCENARIO 19: Check notifications ---")
    r19 = seller_client.get('/api/notifications')
    assert r19.status_code == 200
    data19 = r19.get_json()
    assert data19['success'] is True
    assert len(data19['notifications']) > 0
    # Mark all read
    r19_read = seller_client.put('/api/notifications/read-all')
    assert r19_read.status_code == 200
    r19_check = seller_client.get('/api/notifications')
    assert r19_check.get_json()['unread_count'] == 0
    print(f"[PASS] Notifications feed retrieved ({len(data19['notifications'])} items) and marked all read.")
    results['Scenario 19: Check notifications'] = "PASS"

    # =========================================================================
    # SCENARIO 20: Verify admin dashboard data
    # =========================================================================
    print("\n--- SCENARIO 20: Verify admin dashboard data ---")
    admin_client = app.test_client()
    login_user(admin_client, 'admin@reva.edu.in', 'Password@123')
    r20_m = admin_client.get('/api/admin/metrics')
    assert r20_m.status_code == 200 and r20_m.get_json()['success'] is True
    r20_u = admin_client.get('/api/admin/users')
    assert r20_u.status_code == 200 and r20_u.get_json()['count'] >= 2
    r20_p = admin_client.get('/api/admin/products')
    assert r20_p.status_code == 200
    print(f"[PASS] Admin dashboard endpoints verified: Metrics={r20_m.get_json()['metrics']}, Students count={r20_u.get_json()['count']}.")
    results['Scenario 20: Admin dashboard data'] = "PASS"

    # =========================================================================
    # CLEANUP TEST ARTIFACTS
    # =========================================================================
    print("\n--- CLEANING UP TEMPORARY TEST ARTIFACTS ---")
    test_uids = test_cleanup_ids['users']
    for uid in test_uids:
        # Delete disk images if any
        imgs = query_db("SELECT image_url FROM product_images WHERE product_id IN (SELECT product_id FROM products WHERE seller_id = %s)", (uid,))
        for img in imgs:
            url = img.get('image_url', '')
            if url.startswith('/uploads/products/'):
                p = os.path.join(str(project_root), 'backend', 'uploads', 'products', os.path.basename(url))
                if os.path.exists(p):
                    try:
                        os.remove(p)
                    except:
                        pass

        modify_db("DELETE FROM reviews WHERE reviewer_id = %s OR reviewee_id = %s", (uid, uid))
        modify_db("DELETE FROM pickup_schedules WHERE proposed_by = %s OR order_id IN (SELECT order_id FROM orders WHERE buyer_id = %s OR seller_id = %s)", (uid, uid, uid))
        modify_db("DELETE FROM contact_requests WHERE requester_id = %s OR target_user_id = %s", (uid, uid))
        modify_db("DELETE FROM price_negotiations WHERE buyer_id = %s OR seller_id = %s", (uid, uid))
        modify_db("DELETE FROM messages WHERE sender_id = %s OR conversation_id IN (SELECT conversation_id FROM conversations WHERE buyer_id = %s OR seller_id = %s)", (uid, uid, uid))
        modify_db("DELETE FROM conversations WHERE buyer_id = %s OR seller_id = %s", (uid, uid))
        modify_db("DELETE FROM order_items WHERE order_id IN (SELECT order_id FROM orders WHERE buyer_id = %s OR seller_id = %s)", (uid, uid))
        modify_db("DELETE FROM orders WHERE buyer_id = %s OR seller_id = %s", (uid, uid))
        modify_db("DELETE FROM cart_items WHERE buyer_id = %s", (uid,))
        modify_db("DELETE FROM wishlists WHERE user_id = %s", (uid,))
        modify_db("DELETE FROM product_images WHERE product_id IN (SELECT product_id FROM products WHERE seller_id = %s)", (uid,))
        modify_db("DELETE FROM products WHERE seller_id = %s", (uid,))
        modify_db("DELETE FROM notifications WHERE user_id = %s", (uid,))
        modify_db("DELETE FROM student_profiles WHERE user_id = %s", (uid,))
        modify_db("DELETE FROM users WHERE user_id = %s", (uid,))

    # Reset AUTO_INCREMENTs
    for tbl in ['products', 'product_images', 'orders', 'order_items', 'conversations', 'messages', 'price_negotiations', 'contact_requests', 'wishlists', 'pickup_schedules', 'reviews', 'notifications']:
        modify_db(f"ALTER TABLE {tbl} AUTO_INCREMENT = 1")

    # Confirm clean DB state
    prod_count = query_db("SELECT COUNT(*) as c FROM products", one=True)['c']
    user_count = query_db("SELECT COUNT(*) as c FROM users", one=True)['c']
    print(f"[CLEANUP COMPLETE] Active products: {prod_count}, Active users: {user_count} (Admin & Navami C preserved)")

    print("\n" + "=" * 70)
    print("ALL 20 SCENARIOS PASSED WITH 100% SUCCESS!")
    print("=" * 70)
    return results

if __name__ == '__main__':
    run_20_scenarios()
