from app import db
from app.models.core import Group, GroupMember, User

class GroupService:
    @staticmethod
    def create_group(name: str, base_currency: str, owner_id: str) -> Group:
        """Create a new group and add the creator as the owner."""
        group = Group(name=name, base_currency=base_currency)
        db.session.add(group)
        db.session.flush() # Get group ID

        membership = GroupMember(group_id=group.id, user_id=owner_id, role='OWNER')
        db.session.add(membership)
        db.session.commit()
        
        from app.services.activity_service import ActivityService
        ActivityService.log_activity(
            group_id=group.id,
            user_id=owner_id,
            action_type='GROUP_CREATED',
            description=f"created the group '{name}'"
        )
        
        return group

    @staticmethod
    def get_group_details(group_id: str) -> Group:
        """Fetch group details by ID."""
        return Group.query.get(group_id)

    @staticmethod
    def is_member(group_id: str, user_id: str) -> bool:
        """Check if a user is a member of a group."""
        return GroupMember.query.filter_by(group_id=group_id, user_id=user_id).first() is not None
