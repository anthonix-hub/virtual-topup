from django_rest_passwordreset.tokens import reset_password_token
import random

class CustomNumericToken(reset_password_token):
    def _generate_token(self):
        # Generate a 6-digit random numeric token
        return str(random.randint(100000, 999999))