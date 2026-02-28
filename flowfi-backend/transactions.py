from flask import Blueprint, jsonify, request
from datetime import datetime
import uuid

transactions_bp = Blueprint('transactions', __name__)

# In-memory storage
transactions = []

@transactions_bp.route('', methods=['GET'])
def get_transactions():
    return jsonify({
        'transactions': transactions,
        'count': len(transactions)
    })

@transactions_bp.route('', methods=['POST'])
def create_transaction():
    data = request.get_json()
    
    transaction = {
        'id': str(uuid.uuid4()),
        'type': data.get('type', 'expense'),
        'amount': float(data.get('amount', 0)),
        'description': data.get('description', ''),
        'category': data.get('category', 'Other'),
        'date': data.get('date', datetime.now().isoformat())
    }
    
    transactions.append(transaction)
    return jsonify(transaction), 201