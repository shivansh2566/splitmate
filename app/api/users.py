from flask import Blueprint, request, jsonify, abort, session
from app.services.settlement_service import SettlementService
from app.services.user_service import UserService

users_bp = Blueprint('users', __name__)

def get_current_user_id():
    """Fetch the authenticated user ID from the session."""
    return session.get('user_id')

@users_bp.route('/me/balances', methods=['GET'])
def get_my_balances():
    user_id = get_current_user_id()
    balances = SettlementService.get_user_global_balances(user_id)
    return jsonify(balances), 200

@users_bp.route('/me/edit', methods=['POST'])
def edit_profile():
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form
        
    user_id = get_current_user_id()
    
    try:
        user, email_changed = UserService.update_user(user_id, data)
        
        # Sync session
        session['user_name'] = user.name
        
        if email_changed:
            from app.lib.security import generate_verification_token
            from app.services.email_service import EmailService
            token = generate_verification_token(user.email)
            EmailService.send_verification_email(user.email, token)
            
            if not request.is_json:
                flash("Email changed! Please verify your new email (check terminal). You've been logged out.")
                session.clear()
                return redirect(url_for('auth.login_view'))
            return jsonify({"status": "verification_required"}), 202
            
        if request.is_json:
            return jsonify({"status": "success", "user": user.to_dict()}), 200
        
        flash("Profile updated successfully.")
        return redirect(url_for('views.profile_view'))
        
    except ValueError as e:
        if request.is_json:
            abort(400, description=str(e))
        flash(str(e))
        return redirect(url_for('views.profile_view'))

@users_bp.route('/me/settle', methods=['POST'])
def settle_globally():
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form
        
    if not data or 'to_id' not in data or 'amount_cents' not in data:
        abort(400, description="Recipient and amount are required")
        
    user_id = get_current_user_id()
    
    try:
        SettlementService.settle_globally(
            from_id=user_id,
            to_id=data['to_id'],
            amount_cents=int(data['amount_cents'])
        )
        if request.is_json:
            return jsonify({"status": "success"}), 200
        from flask import redirect, url_for
        return redirect(url_for('views.index'))
    except ValueError as e:
        abort(400, description=str(e))
    except (TypeError, ValueError):
        abort(400, description="Invalid amount")
