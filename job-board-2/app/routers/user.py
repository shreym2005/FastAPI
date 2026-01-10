from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app import schemas, services, utils, models
from app.core import database

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user: schemas.UserCreate,
    session: AsyncSession = Depends(database.get_session),
):
    """
    Register a new user.

    Args:
        user (UserCreate): User registration details.
        session (AsyncSession): Database session.

    Returns:
        UserResponse: Status, message, and created user data.
    """
    # Delegate user creation to service layer
    data = await services.create_user(session, user)

    return schemas.UserResponse(
        status=status.HTTP_201_CREATED,
        message="User created successfully",
        data=data,
    )


@router.get("/{user_id}", response_model=schemas.UserResponse)
async def get_user_by_id(
    user_id: int,
    session: AsyncSession = Depends(database.get_session),
):
    """
    Retrieve user details by ID.

    Args:
        user_id (int): ID of the user.
        session (AsyncSession): Database session.

    Returns:
        UserResponse: Status, message, and user information.
    """
    # Fetch user or raise error if not found
    new_user = await utils.get_by_id(session, models.User, user_id)

    data = schemas.UserRead(
        username=new_user.username,
        email=new_user.email,
        id=new_user.id,
        created_at=new_user.created_at,
        role=new_user.role,
    )

    return schemas.UserResponse(
        status=status.HTTP_200_OK,
        message="User retrieved successfully",
        data=data,
    )
