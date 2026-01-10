from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app import schemas, utils, services, models
from app.core import database
from typing import Optional

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("/", response_model=schemas.JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    job: schemas.JobCreate,
    session: AsyncSession = Depends(database.get_session),
    recruiter: models.User = Depends(utils.get_current_user),
):
    """
    Create a new job listing.

    Args:
        job (JobCreate): Job details.
        session (AsyncSession): Database session.
        recruiter (User): Authenticated recruiter.

    Returns:
        JobResponse: Status, message, and created job data.
    """
    # Delegate job creation to service layer
    data = await services.recruiter.create_job(session, job, recruiter.id)

    return schemas.JobResponse(
        status=status.HTTP_201_CREATED,
        message="Job created successfully",
        data=data,
    )


@router.get("/", response_model=schemas.JobResponses)
async def get_all_jobs(
    session: AsyncSession = Depends(database.get_session),
    pagination=Depends(utils.Pagination),
    location: Optional[str] = None,
    type: Optional[str] = None,
):
    """
    Retrieve all job listings with optional filters.

    Args:
        session (AsyncSession): Database session.
        pagination: Pagination dependency.
        location (str, optional): Filter by location.
        type (str, optional): Filter by job type.

    Returns:
        JobResponses: Status, message, and list of jobs.
    """
    data = await services.recruiter.get_jobs_listings(
        session=session,
        limit=pagination.limit,
        offset=pagination.offset,
        location=location,
        type=type,
    )

    return schemas.JobResponses(
        status=status.HTTP_200_OK,
        message="Jobs successfully retrieved",
        data=data,
    )


@router.get("/search/{tag}", response_model=schemas.JobResponses)
async def get_all_jobs_by_tag(
    tag: str,
    session: AsyncSession = Depends(database.get_session),
):
    """
    Search jobs by tag.

    Args:
        tag (str): Job tag to search.
        session (AsyncSession): Database session.

    Returns:
        JobResponses: Status, message, and jobs matching the tag.
    """
    data = await services.recruiter.get_job_by_tag(session=session, tag=tag)

    return schemas.JobResponses(
        status=status.HTTP_200_OK,
        message="Jobs successfully retrieved",
        data=data,
    )


@router.get("/job/{job_id}", response_model=schemas.JobResponse)
async def get_job(
    job_id: int,
    session: AsyncSession = Depends(database.get_session),
):
    """
    Retrieve job details by ID.

    Args:
        job_id (int): ID of the job.
        session (AsyncSession): Database session.

    Returns:
        JobResponse: Status, message, and job details.
    """
    # Fetch job or raise error if not found
    data = await utils.get_by_id(session, models.Job, job_id)

    return schemas.JobResponse(
        status=status.HTTP_200_OK,
        message="Job fetched successfully",
        data=data,
    )


@router.put("/{job_id}", response_model=schemas.JobResponse)
async def update_job(
    job_id: int,
    update_data: schemas.JobUpdate,
    session: AsyncSession = Depends(database.get_session),
):
    """
    Update job details.

    Args:
        job_id (int): ID of the job.
        update_data (JobUpdate): Updated fields.
        session (AsyncSession): Database session.

    Returns:
        JobResponse: Status, message, and updated job info.
    """
    # Delegate update to service layer
    data = await services.recruiter.update_job_details(session, update_data, job_id)

    return schemas.JobResponse(
        status=status.HTTP_200_OK,
        message="Job details updated successfully",
        data=data,
    )


@router.delete("/{job_id}")
async def delete_job(
    job_id: int,
    session: AsyncSession = Depends(database.get_session),
):
    """
    Delete a job by ID.

    Args:
        job_id (int): ID of the job to delete.
        session (AsyncSession): Database session.

    Returns:
        dict: Status and message confirming deletion.
    """
    # Delegate deletion to service layer
    await services.recruiter.delete_job(session, job_id)

    return {"status": status.HTTP_200_OK, "message": "Job deleted successfully"}
