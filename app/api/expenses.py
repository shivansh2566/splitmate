from flask import Blueprint, request, jsonify, abort, current_app, session
from app.services.expense_service import ExpenseService
from app.services.group_service import GroupService
from app.services.recurring_service import RecurringService
from app.lib.storage import StorageService
import os

expenses_bp = Blueprint('expenses', __name__)

def get_current_user_id():
    """Fetch the authenticated user ID from the session."""
    return session.get('user_id')

@expenses_bp.route('/<group_id>', methods=['POST'])
def log_expense(group_id):
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form

    if not data or 'amount_cents' not in data or 'description' not in data:
        abort(400, description="Amount and description are required")
        
    user_id = get_current_user_id()
    
    # Check membership
    if not GroupService.is_member(group_id, user_id):
        abort(403, description="Only group members can log expenses")
        
    # Handle splits
    splits_data = None
    if 'splits' in data:
        if isinstance(data['splits'], str):
            import json
            splits_data = json.loads(data['splits'])
        else:
            splits_data = data['splits']
    else:
        involved_user_ids = data.get('involved_user_ids')
        if involved_user_ids:
            if isinstance(involved_user_ids, str):
                involved_user_ids = [uid.strip() for uid in involved_user_ids.split(',') if uid.strip()]
            splits_data = [{'user_id': uid, 'split_type': 'EQUALLY'} for uid in involved_user_ids]

    # Handle receipt upload
    receipt_url = None
    if 'receipt' in request.files:
        file = request.files['receipt']
        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'receipts')
        receipt_url = StorageService.save_receipt(file, upload_folder)

    try:
        expense = ExpenseService.log_expense(
            group_id=group_id,
            payer_id=user_id,
            amount_cents=int(data['amount_cents']),
            description=data['description'],
            category=data.get('category', 'General'),
            receipt_url=receipt_url,
            splits_data=splits_data
        )

        # New: Optionally make this recurring
        if data.get('make_recurring') == 'true' or data.get('make_recurring') is True:
            RecurringService.create_recurring(
                group_id=group_id,
                payer_id=user_id,
                amount_cents=int(data['amount_cents']),
                description=data['description'],
                interval_type=data.get('interval_type', 'MONTHS'),
                interval_value=int(data.get('interval_value', 1)),
                splits_data=splits_data,
                category=data.get('category', 'General')
            )

        if request.is_json:
            return jsonify(expense.to_dict()), 201
        from flask import redirect, url_for
        return redirect(url_for('views.log_expense_view', group_id=group_id))
    except ValueError as e:
        abort(400, description=str(e))
    except (TypeError, ValueError):
        abort(400, description="Invalid amount")

@expenses_bp.route('/edit/<expense_id>', methods=['POST'])
def edit_expense(expense_id):
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form

    user_id = get_current_user_id()
    
    # Handle splits
    splits_data = None
    if 'splits' in data:
        if isinstance(data['splits'], str):
            import json
            splits_data = json.loads(data['splits'])
        else:
            splits_data = data['splits']
    
    # Handle receipt upload
    receipt_url = None
    if 'receipt' in request.files:
        file = request.files['receipt']
        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'receipts')
        receipt_url = StorageService.save_receipt(file, upload_folder)

    try:
        expense = ExpenseService.edit_expense(
            expense_id=expense_id,
            user_id=user_id,
            data=data,
            splits_data=splits_data,
            receipt_url=receipt_url
        )
        if request.is_json:
            return jsonify(expense.to_dict()), 200
        from flask import redirect, url_for
        return redirect(url_for('views.log_expense_view', group_id=expense.group_id))
    except ValueError as e:
        abort(400, description=str(e))

@expenses_bp.route('/<group_id>', methods=['GET'])
def get_expenses(group_id):
    user_id = get_current_user_id()
    
    # Check membership
    if not GroupService.is_member(group_id, user_id):
        abort(403, description="Only group members can view expenses")
        
    expenses = ExpenseService.get_group_expenses(group_id)
    return jsonify([e.to_dict() for e in expenses]), 200

@expenses_bp.route('/<group_id>/analytics', methods=['GET'])
def get_analytics(group_id):
    user_id = get_current_user_id()
    
    # Check membership
    if not GroupService.is_member(group_id, user_id):
        abort(403, description="Only group members can view analytics")
        
    expenses = ExpenseService.get_group_expenses(group_id)
    
    analytics = {}
    for e in expenses:
        category = e.category or 'General'
        analytics[category] = analytics.get(category, 0) + e.amount_cents
        
    # Format for response
    result = [
        {'category': cat, 'total_cents': total}
        for cat, total in analytics.items()
    ]
    
    return jsonify(result), 200

@expenses_bp.route('/<group_id>/recurring', methods=['POST'])
def create_recurring_expense(group_id):
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form

    if not data or 'amount_cents' not in data or 'description' not in data or 'interval_type' not in data:
        abort(400, description="Amount, description, and interval_type are required")
        
    user_id = get_current_user_id()
    if not GroupService.is_member(group_id, user_id):
        abort(403)

    # Handle splits
    splits_data = None
    if 'splits' in data:
        if isinstance(data['splits'], str):
            import json
            splits_data = json.loads(data['splits'])
        else:
            splits_data = data['splits']
    
    try:
        recurring = RecurringService.create_recurring(
            group_id=group_id,
            payer_id=user_id,
            amount_cents=int(data['amount_cents']),
            description=data['description'],
            interval_type=data['interval_type'],
            interval_value=int(data.get('interval_value', 1)),
            splits_data=splits_data,
            category=data.get('category', 'General')
        )
        return jsonify(recurring.to_dict()), 201
    except ValueError as e:
        abort(400, description=str(e))
