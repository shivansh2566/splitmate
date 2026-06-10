from app import db
from app.models.expense import Expense, ExpenseSplit
from app.models.core import Group

class ExpenseService:
    @staticmethod
    def log_expense(group_id: str, payer_id: str, amount_cents: int, description: str, category: str = 'General', receipt_url: str = None, splits_data: list[dict] = None) -> Expense:
        """
        Record a new expense in a group.
        splits_data: list of {'user_id': str, 'split_type': str, 'split_value': float}
        """
        if amount_cents <= 0:
            raise ValueError("Amount must be greater than zero")
            
        expense = Expense(
            group_id=group_id,
            payer_id=payer_id,
            amount_cents=amount_cents,
            description=description,
            category=category or 'General',
            receipt_url=receipt_url
        )
        db.session.add(expense)
        db.session.flush() # Get expense ID

        # Create splits
        if not splits_data:
            # Default to equal split among all members
            from app.models.core import GroupMember
            members = GroupMember.query.filter_by(group_id=group_id).all()
            splits_data = [{'user_id': m.user_id, 'split_type': 'EQUALLY', 'split_value': None} for m in members]

        if not splits_data:
            raise ValueError("At least one user must be involved in the expense")

        for s in splits_data:
            split = ExpenseSplit(
                expense_id=expense.id, 
                user_id=s['user_id'],
                split_type=s.get('split_type', 'EQUALLY'),
                split_value=s.get('split_value')
            )
            db.session.add(split)

        db.session.commit()

        from app.services.activity_service import ActivityService
        ActivityService.log_activity(
            group_id=group_id,
            user_id=payer_id,
            action_type='EXPENSE_ADDED',
            description=f"added '{description}'",
            metadata={'amount_cents': amount_cents, 'expense_id': expense.id, 'category': category}
        )

        return expense

    @staticmethod
    def get_group_expenses(group_id: str) -> list[Expense]:
        """Fetch all expenses for a specific group."""
        return Expense.query.filter_by(group_id=group_id).order_by(Expense.created_at.desc()).all()

    @staticmethod
    def edit_expense(expense_id: str, user_id: str, data: dict, splits_data: list[dict], receipt_url: str = None) -> Expense:
        """
        Update an existing expense.
        Only the original payer can edit the expense.
        """
        expense = Expense.query.get(expense_id)
        if not expense:
            raise ValueError("Expense not found")
        
        if expense.payer_id != user_id:
            raise ValueError("Only the creator of the expense can edit it")

        if 'amount_cents' in data and int(data['amount_cents']) <= 0:
            raise ValueError("Amount must be greater than zero")

        # Update basic info
        if 'description' in data:
            expense.description = data['description']
        if 'amount_cents' in data:
            expense.amount_cents = int(data['amount_cents'])
        if 'category' in data:
            expense.category = data['category'] or 'General'
        if receipt_url:
            expense.receipt_url = receipt_url

        # Update splits: Delete old and insert new
        for split in expense.splits:
            db.session.delete(split)
        db.session.flush() # Ensure deletions are processed before insertions

        if not splits_data:
            # Default to equal split among all members if none specified
            from app.models.core import GroupMember
            members = GroupMember.query.filter_by(group_id=expense.group_id).all()
            splits_data = [{'user_id': m.user_id, 'split_type': 'EQUALLY', 'split_value': None} for m in members]

        for s in splits_data:
            new_split = ExpenseSplit(
                expense_id=expense.id, 
                user_id=s['user_id'],
                split_type=s.get('split_type', 'EQUALLY'),
                split_value=s.get('split_value')
            )
            db.session.add(new_split)

        db.session.commit()

        from app.services.activity_service import ActivityService
        ActivityService.log_activity(
            group_id=expense.group_id,
            user_id=user_id,
            action_type='EXPENSE_EDITED',
            description=f"edited the expense '{expense.description}'",
            metadata={'amount_cents': expense.amount_cents, 'expense_id': expense.id}
        )

        return expense
