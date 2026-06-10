from app import db
from app.models.invitation import Invitation
from app.models.core import GroupMember, User
from app.services.user_service import UserService
from datetime import datetime

class InvitationService:
    @staticmethod
    def create_invitation(group_id: str, inviter_id: str, invitee_email: str) -> Invitation:
        """Create a new pending invitation for a group."""
        # Check if already a member
        user = User.query.filter_by(email=invitee_email).first()
        if user and GroupMember.query.filter_by(group_id=group_id, user_id=user.id).first():
            raise ValueError("User is already a member of this group")

        invitation = Invitation(
            group_id=group_id,
            inviter_id=inviter_id,
            invitee_email=invitee_email
        )
        db.session.add(invitation)
        db.session.commit()

        from app.services.activity_service import ActivityService
        ActivityService.log_activity(
            group_id=group_id,
            user_id=inviter_id,
            action_type='INVITATION_SENT',
            description=f"invited {invitee_email}",
            metadata={'invitee_email': invitee_email}
        )

        return invitation

    @staticmethod
    def accept_invitation(token: str, user_id: str = None) -> str:
        """Accept an invitation using its token."""
        invitation = Invitation.query.filter_by(token=token).first()
        
        if not invitation:
            raise ValueError("Invalid invitation token")
        
        if invitation.status != 'PENDING':
            raise ValueError(f"Invitation is already {invitation.status}")
            
        if invitation.is_expired():
            invitation.status = 'EXPIRED'
            db.session.commit()
            raise ValueError("Invitation has expired")

        # Create or link user
        if user_id:
            user = UserService.get_user_by_id(user_id)
        else:
            user = UserService.get_or_create_user(invitation.invitee_email)

        # Add to group
        membership = GroupMember(group_id=invitation.group_id, user_id=user.id, role='MEMBER')
        db.session.add(membership)
        
        invitation.status = 'ACCEPTED'
        db.session.commit()
        
        from app.services.activity_service import ActivityService
        ActivityService.log_activity(
            group_id=invitation.group_id,
            user_id=user.id,
            action_type='MEMBER_JOINED',
            description="joined the group"
        )

        return invitation.group_id
