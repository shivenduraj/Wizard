"""
====================================================
WIZARD E-Commerce - Order Routes
Place Orders, Track, History
====================================================
"""

from flask import Blueprint, request, jsonify, session
from datetime import datetime, timedelta
import random
import string
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import execute_query

orders_bp = Blueprint('orders', __name__, url_prefix='/api/orders')

# Indian city hubs for tracking simulation
HUBS = {
    'source': ['Gorakhpur Hub', 'Varanasi Hub', 'Lucknow Hub'],
    'transit': ['Delhi Hub', 'Mumbai Hub', 'Kolkata Hub', 'Chennai Hub', 'Hyderabad Hub',
                'Bangalore Hub', 'Pune Hub', 'Ahmedabad Hub', 'Jaipur Hub'],
}

def generate_order_id():
    """Generate unique order ID like WIZ2024XXXXXX."""
    year = datetime.now().year
    random_part = ''.join(random.choices(string.digits + string.ascii_uppercase, k=6))
    return f'WIZ{year}{random_part}'


def get_estimated_delivery(days_range=(3, 5)):
    """Get estimated delivery date."""
    days = random.randint(*days_range)
    return datetime.now() + timedelta(days=days)


@orders_bp.route('/place', methods=['POST'])
def place_order():
    """Place a new order."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    data = request.get_json()
    user_id = session['user_id']
    
    # Get cart items
    cart_items = execute_query(
        '''SELECT c.product_id, c.quantity, p.price, p.name, p.stock
           FROM cart c JOIN products p ON c.product_id = p.id
           WHERE c.user_id = %s''',
        (user_id,), fetch=True
    )
    
    if not cart_items:
        return jsonify({'success': False, 'message': 'Your cart is empty!'}), 400
    
    # Calculate total
    total = sum(float(item['price']) * item['quantity'] for item in cart_items)
    
    # Get or create address
    address_data = data.get('address', {})
    address_id = data.get('address_id')
    
    if not address_id and address_data:
        # Insert new address
        address_id = execute_query(
            '''INSERT INTO addresses (user_id, name, phone, street, city, state, pincode)
               VALUES (%s, %s, %s, %s, %s, %s, %s)''',
            (user_id, address_data.get('name', session['user_name']),
             address_data.get('phone', ''),
             address_data.get('street', ''),
             address_data.get('city', ''),
             address_data.get('state', ''),
             address_data.get('pincode', ''))
        )
    
    # Generate tracking info
    order_id_str = generate_order_id()
    dispatch_hub = random.choice(HUBS['source'])
    destination_city = address_data.get('city', 'Your City')
    destination_hub = f"{destination_city} Delivery Hub"
    current_hub = random.choice(HUBS['transit'])
    estimated_delivery = get_estimated_delivery()
    
    # Payment method
    payment_method = data.get('payment_method', 'cod')
    payment_status = 'paid' if payment_method != 'cod' else 'pending'
    
    # Insert order
    order_db_id = execute_query(
        '''INSERT INTO orders (order_id, user_id, address_id, total_amount, payment_method,
           payment_status, dispatch_hub, current_hub, destination_hub, estimated_delivery)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)''',
        (order_id_str, user_id, address_id, total, payment_method, payment_status,
         dispatch_hub, current_hub, destination_hub, estimated_delivery)
    )
    
    if not order_db_id:
        return jsonify({'success': False, 'message': 'Order placement failed. Try again.'}), 500
    
    # Insert order items
    for item in cart_items:
        execute_query(
            'INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)',
            (order_db_id, item['product_id'], item['quantity'], float(item['price']))
        )
        # Reduce stock
        execute_query(
            'UPDATE products SET stock = stock - %s WHERE id = %s',
            (item['quantity'], item['product_id'])
        )
    
    # Clear cart
    execute_query('DELETE FROM cart WHERE user_id = %s', (user_id,))
    
    return jsonify({
        'success': True,
        'message': 'Order placed successfully! 🎉',
        'order': {
            'order_id': order_id_str,
            'total': total,
            'payment_method': payment_method,
            'estimated_delivery': estimated_delivery.strftime('%d %B %Y'),
            'status': 'ordered',
            'dispatch_hub': dispatch_hub
        }
    })


@orders_bp.route('/history', methods=['GET'])
def order_history():
    """Get user's order history."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    orders = execute_query(
        '''SELECT o.id, o.order_id, o.total_amount, o.payment_method, o.payment_status,
                  o.order_status, o.estimated_delivery, o.created_at,
                  a.city, a.state
           FROM orders o LEFT JOIN addresses a ON o.address_id = a.id
           WHERE o.user_id = %s
           ORDER BY o.created_at DESC''',
        (session['user_id'],), fetch=True
    )
    
    if orders:
        for order in orders:
            order['total_amount'] = float(order['total_amount'])
            if order['created_at']:
                order['created_at'] = str(order['created_at'])
            if order['estimated_delivery']:
                order['estimated_delivery'] = str(order['estimated_delivery'])
            
            # Get item count for each order
            count = execute_query(
                'SELECT SUM(quantity) as items FROM order_items WHERE order_id = %s',
                (order['id'],), fetch_one=True
            )
            order['item_count'] = count['items'] if count else 0
    
    return jsonify({'success': True, 'orders': orders or []})


