from functools import wraps
from flask import request, jsonify, g
from firebase_config import firebase_manager

def token_required(f):
    """Decorator to verify Firebase token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token from header
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        # Verify token
        decoded_token = firebase_manager.verify_token(token)
        if not decoded_token:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Get user from Firestore
        uid = decoded_token['uid']
        user = firebase_manager.get_user_by_uid(uid)
        
        if not user:
            # Create user profile if it doesn't exist
            email = decoded_token.get('email', '')
            user = firebase_manager.create_user_profile(uid, email)
        
        # Store user info in Flask's g object
        g.user = user
        g.uid = uid
        g.token_data = decoded_token
        
        return f(*args, **kwargs)
    
    return decorated

def get_current_user():
    """Get current authenticated user from Flask g object"""
    if hasattr(g, 'user'):
        return g.user
    return None

def get_current_uid():
    """Get current user UID from Flask g object"""
    if hasattr(g, 'uid'):
        return g.uid
    return None