from app import db
from app.models.recurring import RecurringExpense
from app.services.expense_service import ExpenseService
from datetime import datetime, timedelta
import json

import calendar

def add_months(sourcedate, months):
    month = sourcedate.month - 1 + months
    year = sourcedate.year + month // 12
    month = month % 12 + 1
    day = min(sourcedate.day, calendar.monthrange(year, month)[1])
    return sourcedate.replace(year=year, month=month, day=day)

class RecurringService:
    @staticmethod
    def create_recurring(group_id: str, payer_id: str, amount_cents: int, description: str, interval_type: str, interval_value: int, splits_data: list[dict], category: str = 'General') -> RecurringExpense:
        """Create a new recurring expense template."""
        # Calculate the FIRST run date (which is the next interval from now)
        now = datetime.utcnow()
        if interval_type == 'DAYS':
            next_run = now + timedelta(days=interval_value)
        else: # MONTHS
            next_run = add_months(now, interval_value)

        recurring = RecurringExpense(
            group_id=group_id,
            payer_id=payer_id,
            amount_cents=amount_cents,
            description=description,
            category=category,
            interval_type=interval_type,
            interval_value=interval_value,
            splits_json=json.dumps(splits_data),
            next_run_date=next_run
        )
        db.session.add(recurring)
        db.session.commit()
        return recurring

    @staticmethod
    def trigger_pending(group_id: str):
        """
        Lazy evaluation: check for due recurring expenses and trigger them.
        """
        now = datetime.utcnow()
        pending = RecurringExpense.query.filter(
            RecurringExpense.group_id == group_id,
            RecurringExpense.is_active == True,
            RecurringExpense.next_run_date <= now
        ).all()

        for rec in pending:
            # 1. Log the actual expense
            ExpenseService.log_expense(
                group_id=rec.group_id,
                payer_id=rec.payer_id,
                amount_cents=rec.amount_cents,
                description=f"{rec.description} (Recurring)",
                category=rec.category,
                splits_data=json.loads(rec.splits_json)
            )

            # 2. Update next run date accurately
            rec.last_run_date = now
            if rec.interval_type == 'DAYS':
                rec.next_run_date += timedelta(days=rec.interval_value)
            elif rec.interval_type == 'MONTHS':
                rec.next_run_date = add_months(rec.next_run_date, rec.interval_value)
            
            db.session.commit()
