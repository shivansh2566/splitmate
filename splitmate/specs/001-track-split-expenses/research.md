File: app/errors.py
import logging
from flask import jsonify

def setup_logging(app):
    """Configure basic logging for the application."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    app.logger.info("Logging initialized")

def register_error_handlers(app):
    """Register global error handlers for the Flask app."""
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'Bad R...
--------------------
File: app/views.py
from flask import Blueprint, render_template, request, abort, session, redirect, url_for, flash
from app.services.group_service import GroupService
from app.services.user_service import UserService
from app.services.recurring_service import RecurringService
from functools import wraps

views_bp = Blueprint('views', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page....
--------------------
File: app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os

db = SQLAlchemy()
migrate = Migrate()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, '..', 'splitmate.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-k...
--------------------
File: app/api/schemas.py
from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class UserCreateSchema(BaseModel):
    email: EmailStr
    name: str

class GroupCreateSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    base_currency: str = Field("USD", min_length=3, max_length=3)

class InvitationCreateSchema(BaseModel):
    email: EmailStr

class ExpenseCreateSchema(BaseModel):
    description: str = Field(..., min_length=1, max_length=255)
    amount_cents: int = Field...
--------------------
File: app/api/settlements.py
from flask import Blueprint, jsonify, abort, request, session
from app.services.expense_service import ExpenseService
from app.services.group_service import GroupService
from app.services.settlement_service import SettlementService
from app.lib.splitting import SplittingEngine

settlements_bp = Blueprint('settlements', __name__)

def get_current_user_id():
    """Fetch the authenticated user ID from the session."""
    return session.get('user_id')

@settlements_bp.route('/<group_id>/balances', ...
--------------------
File: app/api/groups.py
from flask import Blueprint, request, jsonify, abort, session, redirect, url_for
from app.services.group_service import GroupService
from app.services.invitation_service import InvitationService
from app.services.user_service import UserService
from app.services.activity_service import ActivityService

groups_bp = Blueprint('groups', __name__)

def get_current_user_id():
    """Fetch the authenticated user ID from the session."""
    return session.get('user_id')

@groups_bp.route('', methods=['...
--------------------
File: app/api/expenses.py
from flask import Blueprint, request, jsonify, abort, current_app, session
from app.services.expense_service import ExpenseService
from app.services.group_service import GroupService
from app.services.recurring_service import RecurringService
from app.lib.storage import StorageService
import os

expenses_bp = Blueprint('expenses', __name__)

def get_current_user_id():
    """Fetch the authenticated user ID from the session."""
    return session.get('user_id')

@expenses_bp.route('/<group_id>', ...
--------------------
File: app/api/users.py
from flask import Blueprint, request, jsonify, abort, session
from app.services.settlement_service import SettlementService
from app.services.user_service import UserService

users_bp = Blueprint('users', __name__)

def get_current_user_id():
    """Fetch the authenticated user ID from the session."""
    return session.get('user_id')

@users_bp.route('/me/balances', methods=['GET'])
def get_my_balances():
    user_id = get_current_user_id()
    balances = SettlementService.get_user_global_balan...
--------------------
File: app/api/auth.py
from flask import Blueprint, request, jsonify, abort, redirect, url_for, session, flash
from app import db
from app.models.core import User
from app.lib.security import generate_verification_token, confirm_verification_token, generate_reset_token, confirm_reset_token
from app.services.email_service import EmailService

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    if request.is_json:
        data = request.get_json()
    else:
        da...
--------------------
File: app/models/settlement.py
from app import db
from datetime import datetime
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    group_id = db.Column(db.String(36), db.ForeignKey('groups.id'), nullable=False)
    from_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    to_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    amount...
--------------------
File: app/models/invitation.py
from app import db
from datetime import datetime, timedelta
import uuid
import secrets

def generate_uuid():
    return str(uuid.uuid4())

def generate_token():
    return secrets.token_urlsafe(32)

class Invitation(db.Model):
    __tablename__ = 'invitations'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    group_id = db.Column(db.String(36), db.ForeignKey('groups.id'), nullable=False)
    inviter_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=Fa...
--------------------
File: app/models/recurring.py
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
    amount_cents = db.Column(db.Integer, nullab...
--------------------
File: app/models/expense.py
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
    description = db.Column(db.S...
--------------------
File: app/models/activity.py
from app import db
from datetime import datetime
import uuid
import json

def generate_uuid():
    return str(uuid.uuid4())

class Activity(db.Model):
    __tablename__ = 'activities'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    group_id = db.Column(db.String(36), db.ForeignKey('groups.id'), nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    action_type = db.Column(db.String(50), nullable=False) # e.g., 'EXPENSE...
--------------------
File: app/models/core.py
from app import db
from datetime import datetime
import uuid
from werkzeug.security import generate_password_hash, check_password_hash

def generate_uuid():
    return str(uuid.uuid4())

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(128), nullable=True) # Nulla...
--------------------
File: app/lib/splitting.py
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
    Handles integer-b...
--------------------
File: app/lib/security.py
from flask import current_app
from itsdangerous import URLSafeTimedSerializer

def generate_verification_token(email):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return serializer.dumps(email, salt='email-verification-salt')

def confirm_verification_token(token, expiration=3600):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        email = serializer.loads(
            token,
            salt='email-verification-salt',
   ...
--------------------
File: app/lib/storage.py
import os
from werkzeug.utils import secure_filename
import uuid

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

class StorageService:
    @staticmethod
    def save_receipt(file, upload_folder):
        """Save a receipt file and return its relative URL."""
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filena...
--------------------
File: app/services/email_service.py
from flask import url_for, current_app

class EmailService:
    @staticmethod
    def send_verification_email(user_email, token):
        """
        Send a verification email to the user.
        In development, this prints the link to the console.
        """
        verification_url = url_for('auth.verify_email', token=token, _external=True)
        
        print("\n" + "="*50)
        print("MOCK EMAIL SERVICE")
        print(f"To: {user_email}")
        print("Subject: Verify your SplitMat...
--------------------
File: app/services/user_service.py
from app import db
from app.models.core import User

class UserService:
    @staticmethod
    def get_or_create_user(email: str, name: str = None) -> User:
        """Find a user by email or create a new one."""
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(email=email, name=name or email.split('@')[0])
            db.session.add(user)
            db.session.commit()
        return user

    @staticmethod
    def get_user_by_id(user_id: str...
--------------------
File: app/services/expense_service.py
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
        if amount_...
--------------------
File: app/services/settlement_service.py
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
     ...
--------------------
File: app/services/invitation_service.py
from app import db
from app.models.invitation import Invitation
from app.models.core import GroupMember, User
from app.services.user_service import UserService
from datetime import datetime

class InvitationService:
    @staticmethod
    def create_invitation(group_id: str, inviter_id: str, invitee_email: str) -> Invitation:
        """Create a new pending invitation for a group."""
        # Check if already a member
        user = User.query.filter_by(email=invitee_email).first()
        if us...
--------------------
File: app/services/recurring_service.py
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
   ...
--------------------
File: app/services/activity_service.py
from app import db
from app.models.activity import Activity
import json

class ActivityService:
    @staticmethod
    def log_activity(group_id: str, user_id: str, action_type: str, description: str, metadata: dict = None) -> Activity:
        """Create a new activity log entry."""
        activity = Activity(
            group_id=group_id,
            user_id=user_id,
            action_type=action_type,
            description=description,
            metadata_json=json.dumps(metadata) if meta...
--------------------
File: app/services/group_service.py
from app import db
from app.models.core import Group, GroupMember, User

class GroupService:
    @staticmethod
    def create_group(name: str, base_currency: str, owner_id: str) -> Group:
        """Create a new group and add the creator as the owner."""
        group = Group(name=name, base_currency=base_currency)
        db.session.add(group)
        db.session.flush() # Get group ID

        membership = GroupMember(group_id=group.id, user_id=owner_id, role='OWNER')
        db.session.add(mem...
--------------------
File: app/templates/index.html
{% extends "base.html" %}

{% block title %}Dashboard{% endblock %}

{% block content %}
<!-- Welcome & Quick Stats -->
<div class="mb-8">
    <h2 class="text-2xl font-bold text-slate-800">Your Dashboard</h2>
    <p class="text-slate-500">Welcome back, {{ session.user_name }}!</p>
</div>

<!-- Global Balance Cards -->
<div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-10">
    {% set total_owed = namespace(value=0) %}
    {% set total_owe = namespace(value=0) %}
    {% for friend_id, data in g...
--------------------
File: app/templates/base.html
<!DOCTYPE html>
<html lang="en" class="h-full bg-slate-50">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SplitMate - {% block title %}{% endblock %}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500...
--------------------
File: app/templates/users/profile.html
{% extends "base.html" %}

{% block title %}My Profile{% endblock %}

{% block content %}
<div class="max-w-2xl mx-auto">
    <div class="mb-8">
        <h2 class="text-3xl font-black text-slate-800 tracking-tight">Account Settings</h2>
        <p class="text-slate-500 mt-2 font-medium">Manage your personal information and security</p>
    </div>

    <form action="/api/users/me/edit" method="POST" class="space-y-6">
        <!-- Profile Card -->
        <div class="bg-white rounded-3xl shadow-s...
--------------------
File: app/templates/groups/analytics.html
{% extends "base.html" %}

{% block title %}Spending Analytics{% endblock %}

{% block content %}
<div class="max-w-4xl mx-auto">
    <div class="mb-8 flex items-center justify-between">
        <div>
            <h2 class="text-2xl font-bold text-slate-800">Spending Insights</h2>
            <p class="text-slate-500 text-sm">Where your money is going in <strong>{{ group.name }}</strong></p>
        </div>
        <a href="{{ url_for('views.view_settlements', group_id=group.id) }}" class="text-s...
--------------------
File: app/templates/groups/invite_view.html
{% extends "base.html" %}

{% block title %}Accept Invitation{% endblock %}

{% block content %}
<div class="max-w-md mx-auto mt-10">
    <div class="bg-white p-10 rounded-3xl shadow-xl border border-slate-100 text-center">
        <div class="w-20 h-20 bg-mint-50 text-mint-600 rounded-3xl flex items-center justify-center text-4xl mb-6 mx-auto">
            ✉️
        </div>
        <h2 class="text-3xl font-black text-slate-800 tracking-tight mb-2">You're Invited!</h2>
        <p class="text-sla...
--------------------
File: app/templates/groups/recurring_list.html
{% extends "base.html" %}

{% block title %}Recurring Expenses{% endblock %}

{% block content %}
<div class="max-w-3xl mx-auto">
    <div class="mb-8">
        <h2 class="text-3xl font-black text-slate-800 tracking-tight">Recurring Bills</h2>
        <p class="text-slate-500 mt-2 font-medium">Manage your automatically generated expenses</p>
    </div>

    {% if recurring %}
    <div class="space-y-4">
        {% for rec in recurring %}
        <div class="bg-white p-6 rounded-2xl border border...
--------------------
File: app/templates/groups/create.html
{% extends "base.html" %}

{% block title %}Create Group{% endblock %}

{% block content %}
<div class="max-w-md mx-auto">
    <div class="mb-8">
        <h2 class="text-3xl font-black text-slate-800 tracking-tight">Create Group</h2>
        <p class="text-slate-400 mt-2 font-medium">Set up a new space to track shared bills</p>
    </div>

    <div class="bg-white p-10 rounded-3xl shadow-xl border border-slate-100">
        <form action="/api/groups" method="POST" class="space-y-6">
            ...
--------------------
File: app/templates/auth/forgot_password.html
{% extends "base.html" %}

{% block title %}Forgot Password{% endblock %}

{% block content %}
<div class="max-w-md mx-auto mt-10">
    <div class="bg-white p-10 rounded-3xl shadow-xl border border-slate-100">
        <div class="text-center mb-8">
            <div class="w-16 h-16 bg-mint-50 text-mint-500 rounded-2xl flex items-center justify-center text-3xl mb-4 mx-auto">🤔</div>
            <h2 class="text-3xl font-black text-slate-800 tracking-tight">Forgot Password?</h2>
            <p class...
--------------------
File: app/templates/auth/login.html
{% extends "base.html" %}

{% block title %}Login{% endblock %}

{% block content %}
<div class="max-w-md mx-auto mt-10">
    <div class="bg-white p-10 rounded-3xl shadow-xl border border-slate-100">
        <div class="text-center mb-10">
            <div class="w-16 h-16 mint-gradient rounded-2xl flex items-center justify-center text-white text-3xl font-bold mx-auto mb-4 shadow-lg">S</div>
            <h2 class="text-3xl font-black text-slate-800 tracking-tight">Welcome Back</h2>
            <...
--------------------
File: app/templates/auth/register.html
{% extends "base.html" %}

{% block title %}Register{% endblock %}

{% block content %}
<div class="max-w-md mx-auto mt-6">
    <div class="bg-white p-10 rounded-3xl shadow-xl border border-slate-100">
        <div class="text-center mb-8">
            <h2 class="text-3xl font-black text-slate-800 tracking-tight">Join SplitMate</h2>
            <p class="text-slate-400 mt-2 font-medium">Start splitting expenses with ease</p>
        </div>
        
        <form action="/auth/register" method="P...
--------------------
File: app/templates/auth/reset_password.html
{% extends "base.html" %}

{% block title %}Reset Password{% endblock %}

{% block content %}
<div class="max-w-md mx-auto mt-10">
    <div class="bg-white p-10 rounded-3xl shadow-xl border border-slate-100">
        <div class="text-center mb-8">
            <div class="w-16 h-16 bg-rose-50 text-rose-500 rounded-2xl flex items-center justify-center text-3xl mb-4 mx-auto">🔑</div>
            <h2 class="text-3xl font-black text-slate-800 tracking-tight">Set New Password</h2>
            <p class=...
--------------------
File: app/templates/settlements/view.html
{% extends "base.html" %}

{% block title %}Settlements{% endblock %}

{% block content %}
<div class="max-w-2xl mx-auto">
    <div class="mb-8 flex items-center justify-between">
        <h2 class="text-2xl font-bold text-slate-800">Group Balances</h2>
        <div class="flex items-center space-x-2">
            <a href="{{ url_for('views.analytics_view', group_id=group.id) }}" class="text-xs font-bold bg-white text-mint-600 px-3 py-1.5 rounded-lg border border-mint-100 hover:bg-mint-50 transi...
--------------------
File: app/templates/expenses/edit.html
{% extends "base.html" %}

{% block title %}Edit Expense{% endblock %}

{% block content %}
<div class="max-w-2xl mx-auto">
    <div class="mb-6 flex items-center justify-between">
        <h2 class="text-2xl font-bold text-slate-800">Edit Expense</h2>
        <span class="bg-mint-100 text-mint-700 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider">{{ group.name }}</span>
    </div>

    <form action="/api/expenses/edit/{{ expense.id }}" method="POST" enctype="multipart/form-data...
--------------------
File: app/templates/expenses/log.html
{% extends "base.html" %}

{% block title %}Log Expense{% endblock %}

{% block content %}
<div class="max-w-2xl mx-auto">
    <div class="mb-6 flex items-center justify-between">
        <h2 class="text-2xl font-bold text-slate-800">Add Expense</h2>
        <span class="bg-mint-100 text-mint-700 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider">{{ group.name }}</span>
    </div>

    <form action="/api/expenses/{{ group.id }}" method="POST" enctype="multipart/form-data" class="...
--------------------
