from datetime import datetime
import re

def validate_transaction(data):
    """Validate transaction data"""
    required_fields = ['type', 'amount', 'description', 'category']
    
    for field in required_fields:
        if field not in data:
            return False, f'{field} is required'
    
    if data['type'] not in ['income', 'expense']:
        return False, 'Type must be either "income" or "expense"'
    
    try:
        amount = float(data['amount'])
        if amount <= 0:
            return False, 'Amount must be positive'
    except (ValueError, TypeError):
        return False, 'Invalid amount format'
    
    if not data['description'] or len(data['description'].strip()) < 2:
        return False, 'Description must be at least 2 characters'
    
    return True, None

def validate_budget(data):
    """Validate budget data"""
    required_fields = ['category', 'limit']
    
    for field in required_fields:
        if field not in data:
            return False, f'{field} is required'
    
    try:
        limit = float(data['limit'])
        if limit <= 0:
            return False, 'Budget limit must be positive'
    except (ValueError, TypeError):
        return False, 'Invalid limit format'
    
    if data.get('period') and data['period'] not in ['weekly', 'monthly', 'yearly']:
        return False, 'Period must be weekly, monthly, or yearly'
    
    return True, None

def validate_goal(data):
    """Validate savings goal data"""
    required_fields = ['name', 'target_amount']
    
    for field in required_fields:
        if field not in data:
            return False, f'{field} is required'
    
    try:
        target = float(data['target_amount'])
        if target <= 0:
            return False, 'Target amount must be positive'
    except (ValueError, TypeError):
        return False, 'Invalid target amount format'
    
    if 'current_amount' in data:
        try:
            current = float(data['current_amount'])
            if current < 0:
                return False, 'Current amount must be non-negative'
        except (ValueError, TypeError):
            return False, 'Invalid current amount format'
    
    return True, None

def format_transaction(transaction):
    """Format transaction for API response"""
    formatted = transaction.copy()
    
    # Format dates
    if 'created_at' in formatted and hasattr(formatted['created_at'], 'isoformat'):
        formatted['created_at'] = formatted['created_at'].isoformat()
    
    if 'updated_at' in formatted and hasattr(formatted['updated_at'], 'isoformat'):
        formatted['updated_at'] = formatted['updated_at'].isoformat()
    
    # Format amount
    if 'amount' in formatted:
        formatted['amount'] = float(formatted['amount'])
    
    return formatted

def calculate_financial_summary(transactions, preferences=None):
    """Calculate financial summary from transactions"""
    if not transactions:
        return {
            'total_income': 0,
            'total_expense': 0,
            'net_savings': 0,
            'transaction_count': 0,
            'categories': {}
        }
    
    total_income = sum(t['amount'] for t in transactions if t['type'] == 'income')
    total_expense = sum(t['amount'] for t in transactions if t['type'] == 'expense')
    
    # Group by category
    categories = {}
    category_expenses = {}
    
    for t in transactions:
        if t['type'] == 'expense':
            cat = t['category']
            if cat not in category_expenses:
                category_expenses[cat] = 0
            category_expenses[cat] += t['amount']
    
    # Calculate category percentages
    for cat, amount in category_expenses.items():
        categories[cat] = {
            'amount': amount,
            'percentage': (amount / total_expense * 100) if total_expense > 0 else 0
        }
    
    # Calculate monthly averages
    if transactions:
        dates = [datetime.fromisoformat(t['date']) for t in transactions if 'date' in t]
        if dates:
            date_range = (max(dates) - min(dates)).days / 30.44
            if date_range > 0:
                avg_monthly_income = total_income / date_range
                avg_monthly_expense = total_expense / date_range
            else:
                avg_monthly_income = total_income
                avg_monthly_expense = total_expense
        else:
            avg_monthly_income = total_income
            avg_monthly_expense = total_expense
    else:
        avg_monthly_income = 0
        avg_monthly_expense = 0
    
    # Time value calculation
    hourly_wage = preferences.get('hourly_wage', 500) if preferences else 500
    hours_for_expenses = total_expense / hourly_wage if hourly_wage > 0 else 0
    
    return {
        'total_income': total_income,
        'total_expense': total_expense,
        'net_savings': total_income - total_expense,
        'avg_monthly_income': avg_monthly_income,
        'avg_monthly_expense': avg_monthly_expense,
        'avg_monthly_savings': avg_monthly_income - avg_monthly_expense,
        'transaction_count': len(transactions),
        'categories': categories,
        'time_value': {
            'hourly_wage': hourly_wage,
            'hours_for_expenses': hours_for_expenses,
            'workdays_lost': hours_for_expenses / 8
        }
    }

