from flask import Blueprint, jsonify, abort, request, session
from app.services.expense_service import ExpenseService
from app.services.group_service import GroupService
from app.services.settlement_service import SettlementService
from app.lib.splitting import SplittingEngine

settlements_bp = Blueprint('settlements', __name__)

def get_current_user_id():
    """Fetch the authenticated user ID from the session."""
    return session.get('user_id')

@settlements_bp.route('/<group_id>/balances', methods=['GET'])
def get_balances(group_id):
    user_id = get_current_user_id()
    if not GroupService.is_member(group_id, user_id):
        abort(403)
        
    group = GroupService.get_group_details(group_id)
    expenses = ExpenseService.get_group_expenses(group_id)
    payments = SettlementService.get_group_payments(group_id)
    
    # Prepare data for SplittingEngine
    expense_data = []
    for e in expenses:
        expense_data.append({
            'payer_id': e.payer_id,
            'amount_cents': e.amount_cents,
            'splits': [s.to_dict() for s in e.splits]
        })
    
    payment_data = []
    for p in payments:
        payment_data.append({
            'from_id': p.from_id,
            'to_id': p.to_id,
            'amount_cents': p.amount_cents
        })
        
    balances = SplittingEngine.calculate_balances(expense_data, payment_data)
    
    # Ensure all members are present in the output
    result = []
    for member in group.members:
        result.append({
            'user_id': member.user_id,
            'user_name': member.user.name,
            'balance_cents': balances.get(member.user_id, 0)
        })
        
    return jsonify(result), 200

@settlements_bp.route('/<group_id>/suggestions', methods=['GET'])
def get_settlement_suggestions(group_id):
    user_id = get_current_user_id()
    if not GroupService.is_member(group_id, user_id):
        abort(403)

    # Re-use balance calculation
    balances_resp, status = get_balances(group_id)
    if status != 200:
        return balances_resp, status
        
    balances_dict = {b['user_id']: b['balance_cents'] for b in balances_resp.get_json()}
    suggestions = SplittingEngine.suggest_settlements(balances_dict)
    
    return jsonify(suggestions), 200

@settlements_bp.route('/<group_id>/pay', methods=['POST'])
def record_payment(group_id):
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form
        
    if not data or 'to_id' not in data or 'amount_cents' not in data:
        abort(400, description="Recipient and amount are required")
        
    user_id = get_current_user_id()
    if not GroupService.is_member(group_id, user_id):
        abort(403)
        
    # Option B security check: only the person paying or receiving can mark this
    from_id = user_id # Default Payer to current user for most cases
    to_id = data['to_id']
    
    # If the user is trying to mark that SOMEONE ELSE paid them:
    # We need to allow it (Option B), so we check if the user is the recipient.
    # The 'to_id' in our suggestions is usually the creditor.
    
    # Logic: if current user is not the 'to_id', they must be the 'from_id'
    # For global settle, we might need more flexibility, but for group settle:
    authorized = (user_id == to_id) or (user_id == data.get('from_id', user_id))
    if not authorized:
        abort(403, description="Only the payer or payee can mark this as settled.")

    try:
        payment = SettlementService.record_payment(
            group_id=group_id,
            from_id=data.get('from_id', user_id),
            to_id=to_id,
            amount_cents=int(data['amount_cents']),
            description=data.get('description')
        )
        if request.is_json:
            return jsonify(payment.to_dict()), 201
        from flask import redirect, url_for
        return redirect(url_for('views.view_settlements', group_id=group_id))
    except ValueError as e:
        abort(400, description=str(e))
    except (TypeError, ValueError):
        abort(400, description="Invalid amount")
