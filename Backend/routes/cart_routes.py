"""
====================================================
WIZARD E-Commerce - Cart Routes
Add, Remove, Update Cart
====================================================
"""
from flask import Blueprint, request, jsonify, session
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import execute_query
cart_bp = Blueprint('cart', __name__, url_prefix='/api/cart')
def get_cart_total(user_id):
    """Calculate cart total for a user."""
    result = execute_query(
        '''SELECT SUM(p.price * c.quantity) as total, COUNT(c.id) as item_count
           FROM cart c JOIN products p ON c.product_id = p.id
           WHERE c.user_id = %s''',
        (user_id,), fetch_one=True
    )
    if result:
        return {
            'total': float(result['total'] or 0),
            'item_count': result['item_count'] or 0
        }
    return {'total': 0, 'item_count': 0}
@cart_bp.route('/', methods=['GET'])
def get_cart():
    """Get user's cart items."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first', 'items': []}), 401
    
    items = execute_query(
        '''SELECT c.id, c.quantity, p.id as product_id, p.name, p.price, 
                  p.image_url, p.stock, p.category
           FROM cart c JOIN products p ON c.product_id = p.id
           WHERE c.user_id = %s
           ORDER BY c.added_at DESC''',
        (session['user_id'],), fetch=True
    )
    
    if items:
        for item in items:
            item['price'] = float(item['price'])
            item['subtotal'] = item['price'] * item['quantity']
    
    cart_info = get_cart_total(session['user_id'])
    
    return jsonify({
        'success': True,
        'items': items or [],
        'total': cart_info['total'],
        'item_count': cart_info['item_count']
    })
@cart_bp.route('/add', methods=['POST'])
def add_to_cart():
    """Add item to cart."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login to add items to cart'}), 401
    
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = int(data.get('quantity', 1))
    
    if not product_id:
        return jsonify({'success': False, 'message': 'Product ID required'}), 400
    
    # Check product exists and has stock
    product = execute_query(
        'SELECT id, name, stock FROM products WHERE id = %s AND is_active = TRUE',
        (product_id,), fetch_one=True
    )
    
    if not product:
        return jsonify({'success': False, 'message': 'Product not found'}), 404
    
    if product['stock'] < quantity:
        return jsonify({'success': False, 'message': f'Only {product["stock"]} items in stock'}), 400
    
    # Check if already in cart - if yes, update quantity
    existing = execute_query(
        'SELECT id, quantity FROM cart WHERE user_id = %s AND product_id = %s',
        (session['user_id'], product_id), fetch_one=True
    )
    
    if existing:
        new_qty = existing['quantity'] + quantity
        if new_qty > product['stock']:
            new_qty = product['stock']
        execute_query(
            'UPDATE cart SET quantity = %s WHERE id = %s',
            (new_qty, existing['id'])
        )
        message = f'Cart updated! {product["name"]} quantity: {new_qty}'
    else:
        execute_query(
            'INSERT INTO cart (user_id, product_id, quantity) VALUES (%s, %s, %s)',
            (session['user_id'], product_id, quantity)
        )
        message = f'{product["name"]} added to cart!'
    
    cart_info = get_cart_total(session['user_id'])
    
    return jsonify({
        'success': True,
        'message': message,
        'item_count': cart_info['item_count'],
        'total': cart_info['total']
    })
@cart_bp.route('/update', methods=['PUT'])
def update_cart():
    """Update cart item quantity."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    data = request.get_json()
    cart_item_id = data.get('cart_id')
    quantity = int(data.get('quantity', 1))
    
    if quantity <= 0:
        # Remove item if quantity is 0
        execute_query(
            'DELETE FROM cart WHERE id = %s AND user_id = %s',
            (cart_item_id, session['user_id'])
        )
        message = 'Item removed from cart'
    else:
        execute_query(
            'UPDATE cart SET quantity = %s WHERE id = %s AND user_id = %s',
            (quantity, cart_item_id, session['user_id'])
        )
        message = 'Cart updated'
    
    cart_info = get_cart_total(session['user_id'])
    return jsonify({
        'success': True,
        'message': message,
        'item_count': cart_info['item_count'],
        'total': cart_info['total']
    })
@cart_bp.route('/remove/<int:cart_id>', methods=['DELETE'])
def remove_from_cart(cart_id):
    """Remove item from cart."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    execute_query(
        'DELETE FROM cart WHERE id = %s AND user_id = %s',
        (cart_id, session['user_id'])
    )
    
    cart_info = get_cart_total(session['user_id'])
    return jsonify({
        'success': True,
        'message': 'Item removed from cart',
        'item_count': cart_info['item_count'],
        'total': cart_info['total']
    })
@cart_bp.route('/clear', methods=['DELETE'])
def clear_cart():
    """Clear all cart items."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    execute_query('DELETE FROM cart WHERE user_id = %s', (session['user_id'],))
    return jsonify({'success': True, 'message': 'Cart cleared', 'item_count': 0, 'total': 0})
@cart_bp.route('/update_by_product', methods=['PUT'])
def update_cart_by_product():
    """Update cart quantity by product_id (used by inline qty controls)."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = int(data.get('quantity', 1))
    
    if quantity <= 0:
        execute_query(
            'DELETE FROM cart WHERE user_id = %s AND product_id = %s',
            (session['user_id'], product_id)
        )
        message = 'Item removed from cart'
    else:
        existing = execute_query(
            'SELECT id FROM cart WHERE user_id = %s AND product_id = %s',
            (session['user_id'], product_id), fetch_one=True
        )
        if existing:
            execute_query(
                'UPDATE cart SET quantity = %s WHERE user_id = %s AND product_id = %s',
                (quantity, session['user_id'], product_id)
            )
        else:
            execute_query(
                'INSERT INTO cart (user_id, product_id, quantity) VALUES (%s, %s, %s)',
                (session['user_id'], product_id, quantity)
            )
        message = 'Cart updated'
    
    cart_info = get_cart_total(session['user_id'])
    return jsonify({
        'success': True,
        'message': message,
        'item_count': cart_info['item_count'],
        'total': cart_info['total']
    })
@cart_bp.route('/count', methods=['GET'])
def get_cart_count():
    """Get cart item count (for navbar badge)."""
    if 'user_id' not in session:
        return jsonify({'count': 0})
    
    result = execute_query(
        'SELECT SUM(quantity) as count FROM cart WHERE user_id = %s',
        (session['user_id'],), fetch_one=True
    )
    count = result['count'] if result and result['count'] else 0
    return jsonify({'count': int(count)})
