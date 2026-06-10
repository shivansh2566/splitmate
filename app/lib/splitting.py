from decimal import Decimal, ROUND_HALF_UP

def cents_to_decimal(cents: int) -> Decimal:
    """Convert integer cents to Decimal for precision calculations."""
    return Decimal(cents) / 100

def decimal_to_cents(amount: Decimal) -> int:
    """Convert Decimal amount back to integer cents, rounding half up."""
    return int(amount.quantize(Decimal('1'), rounding=ROUND_HALF_UP))

class SplittingEngine:
    """
    Core engine for calculating expense splits and settlements.
    Handles integer-based math (cents) to avoid floating point errors.
    """
    
    @staticmethod
    def validate_amount(amount_cents: int) -> bool:
        """Verify amount is a positive non-zero integer."""
        return isinstance(amount_cents, int) and amount_cents > 0

    @staticmethod
    def calculate_equal_split(total_cents: int, member_count: int) -> list[int]:
        """
        Split total_cents equally among members.
        Ensures the sum of parts equals the total by distributing remainder.
        """
        if member_count <= 0:
            return []
            
        base_share = total_cents // member_count
        remainder = total_cents % member_count
        
        shares = [base_share] * member_count
        
        # Distribute the remainder penny by penny to the first N members
        for i in range(remainder):
            shares[i] += 1
            
        return shares
    @staticmethod
    def calculate_balances(expenses: list[dict], payments: list[dict] = None) -> dict[str, int]:
        """
        Calculate net balances for each member.
        Input: 
            expenses: list of {
                'payer_id': str, 
                'amount_cents': int, 
                'splits': list of {'user_id': str, 'split_type': str, 'split_value': float}
            }
            payments: list of {'from_id': str, 'to_id': str, 'amount_cents': int}
        """
        balances = {}

        # Factor in expenses
        for expense in expenses:
            payer_id = expense['payer_id']
            total_amount = expense['amount_cents']
            splits = expense['splits']

            if not splits:
                continue

            shares = {} # user_id -> cents

            # Determine split mode from the first split
            mode = splits[0].get('split_type', 'EQUALLY')

            if mode == 'EQUALLY':
                member_ids = [s['user_id'] for s in splits]
                split_cents = SplittingEngine.calculate_equal_split(total_amount, len(member_ids))
                for i, uid in enumerate(member_ids):
                    shares[uid] = split_cents[i]

            elif mode == 'EXACT':
                for s in splits:
                    shares[s['user_id']] = int(s['split_value'] or 0)
                # Note: In a real app, we'd validate that sum(shares) == total_amount

            elif mode == 'PERCENT':
                for s in splits:
                    # (Total * Percent) / 100
                    shares[s['user_id']] = int(round((total_amount * (s['split_value'] or 0)) / 100.0))
                # Handle rounding remainder if needed, but for now simple round

            elif mode == 'SHARES':
                total_shares = sum(s['split_value'] or 0 for s in splits)
                if total_shares > 0:
                    base_amount = total_amount / total_shares
                    for s in splits:
                        shares[s['user_id']] = int(round(base_amount * (s['split_value'] or 0)))

            # Credit the payer
            balances[payer_id] = balances.get(payer_id, 0) + total_amount

            # Debit each member
            for uid, amt in shares.items():
                balances[uid] = balances.get(uid, 0) - amt

        # Factor in payments (settlements)
        if payments:
            for payment in payments:
                from_id = payment['from_id']
                to_id = payment['to_id']
                amount = payment['amount_cents']
                
                # Debtor pays creditor: 
                # Debtor's balance increases (less negative)
                # Creditor's balance decreases (less positive)
                balances[from_id] = balances.get(from_id, 0) + amount
                balances[to_id] = balances.get(to_id, 0) - amount
                
        return balances

    @staticmethod
    def suggest_settlements(balances: dict[str, int]) -> list[dict]:
        """
        Suggest intuitive settlement transactions.
        Prioritizes user clarity over absolute minimization.
        Input: dict of {member_id: net_balance_cents}
        Output: list of {'from_id': str, 'to_id': str, 'amount_cents': int}
        """
        # Filter out zero balances
        debtors = {m: b for m, b in balances.items() if b < 0}
        creditors = {m: b for m, b in balances.items() if b > 0}
        
        settlements = []
        
        # Simple greedy matching
        # Sort to make it somewhat deterministic/intuitive
        sorted_debtors = sorted(debtors.items(), key=lambda x: x[1]) # Most negative first
        sorted_creditors = sorted(creditors.items(), key=lambda x: x[1], reverse=True) # Most positive first
        
        d_idx, c_idx = 0, 0
        
        # Create copies of values to work with
        d_list = [[m, abs(b)] for m, b in sorted_debtors]
        c_list = [[m, b] for m, b in sorted_creditors]
        
        while d_idx < len(d_list) and c_idx < len(c_list):
            debtor_id, debt_amt = d_list[d_idx]
            creditor_id, credit_amt = c_list[c_idx]
            
            settle_amt = min(debt_amt, credit_amt)
            
            if settle_amt > 0:
                settlements.append({
                    'from_id': debtor_id,
                    'to_id': creditor_id,
                    'amount_cents': settle_amt
                })
                
            d_list[d_idx][1] -= settle_amt
            c_list[c_idx][1] -= settle_amt
            
            if d_list[d_idx][1] == 0:
                d_idx += 1
            if c_list[c_idx][1] == 0:
                c_idx += 1
                
        return settlements
