from app import db
from datetime import datetime
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    group_id = db.Column(db.String(36), db.ForeignKey('groups.id'), nullable=False)
    from_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    to_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    amount_cents = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    group = db.relationship('Group', back_populates='payments')
    payer = db.relationship('User', foreign_keys=[from_id])
    payee = db.relationship('User', foreign_keys=[to_id])

    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'from_id': self.from_id,
            'to_id': self.to_id,
            'amount_cents': self.amount_cents,
            'created_at': self.created_at.isoformat()
        }
