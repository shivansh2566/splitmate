from flask import Blueprint, request, jsonify, abort, session, redirect, url_for
from app.services.group_service import GroupService
from app.services.invitation_service import InvitationService
from app.services.user_service import UserService
from app.services.activity_service import ActivityService

groups_bp = Blueprint('groups', __name__)

def get_current_user_id():
    """Fetch the authenticated user ID from the session."""
    return session.get('user_id')

@groups_bp.route('', methods=['POST'])
def create_group():
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form
        
    if not data or 'name' not in data:
        abort(400, description="Group name is required")
    
    user_id = get_current_user_id()
    group = GroupService.create_group(
        name=data['name'],
        base_currency=data.get('base_currency', 'USD'),
        owner_id=user_id
    )
    
    if request.is_json:
        return jsonify(group.to_dict()), 201
    
    return redirect(url_for('views.index'))

@groups_bp.route('/<group_id>', methods=['GET'])
def get_group(group_id):
    group = GroupService.get_group_details(group_id)
    if not group:
        abort(404)
        
    return jsonify(group.to_dict()), 200

@groups_bp.route('/<group_id>/invitations', methods=['POST'])
def invite_user(group_id):
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form

    if not data or 'email' not in data:
        abort(400, description="Invitee email is required")
        
    user_id = get_current_user_id()
    
    try:
        invitation = InvitationService.create_invitation(
            group_id=group_id,
            inviter_id=user_id,
            invitee_email=data['email']
        )
        if request.is_json:
            return jsonify(invitation.to_dict()), 202
        
        return redirect(url_for('views.view_settlements', group_id=group_id))
    except ValueError as e:
        abort(400, description=str(e))

@groups_bp.route('/invitations/<token>/accept', methods=['POST'])
def accept_invitation(token):
    try:
        # In a real app, we might want to ensure the accepting user
        # is the one logged in, or create a new user.
        # For MVP, we'll allow anonymous acceptance (creates user from email)
        group_id = InvitationService.accept_invitation(token)
        if request.is_json or request.form.get('api'):
             return jsonify({"group_id": group_id, "status": "accepted"}), 200
        
        return redirect(url_for('views.view_settlements', group_id=group_id))
    except ValueError as e:
        abort(400, description=str(e))

@groups_bp.route('/<group_id>/activity', methods=['GET'])
def get_activity(group_id):
    user_id = get_current_user_id()
    if not GroupService.is_member(group_id, user_id):
        abort(403)
        
    activities = ActivityService.get_group_activity(group_id)
    return jsonify([a.to_dict() for a in activities]), 200
