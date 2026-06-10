from app import db
from datetime import datetime, timedelta
import uuid
import json

def generate_uuid():
    return str(uuid.uuid4())

class RecurringExpense(db.Model):
    __tablename__ = 'recurring_expenses'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    group_id = db.Column(db.String(36), db.ForeignKey('groups.id'), nullable=False)
    payer_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    amount_cents = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(50), nullable=False, default='General')
    
    # Recurrence details
    interval_type = db.Column(db.String(20), nullable=False) # 'DAYS', 'MONTHS'
    interval_value = db.Column(db.Integer, nullable=False, default=1)
    next_run_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    last_run_date = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    
    # Store split details as JSON string for cloning
    splits_json = db.Column(db.Text, nullable=False)

    # Relationships
    group = db.relationship('Group')
    payer = db.relationship('User')

    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'description': self.description,
            'amount_cents': self.amount_cents,
            'interval_type': self.interval_type,
            'interval_value': self.interval_value,
            'next_run_date': self.next_run_date.isoformat(),
            'is_active': self.is_active
        }
