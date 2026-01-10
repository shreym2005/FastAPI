from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from app.core import database, settings
from fastapi import Depends, HTTPException, status
from app import models, services
from sqlmodel.ext.asyncio.session import AsyncSession


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


async def get_current_user(
    session: AsyncSession = Depends(database.get_session),
    token: str = Depends(oauth2_scheme),
) -> models.User:
    """
    Retrieve the currently authenticated user from the JWT token.

    Args:
        session (AsyncSession): Database session.
        token (str): OAuth2 bearer token from request header.

    Returns:
        User: Authenticated user object.

    Raises:
        HTTPException: If token is invalid or user not found.
    """
    try:
        # Decode JWT token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token")

        # Fetch user by email
        user = await services.get_user_by_email(session, email)
        if not user:
            raise HTTPException(
                status_code=401,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get current user: {str(e)}",
        )


async def get_current_recruiter(
    user: models.User = Depends(get_current_user)
) -> models.User:
    """
    Ensure that the current user is a recruiter.

    Args:
        user (User): Current authenticated user.

    Returns:
        User: Current user if role is recruiter.

    Raises:
        HTTPException: If user does not have recruiter permissions.
    """
    if user.role != "recruiter":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )
    return user