@orders_bp.route('/track/<order_id>', methods=['GET'])
def track_order(order_id):
    """Track order by order ID string."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    order = execute_query(
        '''SELECT o.*, a.name as customer_name, a.phone, a.street, a.city, a.state, a.pincode
           FROM orders o LEFT JOIN addresses a ON o.address_id = a.id
           WHERE o.order_id = %s AND o.user_id = %s''',
        (order_id, session['user_id']), fetch_one=True
    )
    
    if not order:
        return jsonify({'success': False, 'message': 'Order not found'}), 404
    
    # Build tracking timeline
    status = order['order_status']
    created = order['created_at']
    
    timeline = [
        {
            'status': 'ordered',
            'label': '✅ Order Placed',
            'desc': f'Order #{order["order_id"]} confirmed',
            'time': str(created) if created else '',
            'done': True
        },
        {
            'status': 'packed',
            'label': '📦 Order Packed',
            'desc': f'Packed at {order["seller_location"]}',
            'time': str(created + timedelta(hours=2)) if created else '',
            'done': status in ['packed', 'shipped', 'out_for_delivery', 'delivered']
        },
        {
            'status': 'shipped',
            'label': '🚚 Shipped',
            'desc': f'Left {order["dispatch_hub"]}',
            'time': str(order.get('shipped_at', '')) if order.get('shipped_at') else '',
            'done': status in ['shipped', 'out_for_delivery', 'delivered'],
            'location': order['dispatch_hub']
        },
        {
            'status': 'transit',
            'label': '🔄 In Transit',
            'desc': f'At {order["current_hub"]}',
            'time': '',
            'done': status in ['shipped', 'out_for_delivery', 'delivered'],
            'location': order['current_hub']
        },
        {
            'status': 'out_for_delivery',
            'label': '🏍️ Out for Delivery',
            'desc': f'Heading to {order.get("city", "your address")}',
            'time': '',
            'done': status in ['out_for_delivery', 'delivered']
        },
        {
            'status': 'delivered',
            'label': '✅ Delivered',
            'desc': 'Package delivered successfully!',
            'time': str(order['delivered_at']) if order.get('delivered_at') else '',
            'done': status == 'delivered'
        }
    ]
    
    # Convert datetime objects to strings
    order_data = {k: str(v) if hasattr(v, 'strftime') else v for k, v in order.items()}
    
    if order_data.get('total_amount'):
        order_data['total_amount'] = float(order['total_amount'])
    
    # Get order items
    items = execute_query(
        '''SELECT oi.quantity, oi.price, p.name, p.image_url
           FROM order_items oi JOIN products p ON oi.product_id = p.id
           WHERE oi.order_id = %s''',
        (order['id'],), fetch=True
    )
    
    if items:
        for item in items:
            item['price'] = float(item['price'])
    
    return jsonify({
        'success': True,
        'order': order_data,
        'timeline': timeline,
        'items': items or [],
        'tracking': {
            'seller': order['seller_location'],
            'dispatch_hub': order['dispatch_hub'],
            'current_hub': order['current_hub'],
            'destination': order['destination_hub'],
            'customer_city': order.get('city', ''),
        }
    })


@orders_bp.route('/cancel/<order_id>', methods=['POST'])
def cancel_order(order_id):
    """Cancel an order."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    order = execute_query(
        'SELECT id, order_status FROM orders WHERE order_id = %s AND user_id = %s',
        (order_id, session['user_id']), fetch_one=True
    )
    
    if not order:
        return jsonify({'success': False, 'message': 'Order not found'}), 404
    
    if order['order_status'] in ['shipped', 'out_for_delivery', 'delivered']:
        return jsonify({'success': False, 'message': 'Order cannot be cancelled at this stage'}), 400
    
    execute_query(
        'UPDATE orders SET order_status = %s WHERE id = %s',
        ('cancelled', order['id'])
    )
    
    return jsonify({'success': True, 'message': 'Order cancelled successfully. Refund will be processed in 5-7 days.'})


@orders_bp.route('/address/save', methods=['POST'])
def save_address():
    """Save delivery address."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    data = request.get_json()
    
    address_id = execute_query(
        '''INSERT INTO addresses (user_id, name, phone, street, city, state, pincode)
           VALUES (%s, %s, %s, %s, %s, %s, %s)''',
        (session['user_id'], data.get('name'), data.get('phone'),
         data.get('street'), data.get('city'), data.get('state'), data.get('pincode'))
    )
    
    return jsonify({'success': True, 'address_id': address_id, 'message': 'Address saved!'})


@orders_bp.route('/addresses', methods=['GET'])
def get_addresses():
    """Get user's saved addresses."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    addresses = execute_query(
        'SELECT * FROM addresses WHERE user_id = %s ORDER BY is_default DESC, id DESC',
        (session['user_id'],), fetch=True
    )
    
    return jsonify({'success': True, 'addresses': addresses or []})
