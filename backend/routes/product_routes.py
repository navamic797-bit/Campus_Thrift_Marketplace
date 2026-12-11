"""
=============================================================================
Campus Thrift Marketplace - Product & Catalog Routes
Implements Product CRUD, Search, Category Filters, Price Sorting,
"Others" Custom Category support, and Direct Multi-Image Uploads.
=============================================================================
"""

import os
import uuid
import time
from flask import Blueprint, request, jsonify, session, current_app
from werkzeug.utils import secure_filename
from backend.db import query_db, modify_db
from backend.auth_middleware import login_required

product_bp = Blueprint('product_bp', __name__, url_prefix='/api/products')

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB per image
MAX_IMAGES_PER_PRODUCT = 5

def allowed_file(filename):
    """Validates allowed image file extensions."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_upload_folder():
    """Resolves and ensures the product uploads directory exists."""
    if current_app and current_app.config.get('UPLOAD_FOLDER'):
        folder = current_app.config['UPLOAD_FOLDER']
    else:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        folder = os.path.join(base_dir, 'uploads', 'products')
    os.makedirs(folder, exist_ok=True)
    return folder

@product_bp.route('/categories', methods=['GET'])
def get_categories():
    """
    Fetches all active product categories including 'Others'.
    """
    categories = query_db("SELECT category_id, category_name, description FROM categories WHERE is_active = TRUE ORDER BY category_id ASC")
    return jsonify({"success": True, "categories": categories}), 200

@product_bp.route('/my-listings', methods=['GET'])
@login_required
def get_my_listings():
    """
    Retrieves all product listings posted by the currently authenticated student (any status).
    """
    seller_id = session['user_id']
    products = query_db(
        """
        SELECT p.product_id, p.title, p.description, p.price, p.item_condition,
               p.status, p.created_at, c.category_id, c.category_name,
               img.image_url AS primary_image_url
        FROM products p
        JOIN categories c ON p.category_id = c.category_id
        LEFT JOIN product_images img ON p.product_id = img.product_id AND img.is_primary = TRUE
        WHERE p.seller_id = %s
        ORDER BY p.created_at DESC
        """,
        (seller_id,)
    )
    for p in products:
        desc = p.get('description', '')
        if desc.startswith('[') and ']' in desc:
            p['custom_category'] = desc[1:desc.index(']')]

    return jsonify({"success": True, "count": len(products), "products": products}), 200

@product_bp.route('', methods=['GET'])
def get_products():
    """
    Retrieves catalog listings with search keyword, category filtering,
    condition filtering, price boundaries, and sorting.
    """
    search_query = request.args.get('q', '').strip()
    category_id = request.args.get('category_id')
    condition = request.args.get('condition')
    min_price = request.args.get('min_price')
    max_price = request.args.get('max_price')
    sort_by = request.args.get('sort_by', 'newest')

    sql = """
        SELECT p.product_id, p.title, p.description, p.price, p.item_condition,
               p.status, p.created_at, c.category_id, c.category_name, sp.full_name AS seller_name,
               d.department_code AS seller_dept, img.image_url AS primary_image_url
        FROM products p
        JOIN categories c ON p.category_id = c.category_id
        JOIN student_profiles sp ON p.seller_id = sp.user_id
        JOIN departments d ON sp.department_id = d.department_id
        LEFT JOIN product_images img ON p.product_id = img.product_id AND img.is_primary = TRUE
        WHERE p.status = 'available'
    """
    params = []

    if search_query:
        sql += " AND (p.title LIKE %s OR p.description LIKE %s)"
        params.extend([f"%{search_query}%", f"%{search_query}%"])

    if category_id:
        sql += " AND p.category_id = %s"
        params.append(category_id)

    if condition:
        sql += " AND p.item_condition = %s"
        params.append(condition)

    if min_price:
        sql += " AND p.price >= %s"
        params.append(float(min_price))

    if max_price:
        sql += " AND p.price <= %s"
        params.append(float(max_price))

    # Sorting
    if sort_by == 'price_asc':
        sql += " ORDER BY p.price ASC"
    elif sort_by == 'price_desc':
        sql += " ORDER BY p.price DESC"
    elif sort_by == 'oldest':
        sql += " ORDER BY p.created_at ASC"
    else:  # Default 'newest'
        sql += " ORDER BY p.created_at DESC"

    products = query_db(sql, params)

    # Surface custom category if present in description format [Custom Type]
    for p in products:
        desc = p.get('description', '')
        if desc.startswith('[') and ']' in desc:
            p['custom_category'] = desc[1:desc.index(']')]

    return jsonify({"success": True, "count": len(products), "products": products}), 200

@product_bp.route('/<int:product_id>', methods=['GET'])
def get_product_details(product_id):
    """
    Returns full details for a single product listing, including all photos.
    """
    product = query_db(
        """
        SELECT p.product_id, p.seller_id, p.title, p.description, p.price,
               p.item_condition, p.status, p.created_at, c.category_id, c.category_name,
               sp.full_name AS seller_name, sp.roll_number AS seller_roll,
               d.department_name AS seller_department,
               (SELECT COALESCE(ROUND(AVG(rating), 2), 0.0) FROM reviews WHERE reviewee_id = p.seller_id) AS seller_rating
        FROM products p
        JOIN categories c ON p.category_id = c.category_id
        JOIN student_profiles sp ON p.seller_id = sp.user_id
        JOIN departments d ON sp.department_id = d.department_id
        WHERE p.product_id = %s
        """,
        (product_id,),
        one=True
    )

    if not product:
        return jsonify({"success": False, "error": "Product listing not found."}), 404

    # Fetch associated images (ordered with primary first)
    images = query_db(
        "SELECT image_id, image_url, is_primary FROM product_images WHERE product_id = %s ORDER BY is_primary DESC, image_id ASC",
        (product_id,)
    )
    product['images'] = images

    # Surface custom category if present
    desc = product.get('description', '')
    if desc.startswith('[') and ']' in desc:
        product['custom_category'] = desc[1:desc.index(']')]

    return jsonify({"success": True, "product": product}), 200

@product_bp.route('', methods=['POST'])
@login_required
def create_product():
    """
    Creates a new product listing posted by the authenticated student.
    Supports both direct image uploads (multipart/form-data) and JSON payloads.
    Enforces maximum 5 images, valid formats (JPG, JPEG, PNG, WEBP), and 5 MB per file.
    """
    seller_id = session['user_id']
    uploaded_files = []
    image_urls = []
    custom_category = ''

    # Handle multipart/form-data vs application/json
    if request.is_json:
        data = request.get_json() or {}
        title = data.get('title', '').strip()
        description = data.get('description', '').strip()
        price = data.get('price')
        category_id = data.get('category_id')
        item_condition = data.get('item_condition')
        custom_category = data.get('custom_category', '').strip()
        if data.get('image_urls'):
            image_urls.extend(data.get('image_urls'))
        elif data.get('image_url'):
            image_urls.append(data.get('image_url'))
    else:
        # Multipart form data
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price')
        category_id = request.form.get('category_id')
        item_condition = request.form.get('item_condition')
        custom_category = request.form.get('custom_category', '').strip()

        # Files from file picker or drag-and-drop
        if 'images' in request.files:
            uploaded_files = request.files.getlist('images')
        elif 'image' in request.files:
            uploaded_files = [request.files['image']]

        # Fallback manual URL if supplied
        if request.form.get('image_url'):
            image_urls.append(request.form.get('image_url').strip())

    if not title or not description or price is None or not category_id or not item_condition:
        return jsonify({"success": False, "error": "All listing fields are required."}), 400

    try:
        price_val = float(price)
        if price_val < 0:
            return jsonify({"success": False, "error": "Price must be non-negative."}), 400
    except ValueError:
        return jsonify({"success": False, "error": "Invalid price format."}), 400

    # Validate image file limit (max 5)
    valid_files = [f for f in uploaded_files if f and f.filename]
    if len(valid_files) > MAX_IMAGES_PER_PRODUCT:
        return jsonify({"success": False, "error": f"Maximum {MAX_IMAGES_PER_PRODUCT} images allowed per product."}), 400

    # Validate each image format and file size
    upload_dir = get_upload_folder()
    saved_image_urls = []

    for file in valid_files:
        if not allowed_file(file.filename):
            return jsonify({
                "success": False,
                "error": f"Unsupported format in '{file.filename}'. Allowed formats: JPG, JPEG, PNG, WEBP."
            }), 400

        # Enforce 5 MB maximum file size
        file.seek(0, os.SEEK_END)
        size = file.tell()
        file.seek(0)
        if size > MAX_FILE_SIZE:
            return jsonify({
                "success": False,
                "error": f"Image '{file.filename}' exceeds maximum allowed size of 5 MB."
            }), 400

        # Generate collision-free safe unique filename
        ext = file.filename.rsplit('.', 1)[1].lower()
        unique_name = f"prod_{uuid.uuid4().hex[:12]}_{int(time.time())}.{ext}"
        destination = os.path.join(upload_dir, unique_name)
        file.save(destination)
        saved_image_urls.append(f"/uploads/products/{unique_name}")

    # Combine with any specified URLs
    for url in image_urls:
        if url and url.strip():
            saved_image_urls.append(url.strip())

    # Handle "Others" category custom description
    cat_record = query_db("SELECT category_name FROM categories WHERE category_id = %s", (category_id,), one=True)
    if cat_record and cat_record['category_name'].lower() == 'others' and custom_category:
        if not description.startswith(f"[{custom_category}]"):
            description = f"[{custom_category}] {description}"

    product_id = modify_db(
        """
        INSERT INTO products (seller_id, category_id, title, description, price, item_condition, status)
        VALUES (%s, %s, %s, %s, %s, %s, 'available')
        """,
        (seller_id, category_id, title, description, price_val, item_condition),
        return_id=True
    )

    # Insert image records into MySQL product_images table
    for idx, img_url in enumerate(saved_image_urls):
        is_primary = (idx == 0)
        modify_db(
            "INSERT INTO product_images (product_id, image_url, is_primary) VALUES (%s, %s, %s)",
            (product_id, img_url, is_primary)
        )

    return jsonify({
        "success": True,
        "message": "Product listed successfully!",
        "product_id": product_id,
        "images_count": len(saved_image_urls)
    }), 201

@product_bp.route('/<int:product_id>', methods=['PUT'])
@login_required
def update_product(product_id):
    """
    Updates product listing details and optionally uploads replacement/additional images.
    Only the original seller or admin can edit.
    """
    user_id = session['user_id']
    product = query_db("SELECT seller_id, status FROM products WHERE product_id = %s", (product_id,), one=True)
    if not product:
        return jsonify({"success": False, "error": "Product not found."}), 404

    if product['seller_id'] != user_id and session.get('role') != 'admin':
        return jsonify({"success": False, "error": "Unauthorized. You can only edit your own listings."}), 403

    uploaded_files = []
    custom_category = ''

    if request.is_json:
        data = request.get_json() or {}
        title = data.get('title')
        description = data.get('description')
        price = data.get('price')
        category_id = data.get('category_id')
        item_condition = data.get('item_condition')
        status = data.get('status')
        custom_category = data.get('custom_category', '').strip()
    else:
        title = request.form.get('title')
        description = request.form.get('description')
        price = request.form.get('price')
        category_id = request.form.get('category_id')
        item_condition = request.form.get('item_condition')
        status = request.form.get('status')
        custom_category = request.form.get('custom_category', '').strip()
        if 'images' in request.files:
            uploaded_files = request.files.getlist('images')

    if description and custom_category and not description.startswith(f"[{custom_category}]"):
        description = f"[{custom_category}] {description}"

    modify_db(
        """
        UPDATE products
        SET title = COALESCE(%s, title),
            description = COALESCE(%s, description),
            price = COALESCE(%s, price),
            category_id = COALESCE(%s, category_id),
            item_condition = COALESCE(%s, item_condition),
            status = COALESCE(%s, status)
        WHERE product_id = %s
        """,
        (title, description, price, category_id, item_condition, status, product_id)
    )

    # Process any newly uploaded images during product editing
    valid_files = [f for f in uploaded_files if f and f.filename]
    if valid_files:
        upload_dir = get_upload_folder()
        for file in valid_files[:MAX_IMAGES_PER_PRODUCT]:
            if allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                unique_name = f"prod_{uuid.uuid4().hex[:12]}_{int(time.time())}.{ext}"
                file.save(os.path.join(upload_dir, unique_name))
                img_url = f"/uploads/products/{unique_name}"
                # Check if product already has primary image
                has_primary = query_db("SELECT image_id FROM product_images WHERE product_id = %s AND is_primary = TRUE", (product_id,), one=True)
                is_pri = (has_primary is None)
                modify_db(
                    "INSERT INTO product_images (product_id, image_url, is_primary) VALUES (%s, %s, %s)",
                    (product_id, img_url, is_pri)
                )

    return jsonify({"success": True, "message": "Product listing updated successfully."}), 200

@product_bp.route('/<int:product_id>', methods=['DELETE'])
@login_required
def delete_product(product_id):
    """
    Deletes or archives a product listing and handles associated image storage cleanly.
    Only the original seller or admin can delete.
    """
    user_id = session['user_id']
    product = query_db("SELECT seller_id FROM products WHERE product_id = %s", (product_id,), one=True)
    if not product:
        return jsonify({"success": False, "error": "Product not found."}), 404

    if product['seller_id'] != user_id and session.get('role') != 'admin':
        return jsonify({"success": False, "error": "Unauthorized. You cannot delete this listing."}), 403

    # Check if this product has existing orders
    has_orders = query_db("SELECT order_item_id FROM order_items WHERE product_id = %s", (product_id,), one=True)
    upload_dir = get_upload_folder()

    if has_orders:
        # Archive status to protect historical order data
        modify_db("UPDATE products SET status = 'archived' WHERE product_id = %s", (product_id,))
        return jsonify({"success": True, "message": "Product archived (historical order retained)."}), 200
    else:
        # Full cleanup: clean up physically stored uploaded images from disk
        images = query_db("SELECT image_url FROM product_images WHERE product_id = %s", (product_id,))
        for img in images:
            url = img.get('image_url', '')
            if url.startswith('/uploads/products/'):
                fname = os.path.basename(url)
                fpath = os.path.join(upload_dir, fname)
                if os.path.exists(fpath):
                    try:
                        os.remove(fpath)
                    except OSError:
                        pass

        # Delete image rows, cart items, wishlist items, and product record
        modify_db("DELETE FROM product_images WHERE product_id = %s", (product_id,))
        modify_db("DELETE FROM cart_items WHERE product_id = %s", (product_id,))
        modify_db("DELETE FROM wishlists WHERE product_id = %s", (product_id,))
        modify_db("DELETE FROM products WHERE product_id = %s", (product_id,))

        return jsonify({"success": True, "message": "Product and associated images deleted successfully."}), 200
