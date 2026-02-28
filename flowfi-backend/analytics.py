from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from auth_middleware import token_required, get_current_uid
from firebase_config import firebase_manager
from utils.helpers import calculate_financial_summary, generate_recommendations
from dateutil.relativedelta import relativedelta

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/summary', methods=['GET'])
@token_required
def get_summary():
    """Get financial summary for current user"""
    uid = get_current_uid()
    
    # Get user preferences
    user_doc = firebase_manager.db.collection('users').document(uid).get()
    user_data = user_doc.to_dict() if user_doc.exists else {}
    preferences = user_data.get('preferences', {})
    
    # Get all transactions
    transactions_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('transactions')
    docs = transactions_ref.stream()
    
    transactions = []
    for doc in docs:
        transaction = doc.to_dict()
        transaction['id'] = doc.id
        transactions.append(transaction)
    
    # Calculate summary
    summary = calculate_financial_summary(transactions, preferences)
    
    return jsonify(summary), 200

@analytics_bp.route('/trends', methods=['GET'])
@token_required
def get_trends():
    """Get spending/income trends over time"""
    uid = get_current_uid()
    period = request.args.get('period', 'month')  # week, month, year
    
    # Calculate date range
    end_date = datetime.now()
    if period == 'week':
        start_date = end_date - timedelta(days=7)
        group_by = 'day'
    elif period == 'month':
        start_date = end_date - timedelta(days=30)
        group_by = 'day'
    elif period == 'year':
        start_date = end_date - timedelta(days=365)
        group_by = 'month'
    else:
        return jsonify({'error': 'Invalid period'}), 400
    
    # Get transactions in date range
    transactions_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('transactions')\
        .where('date', '>=', start_date.isoformat())\
        .where('date', '<=', end_date.isoformat())
    
    docs = transactions_ref.stream()
    
    # Group by date
    trends = {}
    for doc in docs:
        transaction = doc.to_dict()
        date = datetime.fromisoformat(transaction['date'])
        
        if group_by == 'day':
            key = date.strftime('%Y-%m-%d')
        else:
            key = date.strftime('%Y-%m')
        
        if key not in trends:
            trends[key] = {'income': 0, 'expense': 0}
        
        trends[key][transaction['type']] += transaction['amount']
    
    # Sort by date
    sorted_trends = dict(sorted(trends.items()))
    
    return jsonify({
        'period': period,
        'group_by': group_by,
        'data': sorted_trends
    }), 200

@analytics_bp.route('/categories', methods=['GET'])
@token_required
def get_category_analysis():
    """Get expense breakdown by category"""
    uid = get_current_uid()
    
    transactions_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('transactions')\
        .where('type', '==', 'expense')
    
    docs = transactions_ref.stream()
    
    categories = {}
    total_expense = 0
    
    for doc in docs:
        transaction = doc.to_dict()
        category = transaction['category']
        amount = transaction['amount']
        
        if category not in categories:
            categories[category] = 0
        
        categories[category] += amount
        total_expense += amount
    
    # Calculate percentages
    category_data = []
    for category, amount in categories.items():
        percentage = (amount / total_expense) * 100 if total_expense > 0 else 0
        category_data.append({
            'category': category,
            'amount': amount,
            'percentage': percentage
        })
    
    # Sort by amount (highest first)
    category_data.sort(key=lambda x: x['amount'], reverse=True)
    
    return jsonify({
        'total_expense': total_expense,
        'categories': category_data
    }), 200

@analytics_bp.route('/projections', methods=['GET'])
@token_required
def get_projections():
    """Get financial projections"""
    uid = get_current_uid()
    
    # Get user preferences
    user_doc = firebase_manager.db.collection('users').document(uid).get()
    user_data = user_doc.to_dict() if user_doc.exists else {}
    preferences = user_data.get('preferences', {})
    hourly_wage = preferences.get('hourly_wage', 500)
    
    # Get all transactions
    transactions_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('transactions')
    docs = transactions_ref.stream()
    
    transactions = []
    for doc in docs:
        transaction = doc.to_dict()
        transaction['id'] = doc.id
        transactions.append(transaction)
    
    if not transactions:
        return jsonify({
            'message': 'No transactions available for projections'
        }), 200
    
    # Calculate averages
    total_income = sum(t['amount'] for t in transactions if t['type'] == 'income')
    total_expense = sum(t['amount'] for t in transactions if t['type'] == 'expense')
    
    # Estimate monthly averages based on oldest transaction
    dates = [datetime.fromisoformat(t['date']) for t in transactions]
    oldest_date = min(dates)
    months_diff = max(1, (datetime.now() - oldest_date).days / 30.44)
    
    avg_monthly_income = total_income / months_diff
    avg_monthly_expense = total_expense / months_diff
    avg_monthly_savings = avg_monthly_income - avg_monthly_expense
    
    # Annual projections
    annual_income = avg_monthly_income * 12
    annual_expense = avg_monthly_expense * 12
    annual_savings = annual_income - annual_expense
    
    # Time value projections
    hours_worked_for_expenses = annual_expense / hourly_wage
    workdays_lost = hours_worked_for_expenses / 8
    
    return jsonify({
        'monthly_averages': {
            'income': avg_monthly_income,
            'expense': avg_monthly_expense,
            'savings': avg_monthly_savings
        },
        'annual_projections': {
            'income': annual_income,
            'expense': annual_expense,
            'savings': annual_savings
        },
        'time_value': {
            'hourly_wage': hourly_wage,
            'hours_for_expenses': hours_worked_for_expenses,
            'workdays_lost': workdays_lost
        },
        'savings_rate': (avg_monthly_savings / avg_monthly_income * 100) if avg_monthly_income > 0 else 0
    }), 200

@analytics_bp.route('/recommendations', methods=['GET'])
@token_required
def get_recommendations():
    """Get AI-powered recommendations"""
    uid = get_current_uid()
    
    # Get all transactions
    transactions_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('transactions')
    docs = transactions_ref.stream()
    
    transactions = []
    for doc in docs:
        transaction = doc.to_dict()
        transaction['id'] = doc.id
        transactions.append(transaction)
    
    # Get budgets
    budgets_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('budgets')
    budget_docs = budgets_ref.stream()
    
    budgets = []
    for doc in budget_docs:
        budget = doc.to_dict()
        budget['id'] = doc.id
        budgets.append(budget)
    
    # Get goals
    goals_ref = firebase_manager.db.collection('users').document(uid)\
        .collection('goals')
    goal_docs = goals_ref.stream()
    
    goals = []
    for doc in goal_docs:
        goal = doc.to_dict()
        goal['id'] = doc.id
        goals.append(goal)
    
    # Generate recommendations
    recommendations = generate_recommendations(transactions, budgets, goals)
    
    return jsonify(recommendations), 200