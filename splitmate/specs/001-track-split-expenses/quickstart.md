# Quickstart: Validate Split Expenses

## Prerequisites
- Python 3.11+
- Virtual environment (`venv`)

## Setup
1. `python -m venv venv`
2. `source venv/bin/activate`  # Linux/macOS
3. `pip install -r requirements.txt`
4. `flask db upgrade`  # Initialize SQLite
5. `flask run`

## Validation Scenarios

### Scenario 1: Group Creation & Invitation
1. Create a group "Ski Trip" (USD).
2. Invite "friend@example.com".
3. Check `Invitation` table for pending status and token.
4. Call accept endpoint with token.
5. Verify "friend@example.com" is now in `GroupMember` list.

### Scenario 2: Expense Logging & Accuracy
1. Log expense: "Dinner", $90.00 (9000 cents), Paid by User A.
2. Log expense: "Gas", $30.00 (3000 cents), Paid by User B.
3. Call `/balances` endpoint.
4. **Verify**:
   - Total group spend: $120.00.
   - Per-person share (3 people assumed for this test): $40.00.
   - User A Net: +$50.00.
   - User B Net: -$10.00.
   - User C Net: -$40.00.
   - Total Sum: $50 - $10 - $40 = 0.

### Scenario 3: Settlement Suggestions
1. Request `/settlements` for the above scenario.
2. **Verify Suggestion**:
   - User B pays User A $10.00.
   - User C pays User A $40.00.
3. Confirm total transfers match net balances exactly.
