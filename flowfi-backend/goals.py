from flask import Blueprint, request, jsonify
from datetime import datetime
from auth_middleware import token_required, get_current_uid
from firebase_config import firebase_manager
from utils.helpers import validate_goal

goals_bp = Blueprint('goals', __name__)

@goals_bp.route('', methods=['GET'])
@token_required
def get_goals():
    """Get all goals for current user"""
    uid = get_current_uid()
    
    goals_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('goals')
    
    goals = []
    docs = goals_ref.stream()
    
    for doc in docs:
        goal = doc.to_dict()
        goal['id'] = doc.id
        goals.append(goal)
    
    return jsonify(goals), 200

@goals_bp.route('', methods=['POST'])
@token_required
def create_goal():
    """Create a new savings goal"""
    uid = get_current_uid()
    data = request.get_json()
    
    # Validate goal data
    is_valid, error = validate_goal(data)
    if not is_valid:
        return jsonify({'error': error}), 400
    
    # Create goal
    goal = {
        'name': data['name'],
        'target_amount': float(data['target_amount']),
        'current_amount': float(data.get('current_amount', 0)),
        'deadline': data.get('deadline'),
        'created_at': firestore.SERVER_TIMESTAMP,
        'updated_at': firestore.SERVER_TIMESTAMP
    }
    
    doc_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('goals').document()
    doc_ref.set(goal)
    
    goal['id'] = doc_ref.id
    goal['progress'] = (goal['current_amount'] / goal['target_amount']) * 100
    
    return jsonify({
        'message': 'Goal created successfully',
        'goal': goal
    }), 201

@goals_bp.route('/<goal_id>/contribute', methods=['POST'])
@token_required
def contribute_to_goal(goal_id):
    """Add contribution to a goal"""
    uid = get_current_uid()
    data = request.get_json()
    
    if 'amount' not in data:
        return jsonify({'error': 'Amount is required'}), 400
    
    try:
        amount = float(data['amount'])
        if amount <= 0:
            return jsonify({'error': 'Amount must be positive'}), 400
    except ValueError:
        return jsonify({'error': 'Invalid amount'}), 400
    
    doc_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('goals').document(goal_id)
    doc = doc_ref.get()
    
    if not doc.exists:
        return jsonify({'error': 'Goal not found'}), 404
    
    goal = doc.to_dict()
    new_amount = min(goal['current_amount'] + amount, goal['target_amount'])
    
    doc_ref.update({
        'current_amount': new_amount,
        'updated_at': firestore.SERVER_TIMESTAMP
    })
    
    progress = (new_amount / goal['target_amount']) * 100
    
    return jsonify({
        'message': 'Contribution added successfully',
        'current_amount': new_amount,
        'target_amount': goal['target_amount'],
        'progress': progress
    }), 200

@goals_bp.route('/<goal_id>', methods=['DELETE'])
@token_required
def delete_goal(goal_id):
    """Delete a goal"""
    uid = get_current_uid()
    
    doc_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('goals').document(goal_id)
    doc = doc_ref.get()
    
    if not doc.exists:
        return jsonify({'error': 'Goal not found'}), 404
    
    doc_ref.delete()
    
    return jsonify({'message': 'Goal deleted successfully'}), 200