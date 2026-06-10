from app import db
from datetime import datetime
import uuid
import json

def generate_uuid():
    return str(uuid.uuid4())

class Activity(db.Model):
    __tablename__ = 'activities'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    group_id = db.Column(db.String(36), db.ForeignKey('groups.id'), nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    action_type = db.Column(db.String(50), nullable=False) # e.g., 'EXPENSE_ADDED', 'PAYMENT_MADE', 'MEMBER_JOINED'
    description = db.Column(db.String(255), nullable=False)
    metadata_json = db.Column(db.Text, nullable=True) # Store extra details as JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    group = db.relationship('Group')
    user = db.relationship('User')

    @property
    def user_name(self):
        return self.user.name if self.user else 'Unknown'

    @property
    def group_name(self):
        return self.group.name if self.group else 'Unknown'

    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else 'Unknown',
            'action_type': self.action_type,
            'description': self.description,
            'metadata': json.loads(self.metadata_json) if self.metadata_json else {},
            'created_at': self.created_at.isoformat()
        }
