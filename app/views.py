from flask import Blueprint, render_template, request, abort, session, redirect, url_for, flash
from app.services.group_service import GroupService
from app.services.user_service import UserService
from app.services.recurring_service import RecurringService
from functools import wraps

views_bp = Blueprint('views', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.")
            return redirect(url_for('auth.login_view'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user_id():
    """Fetch the authenticated user ID from the session."""
    return session.get('user_id')

@views_bp.route('/')
@login_required
def index():
    """Homepage: shows groups the user belongs to and global balances."""
    user_id = get_current_user_id()
    from app.models.core import Group, GroupMember
    from app.services.settlement_service import SettlementService
    
    from app.services.activity_service import ActivityService
    from app.lib.splitting import SplittingEngine
    
    groups = Group.query.join(GroupMember).filter(GroupMember.user_id == user_id).all()
    global_balances = SettlementService.get_user_global_balances(user_id)
    
    # Global Activity across all shared groups
    group_ids = [g.id for g in groups]
    all_activities = []
    for gid in group_ids:
        all_activities.extend(ActivityService.get_group_activity(gid, limit=10))
    all_activities.sort(key=lambda x: x.created_at, reverse=True)
    all_activities = all_activities[:15]
    
    return render_template('index.html', groups=groups, global_balances=global_balances, activities=all_activities)

@views_bp.route('/invitations/<token>')
def join_group_view(token):
    """Landing page for people clicking an invite link."""
    from app.models.invitation import Invitation
    invitation = Invitation.query.filter_by(token=token, status='PENDING').first()
    if not invitation:
        flash("This invitation is invalid or has already been used.")
        return redirect(url_for('views.index'))
    
    return render_template('groups/invite_view.html', group_name=invitation.group.name, token=token)

@views_bp.route('/recurring')
@login_required
def recurring_expenses_view():
    """Page for managing recurring expense templates."""
    user_id = get_current_user_id()
    from app.models.recurring import RecurringExpense
    from app.models.core import GroupMember
    
    # Find all recurring expenses in groups where I am a member
    recurring = RecurringExpense.query.join(GroupMember, RecurringExpense.group_id == GroupMember.group_id)\
        .filter(GroupMember.user_id == user_id, RecurringExpense.is_active == True).all()
    
    return render_template('groups/recurring_list.html', recurring=recurring)

@views_bp.route('/groups/create')
@login_required
def create_group_view():
    """Page for creating a new group."""
    return render_template('groups/create.html')

@views_bp.route('/groups/<group_id>/expenses/log')
@login_required
def log_expense_view(group_id):
    """Page for logging expenses in a specific group."""
    RecurringService.trigger_pending(group_id)
    group = GroupService.get_group_details(group_id)
    if not group:
        abort(404)
    from app.services.expense_service import ExpenseService
    expenses = ExpenseService.get_group_expenses(group_id)
    return render_template('expenses/log.html', group=group, expenses=expenses, members=group.members)

@views_bp.route('/groups/<group_id>/expenses/<expense_id>/edit')
@login_required
def edit_expense_view(group_id, expense_id):
    """Page for editing an existing expense."""
    group = GroupService.get_group_details(group_id)
    from app.models.expense import Expense
    expense = Expense.query.get(expense_id)
    
    if not group or not expense:
        abort(404)
        
    if expense.payer_id != get_current_user_id():
        flash("You can only edit expenses you paid for.")
        return redirect(url_for('views.log_expense_view', group_id=group_id))
        
    return render_template('expenses/edit.html', group=group, expense=expense, members=group.members)

@views_bp.route('/groups/<group_id>/settlements')
@login_required
def view_settlements(group_id):
    """Page for viewing balances and settlements in a specific group."""
    RecurringService.trigger_pending(group_id)
    group = GroupService.get_group_details(group_id)
    if not group:
        abort(404)
    
    from app.services.expense_service import ExpenseService
    from app.services.settlement_service import SettlementService
    from app.services.activity_service import ActivityService
    from app.lib.splitting import SplittingEngine
    
    expenses = ExpenseService.get_group_expenses(group_id)
    payments = SettlementService.get_group_payments(group_id)
    activities = ActivityService.get_group_activity(group_id, limit=20)
    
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
        
    balances_dict = SplittingEngine.calculate_balances(expense_data, payment_data)
    suggestions_raw = SplittingEngine.suggest_settlements(balances_dict)
    
    # Map IDs to names for the template
    user_names = {m.user_id: m.user.name for m in group.members}
    
    balances = []
    for m in group.members:
        balances.append({
            'user_id': m.user_id,
            'user_name': m.user.name,
            'balance_cents': balances_dict.get(m.user_id, 0)
        })

    suggestions = []
    for s in suggestions_raw:
        suggestions.append({
            'from_id': s['from_id'],
            'from_name': user_names.get(s['from_id'], "Unknown"),
            'to_id': s['to_id'],
            'to_name': user_names.get(s['to_id'], "Unknown"),
            'amount_cents': s['amount_cents']
        })

    return render_template('settlements/view.html', group=group, balances=balances, suggestions=suggestions, activities=activities)

@views_bp.route('/profile')
@login_required
def profile_view():
    """Page for managing user profile settings."""
    user_id = get_current_user_id()
    user = UserService.get_user_by_id(user_id)
    return render_template('users/profile.html', user=user)

@views_bp.route('/groups/<group_id>/analytics')
@login_required
def analytics_view(group_id):
    """Page for visual spending analytics."""
    group = GroupService.get_group_details(group_id)
    if not group:
        abort(404)
    from app.services.expense_service import ExpenseService
    expenses = ExpenseService.get_group_expenses(group_id)
    
    # Group by category for the chart
    cat_data = {}
    for e in expenses:
        cat = e.category or 'General'
        cat_data[cat] = cat_data.get(cat, 0) + (e.amount_cents / 100)
    
    return render_template('groups/analytics.html', group=group, cat_data=cat_data)
