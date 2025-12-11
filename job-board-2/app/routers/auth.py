from fastapi import APIRouter, Depends, status
from app import schemas, services
from app.core import database
from sqlmodel.ext.asyncio.session import AsyncSession

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=schemas.Response, status_code=status.HTTP_200_OK)
async def login(
    user: schemas.UserLogin,
    session: AsyncSession = Depends(database.get_session),
):
    """
    Authenticate user and return JWT token.

    Args:
        user (UserLogin): User login credentials (email & password).
        session (AsyncSession): Database session.

    Returns:
        Response: Contains success message and JWT token.
    """
    # Authenticate user and generate token
    token = await services.authenticate_user(session, user.email, user.password)
    
    # Prepare token response data
    data = schemas.Token(access_token=token, token_type="bearer")

    return schemas.Response(
        status=status.HTTP_200_OK,
        message="User logged in successfully",
        data=data,
    )
