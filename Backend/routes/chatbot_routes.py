"""
====================================================
WIZARD E-Commerce - Chatbot & Support Routes
AI Chat + Support Tickets
====================================================
"""

from flask import Blueprint, request, jsonify, session
import random
import string
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import execute_query
from chatbot.chatbot import get_chatbot_response

chatbot_bp = Blueprint('chatbot', __name__, url_prefix='/api/chatbot')
support_bp = Blueprint('support', __name__, url_prefix='/api/support')

# In-memory conversation history (per session)
conversation_store = {}


@chatbot_bp.route('/chat', methods=['POST'])
def chat():
    """Main chatbot endpoint."""
    data = request.get_json()
    user_message = data.get('message', '').strip()
    
    if not user_message:
        return jsonify({'success': False, 'response': 'Please type a message'}), 400
    
    # Get session ID for conversation history
    session_id = session.get('session_id', request.remote_addr)
    user_id = session.get('user_id')
    
    # Get conversation history
    history = conversation_store.get(session_id, [])
    
    # Get AI response
    result = get_chatbot_response(user_message, history, user_id)
    response_text = result['response']
    source = result['source']
    
    # Update conversation history
    history.append({'role': 'user', 'content': user_message})
    history.append({'role': 'assistant', 'content': response_text})
    
    # Keep only last 20 messages
    if len(history) > 20:
        history = history[-20:]
    conversation_store[session_id] = history
    
    # Log to database (async-like, don't fail if DB is down)
    try:
        execute_query(
            '''INSERT INTO chatbot_logs (user_id, session_id, user_message, bot_response)
               VALUES (%s, %s, %s, %s)''',
            (user_id, str(session_id), user_message, response_text)
        )
    except Exception:
        pass  # Don't fail chatbot if logging fails
    
    return jsonify({
        'success': True,
        'response': response_text,
        'source': source
    })


@chatbot_bp.route('/history', methods=['GET'])
def get_chat_history():
    """Get recent chat history for current session."""
    session_id = session.get('session_id', request.remote_addr)
    history = conversation_store.get(session_id, [])
    return jsonify({'success': True, 'history': history})


@chatbot_bp.route('/clear', methods=['POST'])
def clear_chat():
    """Clear chat history."""
    session_id = session.get('session_id', request.remote_addr)
    conversation_store.pop(session_id, None)
    return jsonify({'success': True, 'message': 'Chat cleared'})


# ========================
# SUPPORT ROUTES
# ========================

def generate_ticket_id():
    """Generate support ticket ID."""
    return 'TKT' + ''.join(random.choices(string.digits, k=8))


@support_bp.route('/ticket', methods=['POST'])
def submit_ticket():
    """Submit a support ticket."""
    data = request.get_json()
    
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    subject = data.get('subject', '').strip()
    message = data.get('message', '').strip()
    
    if not all([name, email, subject, message]):
        return jsonify({'success': False, 'message': 'All required fields must be filled'}), 400
    
    ticket_id = generate_ticket_id()
    user_id = session.get('user_id')
    
    execute_query(
        '''INSERT INTO support_tickets (ticket_id, user_id, name, email, phone, subject, message)
           VALUES (%s, %s, %s, %s, %s, %s, %s)''',
        (ticket_id, user_id, name, email, phone, subject, message)
    )
    
    return jsonify({
        'success': True,
        'message': f'Support ticket #{ticket_id} submitted! We\'ll respond within 24 hours.',
        'ticket_id': ticket_id
    })


@support_bp.route('/tickets', methods=['GET'])
def get_tickets():
    """Get user's support tickets."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    tickets = execute_query(
        '''SELECT ticket_id, subject, status, priority, created_at
           FROM support_tickets WHERE user_id = %s ORDER BY created_at DESC''',
        (session['user_id'],), fetch=True
    )
    
    if tickets:
        for t in tickets:
            t['created_at'] = str(t['created_at'])
    
    return jsonify({'success': True, 'tickets': tickets or []})


@support_bp.route('/faq', methods=['GET'])
def get_faq():
    """Get FAQ list."""
    faqs = [
        {'q': 'How do I track my order?', 'a': 'Go to My Orders and click "Track Order" next to your order. You\'ll see real-time status.'},
        {'q': 'What is the return policy?', 'a': 'We offer 7-day easy returns. Items must be unused in original packaging.'},
        {'q': 'Is Cash on Delivery available?', 'a': 'Yes! COD is available for all orders across India.'},
        {'q': 'How long does delivery take?', 'a': 'Metro cities: 2-3 days. Other cities: 3-5 days. Remote areas: 5-7 days.'},
        {'q': 'Is my payment information secure?', 'a': 'Yes! We use industry-standard encryption for all payments.'},
        {'q': 'Can I change my order?', 'a': 'Orders can be modified before dispatch. Contact support immediately.'},
        {'q': 'What payment methods are accepted?', 'a': 'COD, UPI (GPay, PhonePe, Paytm), Credit/Debit Cards, Net Banking.'},
        {'q': 'How do I get a refund?', 'a': 'After return pickup, refunds are processed in 5-7 business days to original payment method.'},
    ]
    return jsonify({'success': True, 'faqs': faqs})
