import datetime
import bcrypt
import jwt
import os
import secrets
import hashlib
from mongoengine import Document, StringField, DateTimeField, EmailField

# Load secrets from environment variables
JWT_SECRET = os.getenv("JWT_SECRET", "mysecret")
JWT_EXPIRY = os.getenv("JWT_EXPIRY", "1h")  # e.g., "1h" or "3600"

class User(Document):
    fullName = StringField(required=True, min_length=3)
    email = EmailField(required=True, unique=True)
    password = StringField(required=True, min_length=8)
    role = StringField(choices=["USER", "ADMIN"], default="USER")
    forgotPasswordToken = StringField()
    forgotPasswordExpiry = DateTimeField()
    created_at = DateTimeField(default=datetime.datetime.utcnow)
    updated_at = DateTimeField(default=datetime.datetime.utcnow)

    meta = {"collection": "users"}

    # Hash password before saving
    def save(self, *args, **kwargs):
        if self._changed_fields and "password" in self._changed_fields:
            self.password = bcrypt.hashpw(self.password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        self.updated_at = datetime.datetime.utcnow()
        return super(User, self).save(*args, **kwargs)

    # Compare password
    def compare_password(self, plain_password):
        return bcrypt.checkpw(plain_password.encode("utf-8"), self.password.encode("utf-8"))

    # Generate JWT token
    def generate_jwt_token(self):
        payload = {
            "id": str(self.id),
            "role": self.role,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)  # default 1h expiry
        }
        return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

    # Generate password reset token
    def generate_password_reset_token(self):
        reset_token = secrets.token_hex(20)  # random token
        self.forgotPasswordToken = hashlib.sha256(reset_token.encode()).hexdigest()
        self.forgotPasswordExpiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=15)
        self.save()
        return reset_token
