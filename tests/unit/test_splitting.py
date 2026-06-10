import pytest
from app.lib.splitting import SplittingEngine

def test_calculate_equal_split():
    # Split 100 cents among 3 people
    # Should be [34, 33, 33]
    shares = SplittingEngine.calculate_equal_split(100, 3)
    assert sum(shares) == 100
    assert shares == [34, 33, 33]

    # Split 10 cents among 4 people
    # Should be [3, 3, 2, 2]
    shares = SplittingEngine.calculate_equal_split(10, 4)
    assert sum(shares) == 10
    assert shares == [3, 3, 2, 2]

def test_calculate_balances():
    expenses = [
        {
            'payer_id': 'A',
            'amount_cents': 9000, # $90
            'members': ['A', 'B', 'C'] # $30 each
        },
        {
            'payer_id': 'B',
            'amount_cents': 3000, # $30
            'members': ['A', 'B', 'C'] # $10 each
        }
    ]
    balances = SplittingEngine.calculate_balances(expenses)
    
    # User A: Paid 90, Owed 30+10=40 -> Net +50
    # User B: Paid 30, Owed 30+10=40 -> Net -10
    # User C: Paid 0, Owed 30+10=40 -> Net -40
    assert balances['A'] == 5000
    assert balances['B'] == -1000
    assert balances['C'] == -4000
    assert sum(balances.values()) == 0

def test_suggest_settlements():
    balances = {
        'A': 5000,
        'B': -1000,
        'C': -4000
    }
    suggestions = SplittingEngine.suggest_settlements(balances)
    
    # Expected: B pays A 10.00, C pays A 40.00
    assert len(suggestions) == 2
    
    # Verify suggestions
    b_to_a = next(s for s in suggestions if s['from_id'] == 'B')
    assert b_to_a['to_id'] == 'A'
    assert b_to_a['amount_cents'] == 1000
    
    c_to_a = next(s for s in suggestions if s['from_id'] == 'C')
    assert c_to_a['to_id'] == 'A'
    assert c_to_a['amount_cents'] == 4000

def test_validate_amount():
    assert SplittingEngine.validate_amount(100) is True
    assert SplittingEngine.validate_amount(0) is False
    assert SplittingEngine.validate_amount(-50) is False
    assert SplittingEngine.validate_amount(10.5) is False
