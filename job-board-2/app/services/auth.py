from app.utils import security
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models import User
from fastapi import HTTPException


async def authenticate_user(
    session: AsyncSession,
    email: str,
    password: str,
):
    """
    Authenticate a user and generate a JWT token.

    Args:
        session (AsyncSession): Database session.
        email (str): User email.
        password (str): User password.

    Returns:
        str: JWT access token for the authenticated user.

    Raises:
        HTTPException: 401 if user not found or password is invalid.
    """
    try:
        # Fetch user by email
        db_user = await session.exec(select(User).where(User.email == email))
        user = db_user.first()

        if not user:
            raise HTTPException(status_code=401, detail="User not found")

        # Verify password
        if not security.verify_password(password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid email or password")

        # Generate JWT token with user email and role
        token = security.create_access_token({
            "sub": user.email,
            "role": user.role,
        })

        return token

    except HTTPException:
        # Re-raise known HTTPExceptions
        raise
    except Exception as e:
        # Catch unexpected exceptions
        raise HTTPException(status_code=500, detail=f"Authentication failed: {str(e)}")
