"""
====================================================
WIZARD E-Commerce - Product Routes
Products, Search, Filter
====================================================
"""
from flask import Blueprint, request, jsonify, session
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import execute_query
products_bp = Blueprint('products', __name__, url_prefix='/api/products')
@products_bp.route('/', methods=['GET'])
def get_products():
    """Get all products with optional filtering."""
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    min_price = request.args.get('min_price', 0)
    max_price = request.args.get('max_price', 999999)
    sort = request.args.get('sort', 'default')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    offset = (page - 1) * per_page
    
    # Build query dynamically
    conditions = ['is_active = TRUE']
    params = []
    
    if category and category != 'all':
        conditions.append('category = %s')
        params.append(category)
    
    if search:
        conditions.append('(name LIKE %s OR description LIKE %s OR subcategory LIKE %s)')
        search_term = f'%{search}%'
        params.extend([search_term, search_term, search_term])
    
    conditions.append('price >= %s AND price <= %s')
    params.extend([float(min_price), float(max_price)])
    
    where_clause = ' AND '.join(conditions)
    
    # Sort order
    sort_map = {
        'price_asc': 'price ASC',
        'price_desc': 'price DESC',
        'rating': 'rating DESC',
        'newest': 'created_at DESC',
        'default': 'id ASC'
    }
    order_by = sort_map.get(sort, 'id ASC')
    
    # Get total count
    count_query = f'SELECT COUNT(*) as total FROM products WHERE {where_clause}'
    count_result = execute_query(count_query, tuple(params), fetch_one=True)
    total = count_result['total'] if count_result else 0
    
    # Get products
    query = f'''
        SELECT id, name, description, price, original_price, category, 
               subcategory, image_url, badge, rating, reviews_count, stock
        FROM products 
        WHERE {where_clause}
        ORDER BY {order_by}
        LIMIT %s OFFSET %s
    '''
    params.extend([per_page, offset])
    products = execute_query(query, tuple(params), fetch=True)
    
    # Calculate discount percentage
    if products:
        for p in products:
            if p.get('original_price') and p['original_price'] > p['price']:
                p['discount'] = int((1 - p['price'] / p['original_price']) * 100)
            else:
                p['discount'] = 0
            # Convert Decimal to float
            p['price'] = float(p['price'])
            if p['original_price']:
                p['original_price'] = float(p['original_price'])
    
    return jsonify({
        'success': True,
        'products': products or [],
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': (total + per_page - 1) // per_page
    })
@products_bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get single product details."""
    product = execute_query(
        'SELECT * FROM products WHERE id = %s AND is_active = TRUE',
        (product_id,), fetch_one=True
    )
    
    if not product:
        return jsonify({'success': False, 'message': 'Product not found'}), 404
    
    # Convert Decimal to float
    product['price'] = float(product['price'])
    if product['original_price']:
        product['original_price'] = float(product['original_price'])
        product['discount'] = int((1 - product['price'] / product['original_price']) * 100)
    
    # Get related products
    related = execute_query(
        'SELECT id, name, price, image_url, rating FROM products WHERE category = %s AND id != %s AND is_active = TRUE LIMIT 4',
        (product['category'], product_id), fetch=True
    )
    
    if related:
        for r in related:
            r['price'] = float(r['price'])
    
    return jsonify({
        'success': True,
        'product': product,
        'related': related or []
    })
@products_bp.route('/search', methods=['GET'])
def search_products():
    """Search products by name."""
    query = request.args.get('q', '').strip()
    if not query or len(query) < 2:
        return jsonify({'success': False, 'message': 'Query too short', 'products': []})
    
    products = execute_query(
        '''SELECT id, name, price, category, image_url, rating 
           FROM products 
           WHERE (name LIKE %s OR subcategory LIKE %s) AND is_active = TRUE 
           LIMIT 10''',
        (f'%{query}%', f'%{query}%'), fetch=True
    )
    
    if products:
        for p in products:
            p['price'] = float(p['price'])
    
    return jsonify({'success': True, 'products': products or [], 'query': query})
@products_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get product categories with counts."""
    categories = execute_query(
        'SELECT category, COUNT(*) as count FROM products WHERE is_active = TRUE GROUP BY category',
        fetch=True
    )
    return jsonify({'success': True, 'categories': categories or []})
@products_bp.route('/featured', methods=['GET'])
def get_featured():
    """Get featured/bestseller products."""
    products = execute_query(
        '''SELECT id, name, price, original_price, image_url, badge, rating, category
           FROM products 
           WHERE is_active = TRUE AND badge IS NOT NULL 
           ORDER BY rating DESC LIMIT 8''',
        fetch=True
    )
    
    if products:
        for p in products:
            p['price'] = float(p['price'])
            if p['original_price']:
                p['original_price'] = float(p['original_price'])
    
    return jsonify({'success': True, 'products': products or []})
@products_bp.route('/wishlist/add', methods=['POST'])
def add_to_wishlist():
    """Add product to wishlist."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    data = request.get_json()
    product_id = data.get('product_id')
    
    execute_query(
        'INSERT IGNORE INTO wishlists (user_id, product_id) VALUES (%s, %s)',
        (session['user_id'], product_id)
    )
    return jsonify({'success': True, 'message': 'Added to wishlist!'})
@products_bp.route('/wishlist', methods=['GET'])
def get_wishlist():
    """Get user's wishlist."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    products = execute_query(
        '''SELECT p.id, p.name, p.price, p.image_url, p.category
           FROM wishlists w JOIN products p ON w.product_id = p.id
           WHERE w.user_id = %s''',
        (session['user_id'],), fetch=True
    )
    
    if products:
        for p in products:
            p['price'] = float(p['price'])
    
    return jsonify({'success': True, 'products': products or []})
