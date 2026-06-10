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
        data = request.form

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    confirm_password = data.get('confirm_password')

    if not name or not email or not password:
        abort(400, description="Name, email, and password are required")

    if password != confirm_password:
        abort(400, description="Passwords do not match")

    if User.query.filter_by(email=email).first():
        abort(400, description="Email already registered")

    user = User(name=name, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    token = generate_verification_token(email)
    EmailService.send_verification_email(email, token)

    if request.is_json:
        return jsonify({"message": "Verification email sent"}), 201
    
    flash("Verification email sent! Please check your terminal (mock email).")
    return redirect(url_for('auth.login_view'))

@auth_bp.route('/verify/<token>', methods=['GET'])
def verify_email(token):
    email = confirm_verification_token(token)
    if not email:
        abort(400, description="Invalid or expired verification link")

    user = User.query.filter_by(email=email).first()
    if not user:
        abort(404, description="User not found")

    if user.is_verified:
        flash("Account already verified. Please log in.")
    else:
        user.is_verified = True
        db.session.commit()
        flash("Account verified successfully! You can now log in.")

    return redirect(url_for('auth.login_view'))

@auth_bp.route('/login', methods=['GET'])
def login_view():
    from flask import render_template
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET'])
def register_view():
    from flask import render_template
    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['POST'])
def login():
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form

    email = data.get('email')
    password = data.get('password')

    user = User.query.filter_by(email=email).first()
    
    if not user or not user.check_password(password):
        if request.is_json:
            abort(401, description="Invalid email or password")
        flash("Invalid email or password")
        return redirect(url_for('auth.login_view'))

    if not user.is_verified:
        if request.is_json:
            abort(401, description="Please verify your email first")
        flash("Please verify your email first")
        return redirect(url_for('auth.login_view'))

    # Start session
    session['user_id'] = user.id
    session['user_name'] = user.name

    if request.is_json:
        return jsonify({"message": "Logged in successfully", "user": user.to_dict()}), 200
    
    return redirect(url_for('views.index'))

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login_view'))

@auth_bp.route('/forgot-password', methods=['GET'])
def forgot_password_view():
    from flask import render_template
    return render_template('auth/forgot_password.html')

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form

    email = data.get('email')
    user = User.query.filter_by(email=email).first()
    
    if user:
        token = generate_reset_token(email)
        EmailService.send_password_reset_email(email, token)
    
    # We always flash success to prevent email enumeration attacks
    flash("If an account exists with that email, a reset link has been sent to your terminal.")
    return redirect(url_for('auth.login_view'))

@auth_bp.route('/reset-password/<token>', methods=['GET'])
def reset_password_view(token):
    from flask import render_template
    email = confirm_reset_token(token)
    if not email:
        flash("The reset link is invalid or has expired.")
        return redirect(url_for('auth.forgot_password_view'))
    return render_template('auth/reset_password.html', token=token)

@auth_bp.route('/reset-password/<token>', methods=['POST'])
def reset_password(token):
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form

    email = confirm_reset_token(token)
    if not email:
        abort(400, description="Invalid or expired token")

    user = User.query.filter_by(email=email).first()
    if not user:
        abort(404)

    password = data.get('password')
    confirm_password = data.get('confirm_password')

    if not password or password != confirm_password:
        flash("Passwords do not match or are empty.")
        return redirect(url_for('auth.reset_password_view', token=token))

    user.set_password(password)
    db.session.commit()
    
    flash("Your password has been reset successfully. You can now log in.")
    return redirect(url_for('auth.login_view'))