def generate_recommendations(transactions, budgets, goals):
    """Generate personalized financial recommendations"""
    recommendations = []
    
    if not transactions:
        recommendations.append({
            'type': 'info',
            'icon': 'fa-info-circle',
            'message': 'Add your first transaction to get personalized insights!'
        })
        return recommendations
    
    total_income = sum(t['amount'] for t in transactions if t['type'] == 'income')
    total_expense = sum(t['amount'] for t in transactions if t['type'] == 'expense')
    
    # Calculate savings rate
    savings_rate = ((total_income - total_expense) / total_income * 100) if total_income > 0 else 0
    
    if savings_rate < 10:
        recommendations.append({
            'type': 'warning',
            'icon': 'fa-exclamation-triangle',
            'message': 'Your savings rate is below 10%. Consider reducing discretionary spending.',
            'action': 'Review Expenses'
        })
    elif savings_rate > 20:
        recommendations.append({
            'type': 'success',
            'icon': 'fa-trophy',
            'message': 'Excellent savings rate! Consider investing your surplus.',
            'action': 'Explore Investments'
        })
    
    # Check budget utilization
    for budget in budgets:
        category = budget['category']
        spent = sum(t['amount'] for t in transactions 
                   if t['type'] == 'expense' and t['category'] == category)
        
        if spent > budget['limit']:
            recommendations.append({
                'type': 'danger',
                'icon': 'fa-exclamation-circle',
                'message': f'You\'ve exceeded your {category} budget by ₹{spent - budget["limit"]:.2f}.',
                'action': 'Adjust Budget'
            })
        elif spent > budget['limit'] * 0.8:
            recommendations.append({
                'type': 'warning',
                'icon': 'fa-clock',
                'message': f'You\'ve used {((spent/budget["limit"])*100):.1f}% of your {category} budget.',
                'action': 'View Details'
            })
    
    # Check goal progress
    for goal in goals:
        progress = (goal['current_amount'] / goal['target_amount']) * 100
        if progress < 30 and goal['current_amount'] < goal['target_amount'] * 0.1:
            recommendations.append({
                'type': 'info',
                'icon': 'fa-flag',
                'message': f'You\'re just starting on your "{goal["name"]}" goal. Consider increasing contributions.',
                'action': 'Add to Goal'
            })
        elif progress > 90:
            recommendations.append({
                'type': 'success',
                'icon': 'fa-check-circle',
                'message': f'You\'re almost there! Only ₹{goal["target_amount"] - goal["current_amount"]:.2f} left for "{goal["name"]}".',
                'action': 'Finish Goal'
            })
    
    # Category-specific recommendations
    category_expenses = {}
    for t in transactions:
        if t['type'] == 'expense':
            cat = t['category']
            if cat not in category_expenses:
                category_expenses[cat] = 0
            category_expenses[cat] += t['amount']
    
    if 'Food' in category_expenses and category_expenses['Food'] > total_income * 0.3:
        recommendations.append({
            'type': 'warning',
            'icon': 'fa-utensils',
            'message': 'Your food expenses are high. Consider meal planning and cooking at home.',
            'action': 'View Food Expenses'
        })
    
    if 'Website' in category_expenses and category_expenses['Website'] > 5000:
        recommendations.append({
            'type': 'info',
            'icon': 'fa-globe',
            'message': 'Your website costs are significant. Review if you need all subscriptions.',
            'action': 'Review Subscriptions'
        })
    
    return recommendations