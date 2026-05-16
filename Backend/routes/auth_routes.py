"""
====================================================
WIZARD E-Commerce - Authentication Routes
Register, Login, Logout, Profile
====================================================
"""
from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
import re
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import execute_query
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
def validate_email(email):
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None
def validate_phone(phone):
    """Validate Indian phone number."""
    pattern = r'^[6-9]\d{9}$'
    return re.match(pattern, phone) is not None
@auth_bp.route('/register', methods=['POST'])
def register():
    """User registration endpoint."""
    try:
        data = request.get_json()
        
        # Extract fields
        name = data.get('name', '').strip()
        email = data.get('email', '').strip().lower()
        phone = data.get('phone', '').strip()
        password = data.get('password', '')
        confirm_password = data.get('confirm_password', '')
        
        # Validation
        errors = {}
        if not name or len(name) < 2:
            errors['name'] = 'Name must be at least 2 characters'
        if not email or not validate_email(email):
            errors['email'] = 'Invalid email address'
        if phone and not validate_phone(phone):
            errors['phone'] = 'Invalid phone number (10 digits, starting with 6-9)'
        if not password or len(password) < 6:
            errors['password'] = 'Password must be at least 6 characters'
        if password != confirm_password:
            errors['confirm_password'] = 'Passwords do not match'
        
        if errors:
            return jsonify({'success': False, 'errors': errors}), 400
        
        # Check if email already exists
        existing_user = execute_query(
            'SELECT id FROM users WHERE email = %s',
            (email,), fetch_one=True
        )
        
        if existing_user:
            return jsonify({'success': False, 'message': 'Email already registered. Please login!'}), 409
        
        # Hash password securely
        password_hash = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)
        
        # Insert user
        user_id = execute_query(
            'INSERT INTO users (name, email, phone, password_hash) VALUES (%s, %s, %s, %s)',
            (name, email, phone, password_hash)
        )
        
        if user_id:
            # Auto-login after registration
            session['user_id'] = user_id
            session['user_name'] = name
            session['user_email'] = email
            session.permanent = True
            
            return jsonify({
                'success': True,
                'message': f'Welcome to Wizard, {name}! Your account is created.',
                'user': {'id': user_id, 'name': name, 'email': email}
            }), 201
        else:
            return jsonify({'success': False, 'message': 'Registration failed. Try again.'}), 500
            
    except Exception as e:
        print(f"Register error: {e}")
        return jsonify({'success': False, 'message': 'Server error. Please try again.'}), 500
@auth_bp.route('/login', methods=['POST'])
def login():
    """User login endpoint."""
    try:
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'success': False, 'message': 'Email and password are required'}), 400
        
        # Fetch user
        user = execute_query(
            'SELECT id, name, email, phone, password_hash, is_admin FROM users WHERE email = %s',
            (email,), fetch_one=True
        )
        
        if not user:
            return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
        
        # Verify password
        if not check_password_hash(user['password_hash'], password):
            return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
        
        # Set session
        session['user_id'] = user['id']
        session['user_name'] = user['name']
        session['user_email'] = user['email']
        session['is_admin'] = user['is_admin']
        session.permanent = True
        
        return jsonify({
            'success': True,
            'message': f'Welcome back, {user["name"]}!',
            'user': {
                'id': user['id'],
                'name': user['name'],
                'email': user['email'],
                'phone': user['phone'],
                'is_admin': user['is_admin']
            }
        })
        
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'success': False, 'message': 'Server error. Please try again.'}), 500
@auth_bp.route('/logout', methods=['POST'])
def logout():
    """User logout endpoint."""
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})
@auth_bp.route('/profile', methods=['GET'])
def get_profile():
    """Get current user profile."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated', 'logged_in': False}), 401
    
    user = execute_query(
        'SELECT id, name, email, phone, is_admin, created_at FROM users WHERE id = %s',
        (session['user_id'],), fetch_one=True
    )
    
    if not user:
        session.clear()
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    # Convert datetime to string
    if user.get('created_at'):
        user['created_at'] = str(user['created_at'])
    
    return jsonify({'success': True, 'user': user, 'logged_in': True})
@auth_bp.route('/profile', methods=['PUT'])
def update_profile():
    """Update user profile."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    data = request.get_json()
    name = data.get('name', '').strip()
    phone = data.get('phone', '').strip()
    
    if not name:
        return jsonify({'success': False, 'message': 'Name is required'}), 400
    
    execute_query(
        'UPDATE users SET name = %s, phone = %s WHERE id = %s',
        (name, phone, session['user_id'])
    )
    
    session['user_name'] = name
    return jsonify({'success': True, 'message': 'Profile updated successfully!'})
@auth_bp.route('/change-password', methods=['POST'])
def change_password():
    """Change user password."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    data = request.get_json()
    current_password = data.get('current_password', '')
    new_password = data.get('new_password', '')
    
    if len(new_password) < 6:
        return jsonify({'success': False, 'message': 'New password must be at least 6 characters'}), 400
    
    user = execute_query(
        'SELECT password_hash FROM users WHERE id = %s',
        (session['user_id'],), fetch_one=True
    )
    
    if not user or not check_password_hash(user['password_hash'], current_password):
        return jsonify({'success': False, 'message': 'Current password is incorrect'}), 401
    
    new_hash = generate_password_hash(new_password, method='pbkdf2:sha256', salt_length=16)
    execute_query(
        'UPDATE users SET password_hash = %s WHERE id = %s',
        (new_hash, session['user_id'])
    )
    
    return jsonify({'success': True, 'message': 'Password changed successfully!'})
@auth_bp.route('/check', methods=['GET'])
def check_auth():
    """Check if user is authenticated."""
    if 'user_id' in session:
        return jsonify({
            'logged_in': True,
            'user': {
                'id': session['user_id'],
                'name': session['user_name'],
                'email': session['user_email'],
                'is_admin': session.get('is_admin', False)
            }
        })
    return jsonify({'logged_in': False})
