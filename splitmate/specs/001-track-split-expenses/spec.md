# Spec: SplitMate Core Platform

## Overview
SplitMate is a modern expense-sharing platform that allows users to track debts, log complex expenses, and settle up with friends across multiple groups.

## Key Features (Implemented)
- **User Authentication:** Email registration, secure password hashing, and token-based email verification.
- **Advanced Splitting:** Support for Equal, Exact Amount, Percentage, and Share-based expense splits.
- **Global Netting:** Cross-group debt simplification to minimize total transfers.
- **Recurring Expenses:** Lazy-evaluation engine for automated monthly/custom interval bills.
- **Activity Feed:** Comprehensive audit log of all group and global events.
- **Receipt Management:** Image upload support and attachment viewing.
- **Spending Analytics:** Visual donut charts for category-based spending breakdown.

## Technical Stack
- **Backend:** Python 3, Flask
- **Frontend:** Tailwind CSS, Chart.js
- **Database:** SQLite (ORM via SQLAlchemy)
- **Security:** Werkzeug Hashing, itsdangerous tokens

## Implementation Summary
The application has successfully transitioned from a prototype to a full-featured MVP with a modern UI and robust backend logic.
