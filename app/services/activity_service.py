from app import db
from app.models.activity import Activity
import json

class ActivityService:
    @staticmethod
    def log_activity(group_id: str, user_id: str, action_type: str, description: str, metadata: dict = None) -> Activity:
        """Create a new activity log entry."""
        activity = Activity(
            group_id=group_id,
            user_id=user_id,
            action_type=action_type,
            description=description,
            metadata_json=json.dumps(metadata) if metadata else None
        )
        db.session.add(activity)
        db.session.commit()
        return activity

    @staticmethod
    def get_group_activity(group_id: str, limit: int = 50) -> list[Activity]:
        """Fetch chronological activity for a group."""
        return Activity.query.filter_by(group_id=group_id)\
            .order_by(Activity.created_at.desc())\
            .limit(limit).all()
