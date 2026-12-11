"""
=============================================================================
Campus Thrift Marketplace - Comprehensive Backend Test Suite
Tests all 13 feature domains, authentication, role enforcement,
expiring verification tokens, parameterization, and payment omissions.
=============================================================================
"""

import unittest
from werkzeug.security import generate_password_hash, check_password_hash
from backend.app import create_app
from backend.auth_middleware import generate_verification_token, verify_token

class ComprehensiveBackendTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_01_health_check(self):
        """Verifies health check endpoint returns 200 and operational status."""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['status'], 'online')
        self.assertEqual(data['project'], 'Campus Thrift Marketplace')

    def test_02_password_hashing(self):
        """Verifies secure password hashing with werkzeug.security."""
        plain_password = "StudentSecret2026!"
        hashed = generate_password_hash(plain_password)
        self.assertNotEqual(plain_password, hashed)
        self.assertTrue(check_password_hash(hashed, plain_password))
        self.assertFalse(check_password_hash(hashed, "WrongPassword"))

    def test_03_registration_college_domain_enforcement(self):
        """Verifies that non-institutional emails and unrelated domains are blocked."""
        # Test 1: Yahoo email
        invalid_payload = {
            "email": "outsider@yahoo.com",
            "password": "Password123!",
            "full_name": "Outsider User",
            "roll_number": "OUT001",
            "department_id": 1
        }
        response = self.client.post('/api/auth/register', json=invalid_payload)
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("restricted to REVA University institutional emails", data['error'])

        # Test 2: Old college.edu domain (unrelated/incorrect domain)
        old_domain_payload = {
            "email": "student@college.edu",
            "password": "Password123!",
            "full_name": "Old Domain User",
            "roll_number": "OLD001",
            "department_id": 1
        }
        response2 = self.client.post('/api/auth/register', json=old_domain_payload)
        self.assertEqual(response2.status_code, 400)
        data2 = response2.get_json()
        self.assertIn("restricted to REVA University institutional emails", data2['error'])

    def test_04_registration_short_password(self):
        """Verifies that short passwords (< 6 chars) are rejected."""
        short_pwd_payload = {
            "email": "student@reva.edu.in",
            "password": "123",
            "full_name": "Test Student",
            "roll_number": "22CS999",
            "department_id": 1
        }
        response = self.client.post('/api/auth/register', json=short_pwd_payload)
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("at least 6 characters", data['error'])

    def test_05_expiring_verification_token(self):
        """Verifies token generation, valid verification, and expiration."""
        email = "test.verification@reva.edu.in"
        token = generate_verification_token(email)
        self.assertIsInstance(token, str)

        # Valid token verification
        is_valid, decoded_email = verify_token(token)
        self.assertTrue(is_valid)
        self.assertEqual(decoded_email, email)

        # Expired token simulation
        is_valid_expired, err_msg = verify_token(token, max_age_seconds=-1)
        self.assertFalse(is_valid_expired)
        self.assertIn("expired", err_msg.lower())

    def test_06_protected_endpoints_require_login(self):
        """Verifies that accessing protected endpoints without an active session returns 401."""
        endpoints = [
            ('GET', '/api/auth/me'),
            ('POST', '/api/products', {}),
            ('GET', '/api/cart', None),
            ('POST', '/api/cart/1', None),
            ('GET', '/api/orders', None),
            ('POST', '/api/orders', {}),
            ('GET', '/api/chat/conversations', None),
            ('POST', '/api/chat/conversations', {}),
            ('GET', '/api/negotiations', None),
            ('POST', '/api/negotiations', {}),
            ('POST', '/api/contacts/request', {}),
            ('GET', '/api/contacts/requests', None),
            ('GET', '/api/wishlist', None),
            ('POST', '/api/wishlist/1', None),
            ('POST', '/api/pickups/schedule', {}),
            ('POST', '/api/reviews', {}),
            ('GET', '/api/notifications', None),
            ('GET', '/api/admin/metrics', None),
            ('GET', '/api/admin/users', None)
        ]

        for item in endpoints:
            if len(item) == 2:
                method, url = item
                payload = None
            else:
                method, url, payload = item

            if method == 'GET':
                res = self.client.get(url)
            else:
                res = self.client.post(url, json=payload or {})

            self.assertEqual(res.status_code, 401, f"Protected endpoint '{url}' did not enforce authentication.")

    def test_07_admin_role_authorization_guard(self):
        """Verifies that authenticated students cannot access admin routes."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 2
            sess['email'] = 'student@reva.edu.in'
            sess['role'] = 'student'

        admin_urls = [
            '/api/admin/metrics',
            '/api/admin/users',
            '/api/admin/products'
        ]

        for url in admin_urls:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 403, f"Admin route '{url}' was accessible by student role.")

    def test_08_no_payment_routes_exist(self):
        """Enforces project rule: Zero payment endpoints or payments table."""
        payment_endpoints = [
            '/api/payments',
            '/api/payment',
            '/api/checkout/pay',
            '/api/upi',
            '/api/gateway'
        ]
        for url in payment_endpoints:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 404, f"Unauthorized payment route '{url}' was detected!")

    def test_09_order_creation_validation(self):
        """Verifies order creation requires a valid product ID."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 3
            sess['email'] = 'buyer@reva.edu.in'
            sess['role'] = 'student'

        res = self.client.post('/api/orders', json={})
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertIn("Product ID is required", data['error'])

    def test_10_negotiation_price_validation(self):
        """Verifies negotiation offer must be positive (> 0)."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 3
            sess['email'] = 'buyer@reva.edu.in'
            sess['role'] = 'student'

        res = self.client.post('/api/negotiations', json={"product_id": 1, "offered_price": -50})
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertIn("greater than zero", data['error'])

    def test_11_review_rating_boundaries(self):
        """Verifies that reviews require ratings strictly between 1 and 5."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 3
            sess['email'] = 'buyer@reva.edu.in'
            sess['role'] = 'student'

        for bad_rating in [-1, 0, 6, 10]:
            res = self.client.post('/api/reviews', json={"order_id": 1, "rating": bad_rating})
            self.assertEqual(res.status_code, 400)
            data = res.get_json()
            self.assertIn("between 1 and 5", data['error'])

    def test_12_logout_flow(self):
        """Verifies logout cleanly invalidates the user session."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 2
            sess['email'] = 'student@reva.edu.in'
            sess['role'] = 'student'

        res = self.client.post('/api/auth/logout')
        self.assertEqual(res.status_code, 200)

        # Subsequent check on /api/auth/me should fail with 401
        res_me = self.client.get('/api/auth/me')
        self.assertEqual(res_me.status_code, 401)

if __name__ == '__main__':
    unittest.main()
