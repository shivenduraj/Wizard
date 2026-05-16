"""
====================================================
WIZARD E-Commerce - Admin Routes
Admin Dashboard & Management
====================================================
"""
from flask import Blueprint, request, jsonify, session
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import execute_query
from functools import wraps
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')
def admin_required(f):
    """Decorator to require admin authentication."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            return jsonify({'success': False, 'message': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated
@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    """Admin dashboard analytics."""
    # Total stats
    users_count = execute_query('SELECT COUNT(*) as c FROM users WHERE is_admin = FALSE', fetch_one=True)
    orders_count = execute_query('SELECT COUNT(*) as c FROM orders', fetch_one=True)
    products_count = execute_query('SELECT COUNT(*) as c FROM products WHERE is_active = TRUE', fetch_one=True)
    revenue = execute_query(
        'SELECT SUM(total_amount) as r FROM orders WHERE payment_status = "paid"', fetch_one=True
    )
    
    # Recent orders
    recent_orders = execute_query(
        '''SELECT o.order_id, o.total_amount, o.order_status, o.created_at, u.name as customer
           FROM orders o JOIN users u ON o.user_id = u.id
           ORDER BY o.created_at DESC LIMIT 5''',
        fetch=True
    )
    
    if recent_orders:
        for o in recent_orders:
            o['total_amount'] = float(o['total_amount'])
            o['created_at'] = str(o['created_at'])
    
    # Support tickets pending
    pending_tickets = execute_query(
        'SELECT COUNT(*) as c FROM support_tickets WHERE status = "open"', fetch_one=True
    )
    
    return jsonify({
        'success': True,
        'stats': {
            'total_users': users_count['c'] if users_count else 0,
            'total_orders': orders_count['c'] if orders_count else 0,
            'total_products': products_count['c'] if products_count else 0,
            'total_revenue': float(revenue['r'] or 0) if revenue else 0,
            'pending_tickets': pending_tickets['c'] if pending_tickets else 0,
        },
        'recent_orders': recent_orders or []
    })
@admin_bp.route('/products', methods=['GET'])
@admin_required
def admin_products():
    """Get all products for admin."""
    products = execute_query(
        'SELECT * FROM products ORDER BY created_at DESC',
        fetch=True
    )
    if products:
        for p in products:
            p['price'] = float(p['price'])
            if p['original_price']:
                p['original_price'] = float(p['original_price'])
            if p.get('created_at'):
                p['created_at'] = str(p['created_at'])
    return jsonify({'success': True, 'products': products or []})
@admin_bp.route('/products/add', methods=['POST'])
@admin_required
def add_product():
    """Add a new product."""
    data = request.get_json()
    
    product_id = execute_query(
        '''INSERT INTO products (name, description, price, original_price, category, 
           subcategory, image_url, badge, rating, stock)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)''',
        (data.get('name'), data.get('description'), data.get('price'),
         data.get('original_price'), data.get('category'), data.get('subcategory'),
         data.get('image_url'), data.get('badge'), data.get('rating', 4.0),
         data.get('stock', 100))
    )
    
    return jsonify({'success': True, 'message': 'Product added!', 'product_id': product_id})
@admin_bp.route('/products/<int:product_id>', methods=['PUT'])
@admin_required
def update_product(product_id):
    """Update a product."""
    data = request.get_json()
    
    execute_query(
        '''UPDATE products SET name=%s, description=%s, price=%s, original_price=%s,
           category=%s, subcategory=%s, image_url=%s, badge=%s, stock=%s, is_active=%s
           WHERE id=%s''',
        (data.get('name'), data.get('description'), data.get('price'),
         data.get('original_price'), data.get('category'), data.get('subcategory'),
         data.get('image_url'), data.get('badge'), data.get('stock'),
         data.get('is_active', True), product_id)
    )
    
    return jsonify({'success': True, 'message': 'Product updated!'})
@admin_bp.route('/products/<int:product_id>', methods=['DELETE'])
@admin_required
def delete_product(product_id):
    """Soft delete a product."""
    execute_query(
        'UPDATE products SET is_active = FALSE WHERE id = %s', (product_id,)
    )
    return jsonify({'success': True, 'message': 'Product deactivated!'})
@admin_bp.route('/orders', methods=['GET'])
@admin_required
def admin_orders():
    """Get all orders for admin."""
    status_filter = request.args.get('status', '')
    query = '''SELECT o.order_id, o.total_amount, o.order_status, o.payment_method,
                      o.payment_status, o.created_at, u.name as customer, u.email,
                      a.city, a.state
               FROM orders o 
               JOIN users u ON o.user_id = u.id
               LEFT JOIN addresses a ON o.address_id = a.id'''
    
    if status_filter:
        query += f' WHERE o.order_status = "{status_filter}"'
    query += ' ORDER BY o.created_at DESC'
    
    orders = execute_query(query, fetch=True)
    if orders:
        for o in orders:
            o['total_amount'] = float(o['total_amount'])
            o['created_at'] = str(o['created_at'])
    
    return jsonify({'success': True, 'orders': orders or []})
@admin_bp.route('/orders/update-status', methods=['POST'])
@admin_required
def update_order_status():
    """Update order status."""
    data = request.get_json()
    order_id = data.get('order_id')
    new_status = data.get('status')
    
    valid_statuses = ['ordered', 'packed', 'shipped', 'out_for_delivery', 'delivered', 'cancelled']
    if new_status not in valid_statuses:
        return jsonify({'success': False, 'message': 'Invalid status'}), 400
    
    execute_query(
        'UPDATE orders SET order_status = %s WHERE order_id = %s',
        (new_status, order_id)
    )
    
    if new_status == 'shipped':
        execute_query(
            'UPDATE orders SET shipped_at = NOW() WHERE order_id = %s', (order_id,)
        )
    elif new_status == 'delivered':
        execute_query(
            'UPDATE orders SET delivered_at = NOW() WHERE order_id = %s', (order_id,)
        )
    
    return jsonify({'success': True, 'message': f'Order status updated to {new_status}'})
@admin_bp.route('/users', methods=['GET'])
@admin_required
def admin_users():
    """Get all users."""
    users = execute_query(
        'SELECT id, name, email, phone, is_admin, created_at FROM users ORDER BY created_at DESC',
        fetch=True
    )
    if users:
        for u in users:
            u['created_at'] = str(u['created_at'])
    return jsonify({'success': True, 'users': users or []})
@admin_bp.route('/support-tickets', methods=['GET'])
@admin_required
def admin_tickets():
    """Get all support tickets."""
    tickets = execute_query(
        'SELECT * FROM support_tickets ORDER BY created_at DESC',
        fetch=True
    )
    if tickets:
        for t in tickets:
            t['created_at'] = str(t['created_at'])
    return jsonify({'success': True, 'tickets': tickets or []})
@admin_bp.route('/support-tickets/update', methods=['POST'])
@admin_required
def update_ticket():
    """Update ticket status."""
    data = request.get_json()
    ticket_id = data.get('ticket_id')
    status = data.get('status')
    
    execute_query(
        'UPDATE support_tickets SET status = %s WHERE ticket_id = %s',
        (status, ticket_id)
    )
    return jsonify({'success': True, 'message': 'Ticket updated!'})
