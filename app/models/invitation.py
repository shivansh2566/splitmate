from app import db
from datetime import datetime, timedelta
import uuid
import secrets

def generate_uuid():
    return str(uuid.uuid4())

def generate_token():
    return secrets.token_urlsafe(32)

class Invitation(db.Model):
    __tablename__ = 'invitations'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    group_id = db.Column(db.String(36), db.ForeignKey('groups.id'), nullable=False)
    inviter_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    invitee_email = db.Column(db.String(120), nullable=False)
    token = db.Column(db.String(64), unique=True, nullable=False, default=generate_token)
    status = db.Column(db.String(20), nullable=False, default='PENDING') # PENDING, ACCEPTED, REJECTED, EXPIRED
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, default=lambda: datetime.utcnow() + timedelta(days=7))

    # Relationships
    group = db.relationship('Group', back_populates='invitations')
    inviter = db.relationship('User')

    def is_expired(self):
        return datetime.utcnow() > self.expires_at

    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'inviter_id': self.inviter_id,
            'invitee_email': self.invitee_email,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'expires_at': self.expires_at.isoformat()
        }
