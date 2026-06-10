from app import db
from app.models.settlement import Payment

class SettlementService:
    @staticmethod
    def record_payment(group_id: str, from_id: str, to_id: str, amount_cents: int, description: str = None) -> Payment:
        """Record a payment from one member to another to settle debts."""
        if amount_cents <= 0:
            raise ValueError("Amount must be greater than zero")
            
        payment = Payment(
            group_id=group_id,
            from_id=from_id,
            to_id=to_id,
            amount_cents=amount_cents,
            description=description
        )
        db.session.add(payment)
        db.session.commit()

        from app.services.activity_service import ActivityService
        ActivityService.log_activity(
            group_id=group_id,
            user_id=from_id,
            action_type='PAYMENT_MADE',
            description=f"paid {payment.payee.name if payment.payee else 'someone'}",
            metadata={'amount_cents': amount_cents, 'payee_id': to_id}
        )

        return payment

    @staticmethod
    def get_group_payments(group_id: str) -> list[Payment]:
        """Fetch all payments recorded for a specific group."""
        return Payment.query.filter_by(group_id=group_id).order_by(Payment.created_at.desc()).all()

    @staticmethod
    def get_user_global_balances(user_id: str) -> dict:
        """
        Aggregate balances across all groups for a user.
        Returns: { friend_id: { 'friend_name': str, 'net_balance_cents': int, 'groups': [...] } }
        """
        from app.models.core import GroupMember
        from app.services.expense_service import ExpenseService
        from app.lib.splitting import SplittingEngine
        
        memberships = GroupMember.query.filter_by(user_id=user_id).all()
        global_balances = {} # friend_id -> data
        
        for m in memberships:
            group = m.group
            expenses = ExpenseService.get_group_expenses(group.id)
            payments = SettlementService.get_group_payments(group.id)
            
            # Prepare data for SplittingEngine
            expense_data = []
            for e in expenses:
                expense_data.append({
                    'payer_id': e.payer_id,
                    'amount_cents': e.amount_cents,
                    'splits': [s.to_dict() for s in e.splits]
                })
            
            payment_data = []
            for p in payments:
                payment_data.append({
                    'from_id': p.from_id,
                    'to_id': p.to_id,
                    'amount_cents': p.amount_cents
                })
                
            balances = SplittingEngine.calculate_balances(expense_data, payment_data)
            suggestions = SplittingEngine.suggest_settlements(balances)
            
            # Map IDs to names for this group
            user_names = {mem.user_id: mem.user.name for mem in group.members}

            for s in suggestions:
                friend_id = None
                amt = 0
                if s['from_id'] == user_id:
                    friend_id = s['to_id']
                    amt = -s['amount_cents'] # User owes friend
                elif s['to_id'] == user_id:
                    friend_id = s['from_id']
                    amt = s['amount_cents'] # Friend owes user
                else:
                    continue
                
                if friend_id not in global_balances:
                    global_balances[friend_id] = {
                        'friend_name': user_names.get(friend_id, "Unknown"),
                        'net_balance_cents': 0, 
                        'groups': []
                    }
                
                global_balances[friend_id]['net_balance_cents'] += amt
                global_balances[friend_id]['groups'].append({
                    'group_id': group.id,
                    'group_name': group.name,
                    'balance_cents': amt
                })
        
        return global_balances

    @staticmethod
    def settle_globally(from_id: str, to_id: str, amount_cents: int):
        """
        Handle a global payment of amount_cents from from_id to to_id.
        First clears groups where to_id owes from_id (netting), 
        then applies cash to groups where from_id owes to_id.
        """
        if amount_cents < 0:
            raise ValueError("Amount cannot be negative")

        global_balances = SettlementService.get_user_global_balances(from_id)
        if to_id not in global_balances:
            raise ValueError("No outstanding balance with this user")
            
        friend_data = global_balances[to_id]
        
        # 1. Clear out groups where Friend owes User (Netting)
        for g in friend_data['groups']:
            if g['balance_cents'] > 0: # Friend owes User
                SettlementService.record_payment(
                    group_id=g['group_id'],
                    from_id=to_id,
                    to_id=from_id,
                    amount_cents=g['balance_cents'],
                    description="Global Settlement (Netting)"
                )
        
        # 2. Apply the actual cash payment to groups where User owes Friend
        remaining_cash = amount_cents
        # Sort by largest debt first (most negative)
        debts = sorted([g for g in friend_data['groups'] if g['balance_cents'] < 0], 
                       key=lambda x: x['balance_cents'])
                       
        for d in debts:
            if remaining_cash <= 0:
                break
            
            debt_amt = abs(d['balance_cents'])
            payment_to_apply = min(remaining_cash, debt_amt)
            
            SettlementService.record_payment(
                group_id=d['group_id'],
                from_id=from_id,
                to_id=to_id,
                amount_cents=payment_to_apply,
                description="Global Settlement (Cash)"
            )
            remaining_cash -= payment_to_apply
            
        return True
