from fastapi import HTTPException
from jose import jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext
from app.core import settings

class Security:
    """
    Provides password hashing, verification, and JWT token creation utilities.
    Used for authentication throughout the application.
    """
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")

    def hash_password(self, password: str) -> str:
        """
        Returns a hashed version of the provided password.
        """
        return self.pwd_context.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verifies that a plain password matches its hashed version.
        """
        return self.pwd_context.verify(plain_password, hashed_password)

    def create_access_token(self, data: dict):
        """
        Generates a signed JWT access token with an expiration time.
        """
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    def decode_access_token(self, token: str):
        """
        Decodes and validates a JWT token.
        """
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

# Global instance used across the project
security = Security()
