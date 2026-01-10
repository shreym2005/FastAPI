from app import models, schemas, utils
 
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import HTTPException


async def create_user(
    session: AsyncSession,
    user: schemas.UserCreate,
) -> schemas.UserRead:
    """
    Create a new user in the system.

    Args:
        session (AsyncSession): Database session.
        user (UserCreate): User registration details.

    Returns:
        UserRead: Created user information.

    Raises:
        HTTPException: If validation fails or creation fails.
    """
    try:
        # Validate user data (check for duplicate email)
        await validate_user(session, user)

        # Hash password before saving
        hashed_pwd = utils.security.hash_password(user.password)

        db_user = models.User(
            username=user.username,
            email=user.email,
            hashed_password=hashed_pwd,
            role=user.role,
        )

        new_user = await utils.save(session, db_user)

        return schemas.UserRead(
            username=new_user.username,
            email=new_user.email,
            id=new_user.id,
            created_at=new_user.created_at,
            role=new_user.role,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"User creation failed: {str(e)}"
        )


async def remove_user(
    session: AsyncSession,
    user_id: int,
) -> bool:
    """
    Delete a user by their ID.

    Args:
        session (AsyncSession): Database session.
        user_id (int): ID of the user to delete.

    Returns:
        bool: True if deletion succeeds.

    Raises:
        HTTPException: If deletion fails.
    """
    try:
        user = await utils.get_by_id(session, models.User, user_id)
        return await utils.delete(session, user)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"User deletion failed: {str(e)}"
        )


async def get_user_by_username(
    session: AsyncSession,
    username: str,
) -> models.User | None:
    """
    Fetch a user by their username.

    Args:
        session (AsyncSession): Database session.
        username (str): Username to search for.

    Returns:
        User | None: User instance if found, else None.

    Raises:
        HTTPException: If query fails.
    """
    try:
        result = await session.exec(
            select(models.User).where(models.User.username == username)
        )
        return result.first()
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch user by username: {str(e)}"
        )


async def get_user_by_email(
    session: AsyncSession,
    email: str,
) -> models.User | None:
    """
    Fetch a user by their email.

    Args:
        session (AsyncSession): Database session.
        email (str): Email to search for.

    Returns:
        User | None: User instance if found, else None.

    Raises:
        HTTPException: If query fails.
    """
    try:
        result = await session.exec(
            select(models.User).where(models.User.email == email)
        )
        return result.first()
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch user by email: {str(e)}"
        )


async def validate_user(
    session: AsyncSession,
    user: schemas.UserCreate,
) -> bool:
    """
    Validate incoming user data before creation.

    Args:
        session (AsyncSession): Database session.
        user (UserCreate): User registration details.

    Returns:
        bool: True if validation passes.

    Raises:
        HTTPException: If email already exists.
    """
    try:
        db_user = await get_user_by_email(session, user.email)
        if db_user:
            raise HTTPException(status_code=400, detail="Email already exists")
        return True
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"User validation failed: {str(e)}"
        )
