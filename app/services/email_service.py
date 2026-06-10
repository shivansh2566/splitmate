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
        print("Subject: Verify your SplitMate account")
        print(f"Please click the link below to verify your email address:")
        print(verification_url)
        print("="*50 + "\n")
        
        # In production, we would use Resend/SendGrid here:
        # if not current_app.config['DEBUG']:
        #     # real_email_send_logic(user_email, verification_url)
        #     pass
        
        return True

    @staticmethod
    def send_password_reset_email(user_email, token):
        """
        Send a password reset email to the user.
        """
        reset_url = url_for('auth.reset_password_view', token=token, _external=True)
        
        print("\n" + "="*50)
        print("MOCK EMAIL SERVICE")
        print(f"To: {user_email}")
        print("Subject: Reset your SplitMate password")
        print(f"Please click the link below to set a new password:")
        print(reset_url)
        print("="*50 + "\n")
        
        return True
