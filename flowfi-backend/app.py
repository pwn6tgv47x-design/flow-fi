from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import uuid

app = Flask(__name__)
CORS(app)  # This allows your frontend to connect

# Store transactions in memory
transactions = [
    {
        'id': '1',
        'type': 'income',
        'amount': 45000,
        'description': 'Monthly salary',
        'category': 'Salary',
        'date': datetime.now().strftime('%Y-%m-%d')
    },
    {
        'id': '2',
        'type': 'expense',
        'amount': 2000,
        'description': 'Website builder',
        'category': 'Website',
        'date': datetime.now().strftime('%Y-%m-%d')
    }
]

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'message': 'API is running',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    return jsonify({
        'transactions': transactions,
        'count': len(transactions)
    })

@app.route('/api/transactions', methods=['POST'])
def create_transaction():
    data = request.json
    new_transaction = {
        'id': str(uuid.uuid4()),
        'type': data.get('type', 'expense'),
        'amount': float(data.get('amount', 0)),
        'description': data.get('description', ''),
        'category': data.get('category', 'Other'),
        'date': data.get('date', datetime.now().strftime('%Y-%m-%d'))
    }
    transactions.append(new_transaction)
    return jsonify(new_transaction), 201

@app.route('/api/transactions/<transaction_id>', methods=['DELETE'])
def delete_transaction(transaction_id):
    global transactions
    transactions = [t for t in transactions if t['id'] != transaction_id]
    return jsonify({'message': 'Deleted successfully'})

@app.route('/api/transactions/batch', methods=['DELETE'])
def delete_all():
    global transactions
    count = len(transactions)
    transactions = []
    return jsonify({'message': f'Deleted {count} transactions'})

if __name__ == '__main__':
    print("=" * 50)
    print("Simple Expense Tracker API")
    print("=" * 50)
    print("Server running at: http://127.0.0.1:5000")
    print("\nEndpoints:")
    print("  GET  /api/health")
    print("  GET  /api/transactions")
    print("  POST /api/transactions")
    print("  DELETE /api/transactions/<id>")
    print("  DELETE /api/transactions/batch")
    print("\nPress Ctrl+C to stop")
    print("=" * 50)
    app.run(debug=True, port=5000, host='127.0.0.1')