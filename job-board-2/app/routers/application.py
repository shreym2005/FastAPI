from fastapi import APIRouter, Depends, status
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app import schemas, services, models, utils
from app.core import database

router = APIRouter(prefix="/application")


@router.post("/", response_model=schemas.ApplicationResponse, status_code=status.HTTP_201_CREATED)
async def create_application(
    application_data: schemas.ApplicationCreate,
    session: AsyncSession = Depends(database.get_session),
    user: models.User = Depends(utils.get_current_user),
):
    """
    Create a new job application.

    Args:
        application_data (ApplicationCreate): Details of the job application.
        session (AsyncSession): Database session.
        user (User): Current authenticated user.

    Returns:
        ApplicationResponse: Status, message, and created application data.
    """
    # Delegate application creation to service layer
    data = await services.jobseekers.create_application(session, application_data, user.id)

    return schemas.ApplicationResponse(
        status=status.HTTP_201_CREATED,
        message="Application created successfully",
        data=data,
    )


@router.put("/{application_id}/", response_model=schemas.ApplicationResponse)
async def update_application_status(
    application_id: int,
    update_data: schemas.ApplicationUpdate,
    session: AsyncSession = Depends(database.get_session),
):
    """
    Update the status of an existing application.

    Args:
        application_id (int): ID of the application to update.
        update_data (ApplicationUpdate): Updated application status.
        session (AsyncSession): Database session.

    Returns:
        ApplicationResponse: Status, message, and updated application data.
    """
    # Delegate status update to service layer
    data = await services.recruiter.update_application_status(session, update_data, application_id)

    return schemas.ApplicationResponse(
        status=status.HTTP_200_OK,
        message="Application status successfully updated",
        data=data,
    )


@router.get("/")
async def get_all_applications(
    session: AsyncSession = Depends(database.get_session),
):
    """
    Retrieve all job applications.

    Args:
        session (AsyncSession): Database session.

    Returns:
        List[Application]: List of all stored applications.
    """
    applications = await session.exec(select(models.Application))
    return applications.all()
