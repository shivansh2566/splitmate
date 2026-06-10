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
    def get_user_by_id(user_id: str) -> User:
        """Fetch user by ID."""
        return User.query.get(user_id)

    @staticmethod
    def update_user(user_id: str, data: dict):
        """
        Update user profile details.
        Returns: (user, email_changed_bool)
        """
        user = User.query.get(user_id)
        if not user:
            raise ValueError("User not found")

        email_changed = False
        
        # 1. Update Name
        if 'name' in data:
            user.name = data['name']
            
        # 2. Update Email
        if 'email' in data and data['email'] != user.email:
            # Check if email is taken
            if User.query.filter_by(email=data['email']).first():
                raise ValueError("Email already in use by another account")
            user.email = data['email']
            user.is_verified = False # Require re-verification
            email_changed = True
            
        # 3. Update Password
        if 'new_password' in data and data['new_password']:
            if not data.get('current_password'):
                raise ValueError("Current password is required to set a new one")
            if not user.check_password(data['current_password']):
                raise ValueError("Incorrect current password")
            user.set_password(data['new_password'])

        db.session.commit()
        return user, email_changed
