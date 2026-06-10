from app import db
from datetime import datetime
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class Expense(db.Model):
    __tablename__ = 'expenses'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    group_id = db.Column(db.String(36), db.ForeignKey('groups.id'), nullable=False)
    payer_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    amount_cents = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(50), nullable=False, default='General')
    receipt_url = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    group = db.relationship('Group', back_populates='expenses')
    payer = db.relationship('User')
    splits = db.relationship('ExpenseSplit', back_populates='expense', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'payer_id': self.payer_id,
            'amount_cents': self.amount_cents,
            'description': self.description,
            'category': self.category,
            'receipt_url': self.receipt_url,
            'created_at': self.created_at.isoformat(),
            'splits': [s.to_dict() for s in self.splits]
        }

class ExpenseSplit(db.Model):
    __tablename__ = 'expense_splits'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    expense_id = db.Column(db.String(36), db.ForeignKey('expenses.id'), nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    split_type = db.Column(db.String(20), nullable=False, default='EQUALLY') # EQUALLY, EXACT, PERCENT, SHARES
    split_value = db.Column(db.Float, nullable=True) # The number for exact/percent/shares

    # Relationships
    expense = db.relationship('Expense', back_populates='splits')
    user = db.relationship('User')

    def to_dict(self):
        return {
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else None,
            'split_type': self.split_type,
            'split_value': self.split_value
        }
