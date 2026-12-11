"""
Comprehensive Test Suite for Campus Thrift Marketplace Improvements
Validates:
1. Database cleanup (0 sample records, preserved Navami C & Admin)
2. Registration with @reva.edu.in + email token verification
3. Product creation with 'Others' category
4. Custom category description when 'Others' is selected
5. Uploading one image via multipart/form-data
6. Uploading multiple images (3 images)
7. Drag-and-drop / multipart image upload flow
8. Image validation (formats, 5MB limit, max 5 images)
9. MySQL image storage (relative paths only, no binary in DB)
10. Web display of uploaded images via Flask /uploads/products/<file>
11. Product updating
12. Product deletion and associated image cleanup from disk
"""

import os
import sys
import io
import json
import urllib.request
import urllib.error
from http.cookiejar import CookieJar

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.db import query_db, modify_db

BASE_URL = "http://127.0.0.1:5000"

def create_dummy_image(color="red", format="JPEG"):
    """Generates a small valid image in memory without external imaging libraries."""
    # Minimal 1x1 valid PNG
    if format.upper() == "PNG":
        return b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    # Minimal 1x1 valid JPEG
    return b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xbf\x00\xff\xd9'

class TestSession:
    def __init__(self):
        self.cookie_jar = CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookie_jar))

    def get(self, path):
        url = f"{BASE_URL}{path}"
        req = urllib.request.Request(url)
        try:
            resp = self.opener.open(req)
            data = resp.read()
            try:
                return resp.status, json.loads(data.decode('utf-8')), resp.headers
            except:
                return resp.status, data, resp.headers
        except urllib.error.HTTPError as e:
            data = e.read()
            try:
                return e.code, json.loads(data.decode('utf-8')), e.headers
            except:
                return e.code, data, e.headers

    def post_json(self, path, payload):
        url = f"{BASE_URL}{path}"
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
        try:
            resp = self.opener.open(req)
            return resp.status, json.loads(resp.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode('utf-8'))

    def put_json(self, path, payload):
        url = f"{BASE_URL}{path}"
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'}, method='PUT')
        try:
            resp = self.opener.open(req)
            return resp.status, json.loads(resp.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode('utf-8'))

    def delete(self, path):
        url = f"{BASE_URL}{path}"
        req = urllib.request.Request(url, method='DELETE')
        try:
            resp = self.opener.open(req)
            return resp.status, json.loads(resp.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode('utf-8'))

    def post_multipart(self, path, fields, files):
        """Constructs and sends a multipart/form-data request."""
        boundary = '----WebKitFormBoundary' + os.urandom(16).hex()
        body = io.BytesIO()

        # Add textual form fields
        for name, value in fields.items():
            body.write(f'--{boundary}\r\n'.encode('utf-8'))
            body.write(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode('utf-8'))
            body.write(f'{value}\r\n'.encode('utf-8'))

        # Add binary files
        for field_name, filename, file_bytes, mime_type in files:
            body.write(f'--{boundary}\r\n'.encode('utf-8'))
            body.write(f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'.encode('utf-8'))
            body.write(f'Content-Type: {mime_type}\r\n\r\n'.encode('utf-8'))
            body.write(file_bytes)
            body.write(b'\r\n')

        body.write(f'--{boundary}--\r\n'.encode('utf-8'))
        content = body.getvalue()

        url = f"{BASE_URL}{path}"
        req = urllib.request.Request(url, data=content, headers={
            'Content-Type': f'multipart/form-data; boundary={boundary}',
            'Content-Length': str(len(content))
        })
        try:
            resp = self.opener.open(req)
            return resp.status, json.loads(resp.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode('utf-8'))


def run_all_tests():
    print("=" * 70)
    print("CAMPUS THRIFT MARKETPLACE - 12-POINT VERIFICATION TEST SUITE")
    print("=" * 70)

    session = TestSession()

    # -------------------------------------------------------------------------
    # TEST 1: Database Cleanup Verification
    # -------------------------------------------------------------------------
    print("\n--- TEST 1: Verify Database Cleanup ---")
    tables_to_check_empty = [
        'products', 'product_images', 'cart_items', 'orders',
        'order_items', 'conversations', 'messages', 'price_negotiations',
        'contact_requests', 'wishlists', 'pickup_schedules', 'reviews',
        'notifications'
    ]
    for table in tables_to_check_empty:
        cnt = query_db(f"SELECT COUNT(*) as c FROM {table}", one=True)['c']
        assert cnt == 0, f"Table {table} still has {cnt} rows!"
    
    # Check preserved users
    users = query_db("SELECT user_id, email FROM users ORDER BY user_id")
    print(f"Active users in MySQL: {users}")
    assert len(users) == 2, f"Expected exactly 2 preserved users, found {len(users)}"
    emails = [u['email'] for u in users]
    assert 'admin@reva.edu.in' in emails, "Admin account missing!"
    assert 'ugcet2502055@reva.edu.in' in emails, "Navami C account missing!"
    print("[PASS] Database cleanup verified: 0 sample records, genuine users preserved.")

    # -------------------------------------------------------------------------
    # TEST 2: Registration with Genuine College Email & Token Verification
    # -------------------------------------------------------------------------
    print("\n--- TEST 2: Register New Student (@reva.edu.in) & Verify Email ---")
    new_student_email = "prajwal.gowda@reva.edu.in"
    new_student_roll = "23CS888"
    
    # Pre-cleanup if exists
    prior = query_db("SELECT user_id FROM users WHERE email = %s", (new_student_email,), one=True)
    if prior:
        modify_db("DELETE FROM student_profiles WHERE user_id = %s", (prior['user_id'],))
        modify_db("DELETE FROM users WHERE user_id = %s", (prior['user_id'],))

    reg_payload = {
        "email": new_student_email,
        "password": "Password@123",
        "full_name": "Prajwal Gowda",
        "roll_number": new_student_roll,
        "department_id": 1,
        "academic_year": 2,
        "semester": 4,
        "hostel_or_day_scholar": "day_scholar",
        "phone_number": "9844011223"
    }
    st, reg_res = session.post_json("/api/auth/register", reg_payload)
    assert st == 201, f"Registration failed with status {st}: {reg_res}"
    user_id = reg_res['user_id']
    token = reg_res['verification_token']
    print(f"Registered user_id={user_id}, token={token[:30]}...")

    # Verify email
    v_st, v_res = session.post_json("/api/auth/verify-email", {"token": token})
    assert v_st == 200, f"Email verification failed: {v_res}"
    print(f"Verification response: {v_res.get('message')}")

    # Log in as newly registered student
    l_st, l_res = session.post_json("/api/auth/login", {"email": new_student_email, "password": "Password@123"})
    assert l_st == 200, f"Login failed: {l_res}"
    print(f"[PASS] Student registered, verified, and logged in successfully: {l_res.get('user')}")

    # -------------------------------------------------------------------------
    # TEST 3 & 4: Product Creation with "Others" Category & Custom Description
    # -------------------------------------------------------------------------
    print("\n--- TEST 3 & 4: Product Creation with 'Others' Category & Custom Description ---")
    cats = query_db("SELECT category_id, category_name FROM categories WHERE LOWER(category_name) = 'others'", one=True)
    assert cats is not None, "Others category missing from database!"
    others_cat_id = cats['category_id']
    print(f"Found 'Others' category with ID={others_cat_id}")

    custom_type = "Musical Instruments"
    fields = {
        "title": "Yamaha F280 Acoustic Guitar",
        "price": "4500",
        "category_id": str(others_cat_id),
        "item_condition": "like_new",
        "description": "Natural finish acoustic guitar, pristine tone. Comes with padded gig bag, strap, and 3 plectrums.",
        "custom_category": custom_type
    }
    # Upload with 1 primary photo
    test_jpeg = create_dummy_image(format="JPEG")
    files = [
        ("images", "guitar_front.jpg", test_jpeg, "image/jpeg")
    ]
    st, p_res = session.post_multipart("/api/products", fields, files)
    assert st == 201, f"Product creation failed with status {st}: {p_res}"
    guitar_prod_id = p_res['product_id']
    print(f"Created product ID={guitar_prod_id}")

    # Verify in DB and via API
    det_st, det_res, _ = session.get(f"/api/products/{guitar_prod_id}")
    assert det_st == 200
    prod = det_res['product']
    assert prod['category_name'] == 'Others'
    assert prod.get('custom_category') == custom_type
    assert custom_type in prod['description']
    print(f"Product category verified: {prod['category_name']} • Custom Type: {prod.get('custom_category')}")
    print("[PASS] Others category and custom item type correctly processed and stored.")

    # -------------------------------------------------------------------------
    # TEST 5: Uploading Single Image via File Picker Flow
    # -------------------------------------------------------------------------
    print("\n--- TEST 5: Upload Single Image File ---")
    # Verify product_images record
    img_records = query_db("SELECT * FROM product_images WHERE product_id = %s", (guitar_prod_id,))
    assert len(img_records) == 1, f"Expected 1 image, found {len(img_records)}"
    first_img = img_records[0]
    assert first_img['is_primary'] == 1, "First image must be primary!"
    assert first_img['image_url'].startswith('/uploads/products/'), f"Invalid path: {first_img['image_url']}"
    print(f"Single image stored in DB: {first_img['image_url']} (Primary={first_img['is_primary']})")
    print("[PASS] Single image upload and storage verified.")

    # -------------------------------------------------------------------------
    # TEST 6 & 7: Uploading Multiple Images & Drag-and-Drop Flow
    # -------------------------------------------------------------------------
    print("\n--- TEST 6 & 7: Upload Multiple Images (3 Photos) via Drag & Drop / Multi-select ---")
    multi_fields = {
        "title": "Casio FX-991CW Advanced Scientific Calculator",
        "price": "950",
        "category_id": "2",
        "item_condition": "brand_new",
        "description": "Latest ClassWiz edition with natural textbook display and high-res four-gradation screen."
    }
    img_jpeg = create_dummy_image(format="JPEG")
    img_png = create_dummy_image(format="PNG")
    img_webp = create_dummy_image(format="PNG") # Using png binary under webp name

    multi_files = [
        ("images", "calc_front.jpg", img_jpeg, "image/jpeg"),
        ("images", "calc_back.png", img_png, "image/png"),
        ("images", "calc_box.webp", img_webp, "image/webp")
    ]
    st, multi_res = session.post_multipart("/api/products", multi_fields, multi_files)
    assert st == 201, f"Multiple image product creation failed: {multi_res}"
    calc_prod_id = multi_res['product_id']
    assert multi_res.get('images_count') == 3, f"Expected 3 images, got {multi_res.get('images_count')}"

    # Verify images in DB
    calc_images = query_db("SELECT * FROM product_images WHERE product_id = %s ORDER BY is_primary DESC, image_id ASC", (calc_prod_id,))
    assert len(calc_images) == 3, f"Expected 3 images, found {len(calc_images)}"
    assert calc_images[0]['is_primary'] == 1, "Image 0 must be primary"
    assert calc_images[1]['is_primary'] == 0, "Image 1 must not be primary"
    assert calc_images[2]['is_primary'] == 0, "Image 2 must not be primary"
    print(f"Product {calc_prod_id} has {len(calc_images)} images correctly linked in MySQL.")
    print("[PASS] Multiple images upload (3 photos) and primary assignment verified.")

    # -------------------------------------------------------------------------
    # TEST 8: Validation (Formats, 5MB limit, Max 5 Images)
    # -------------------------------------------------------------------------
    print("\n--- TEST 8: Image Upload Validation Rules ---")
    # Subtest 8a: Unsupported file format (.exe / .pdf)
    bad_file = [("images", "document.pdf", b'%PDF-1.4 dummy', "application/pdf")]
    st, bad_res = session.post_multipart("/api/products", {"title": "Test", "price": "100", "category_id": "1", "item_condition": "good", "description": "test"}, bad_file)
    assert st == 400, f"Expected 400 for PDF, got {st}"
    assert "Unsupported format" in bad_res.get('error', '')
    print("Subtest 8a: Unsupported format correctly rejected.")

    # Subtest 8b: Oversized file (> 5 MB)
    large_bytes = b'0' * (5 * 1024 * 1024 + 1024)  # 5 MB + 1 KB
    large_file = [("images", "oversized.jpg", large_bytes, "image/jpeg")]
    st, large_res = session.post_multipart("/api/products", {"title": "Test", "price": "100", "category_id": "1", "item_condition": "good", "description": "test"}, large_file)
    assert st == 400, f"Expected 400 for >5MB, got {st}"
    assert "exceeds maximum allowed size" in large_res.get('error', '')
    print("Subtest 8b: File exceeding 5 MB correctly rejected.")

    # Subtest 8c: Maximum 5 images limit
    six_files = [
        ("images", f"photo_{i}.jpg", create_dummy_image(format="JPEG"), "image/jpeg") for i in range(6)
    ]
    st, six_res = session.post_multipart("/api/products", {"title": "Test", "price": "100", "category_id": "1", "item_condition": "good", "description": "test"}, six_files)
    assert st == 400, f"Expected 400 for 6 images, got {st}"
    assert "Maximum 5 images allowed" in six_res.get('error', '')
    print("Subtest 8c: More than 5 images strictly blocked.")
    print("[PASS] Image validation (format, size, count) 100% verified.")

    # -------------------------------------------------------------------------
    # TEST 9: Image Storage and Relative Image Paths in MySQL
    # -------------------------------------------------------------------------
    print("\n--- TEST 9: Verify Image Storage on Disk and Relative Paths in MySQL ---")
    for img in calc_images:
        url = img['image_url']
        # Must be relative path
        assert url.startswith('/uploads/products/'), f"Must be relative path, got: {url}"
        assert 'C:' not in url and 'Users' not in url, f"Absolute local file path leaked in DB: {url}"
        
        # Verify physical file on disk
        fname = os.path.basename(url)
        disk_path = os.path.join(os.path.dirname(__file__), '..', 'backend', 'uploads', 'products', fname)
        assert os.path.isfile(disk_path), f"File missing on disk: {disk_path}"
        assert os.path.getsize(disk_path) > 0, f"File on disk is empty: {disk_path}"
    print(f"Verified physical disk presence for all {len(calc_images)} image files in backend/uploads/products/")
    print("[PASS] Relative image paths and physical file storage verified.")

    # -------------------------------------------------------------------------
    # TEST 10: Web Display of Uploaded Images via Flask Server
    # -------------------------------------------------------------------------
    print("\n--- TEST 10: Display Uploaded Images via HTTP Server ---")
    first_url = calc_images[0]['image_url']
    img_st, img_bytes, headers = session.get(first_url)
    assert img_st == 200, f"Failed to serve uploaded image at {first_url}, status: {img_st}"
    assert len(img_bytes) > 0, "Empty image bytes received"
    print(f"Successfully requested {first_url} via HTTP: {len(img_bytes)} bytes received.")

    # Verify presence in catalog feed
    cat_st, cat_res, _ = session.get("/api/products")
    assert cat_st == 200
    listed_products = cat_res['products']
    assert len(listed_products) >= 2
    found_calc = next((p for p in listed_products if p['product_id'] == calc_prod_id), None)
    assert found_calc is not None
    assert found_calc['primary_image_url'] == first_url
    print(f"Catalog feed returns correct primary_image_url: {found_calc['primary_image_url']}")
    print("[PASS] Uploaded images accessible via HTTP and displayed in marketplace catalog.")

    # -------------------------------------------------------------------------
    # TEST 11: Product Editing
    # -------------------------------------------------------------------------
    print("\n--- TEST 11: Edit Product and Details ---")
    edit_payload = {
        "title": "Yamaha F280 Acoustic Guitar (Price Reduced)",
        "price": "4200",
        "description": "[Musical Instruments] Price dropped! Immaculate condition, urgent hostel move-out sale."
    }
    ed_st, ed_res = session.put_json(f"/api/products/{guitar_prod_id}", edit_payload)
    assert ed_st == 200, f"Edit failed: {ed_res}"

    # Verify update in DB
    updated = query_db("SELECT title, price, description FROM products WHERE product_id = %s", (guitar_prod_id,), one=True)
    assert updated['title'] == "Yamaha F280 Acoustic Guitar (Price Reduced)"
    assert float(updated['price']) == 4200.0
    print(f"Product updated in MySQL: Title='{updated['title']}', Price=₹{updated['price']}")
    print("[PASS] Product editing verified.")

    # -------------------------------------------------------------------------
    # TEST 12: Product Deletion and Image Cleanup from Disk
    # -------------------------------------------------------------------------
    print("\n--- TEST 12: Delete Product and Verify Disk Image Cleanup ---")
    # Identify files on disk before deletion
    files_to_check = []
    for img in calc_images:
        fname = os.path.basename(img['image_url'])
        fpath = os.path.join(os.path.dirname(__file__), '..', 'backend', 'uploads', 'products', fname)
        files_to_check.append(fpath)
        assert os.path.exists(fpath), f"Pre-condition failed: {fpath} does not exist"

    # Delete product
    del_st, del_res = session.delete(f"/api/products/{calc_prod_id}")
    assert del_st == 200, f"Delete failed: {del_res}"
    print(f"Delete response: {del_res}")

    # Verify removed from database
    prod_check = query_db("SELECT product_id FROM products WHERE product_id = %s", (calc_prod_id,), one=True)
    assert prod_check is None, "Product record still exists in MySQL!"

    imgs_check = query_db("SELECT image_id FROM product_images WHERE product_id = %s", (calc_prod_id,))
    assert len(imgs_check) == 0, "Image records still exist in MySQL!"

    # Verify files removed from disk
    for fpath in files_to_check:
        assert not os.path.exists(fpath), f"File {fpath} was NOT deleted from disk!"
    print(f"Verified all {len(files_to_check)} image files were unlinked from disk.")
    print("[PASS] Product deletion and associated image cleanup verified.")

    print("\n" + "=" * 70)
    print("ALL 12 VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == '__main__':
    run_all_tests()
