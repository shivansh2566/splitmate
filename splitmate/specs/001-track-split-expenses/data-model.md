# Updated Data Model

## User
- id: VARCHAR(36)
- email: VARCHAR(120)
- name: VARCHAR(100)
- password_hash: VARCHAR(128)
- is_verified: BOOLEAN
- created_at: DATETIME

## Group
- id: VARCHAR(36)
- name: VARCHAR(100)
- base_currency: VARCHAR(3)
- created_at: DATETIME

## GroupMember
- group_id: VARCHAR(36)
- user_id: VARCHAR(36)
- role: VARCHAR(20)
- joined_at: DATETIME

## Expense
- id: VARCHAR(36)
- group_id: VARCHAR(36)
- payer_id: VARCHAR(36)
- amount_cents: INTEGER
- description: VARCHAR(255)
- category: VARCHAR(50)
- receipt_url: VARCHAR(255)
- created_at: DATETIME

## ExpenseSplit
- id: VARCHAR(36)
- expense_id: VARCHAR(36)
- user_id: VARCHAR(36)
- split_type: VARCHAR(20)
- split_value: FLOAT

## Activity
- id: VARCHAR(36)
- group_id: VARCHAR(36)
- user_id: VARCHAR(36)
- action_type: VARCHAR(50)
- description: VARCHAR(255)
- metadata_json: TEXT
- created_at: DATETIME

## Payment
- id: VARCHAR(36)
- group_id: VARCHAR(36)
- from_id: VARCHAR(36)
- to_id: VARCHAR(36)
- amount_cents: INTEGER
- description: VARCHAR(255)
- created_at: DATETIME

## RecurringExpense
- id: VARCHAR(36)
- group_id: VARCHAR(36)
- payer_id: VARCHAR(36)
- amount_cents: INTEGER
- description: VARCHAR(255)
- category: VARCHAR(50)
- interval_type: VARCHAR(20)
- interval_value: INTEGER
- next_run_date: DATETIME
- last_run_date: DATETIME
- is_active: BOOLEAN
- splits_json: TEXT

