from app import models, schemas, utils
from sqlmodel import select,and_
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import status, HTTPException
from typing import Optional, List, Union


# JOBSEEKERS SERVICES
class Jobseekers:
    """
    Services for jobseekers including job listings and application management.
    """
    async def validate_application(
        self,
        session: AsyncSession,
        user_id: int,
        job_id: int
    ):
        

        query = (
            select(models.Application)
            .where(
                and_(
                    models.Application.user_id == user_id,
                    models.Application.job_id == job_id
                )
            )
        )

        result = await session.exec(query)
        existing_application = result.first()

        if existing_application:
            raise HTTPException(
                status_code=400,
                detail="You have already applied for this job."
            )


    async def get_jobs_listings(
        self,
        session: AsyncSession,
        limit: Optional[int] = None,
        location: Optional[str] = None,
        offset: Optional[int] = None,
        type: Optional[str] = None,
    ) -> List[models.Job]:
        """
        Fetch all jobs with optional filters.

        Args:
            session (AsyncSession): Database session.
            limit (int, optional): Limit results.
            location (str, optional): Filter by location.
            offset (int, optional): Pagination offset.
            type (str, optional): Filter by job type.

        Returns:
            List[Job]: List of job objects.
        """
        try:
            query = select(models.Job)

            # Apply filters dynamically
            if location:
                query = query.where(models.Job.location.ilike(f"%{location}%"))
            if type:
                query = query.where(models.Job.type == type)
            if limit:
                query = query.limit(limit)
            if offset:
                query = query.offset(offset)

            result = await session.exec(query)
            return result.all()

        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"Failed to fetch job listings: {str(e)}"
            )

    async def get_job_by_tag(
        self,
        session: AsyncSession,
        tag: str,
    ) -> List[models.Job]:
        """
        Search jobs by tag.

        Args:
            session (AsyncSession): Database session.
            tag (str): Job tag to search.

        Returns:
            List[Job]: Jobs matching the tag.
        """
        try:
            query = select(models.Job).where(models.Job.tag.ilike(f"%{tag.lower()}%"))
            result = await session.exec(query)
            return result.all()
        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"Failed to fetch jobs by tag: {str(e)}"
            )

    async def create_application(
        self,
        session: AsyncSession,
        application_data: schemas.ApplicationCreate,
        user_id: int,
    ) -> schemas.ApplicationRead:
        """
        Create a new job application.

        Args:
            session (AsyncSession): Database session.
            application_data (ApplicationCreate): Application details.
            user_id (int): ID of the authenticated user.

        Returns:
            ApplicationRead: Created application details.
        """
        try:
            #validates for existing applications
            await self.validate_application(session, user_id, application_data.job_id)
            #sets the user id of application creator
            application_data.user_id = user_id
            db_application = models.Application(**application_data.model_dump(exclude_unset=False))
            db_application = await utils.save(session, db_application)

            return schemas.ApplicationRead(
                id=db_application.id,
                job_id=db_application.job_id,
                user_id=db_application.user_id,
                status=db_application.status,
                created_at=db_application.created_at,
                resume_url=db_application.resume_url,
            )
        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"Failed to create application: {str(e)}"
            )


# RECRUITERS SERVICES
class Recruiters(Jobseekers):
    """
    Services for recruiters including job management and application status updates.
    """

    async def validate_job(
        self,
        session: AsyncSession,
        data: schemas.JobCreate,
        recruiter_id: int,
    ) -> bool:
        """
        Validate job creation details.

        Args:
            session (AsyncSession): Database session.
            data (JobCreate): Job details.
            recruiter_id (int): Authenticated recruiter ID.

        Returns:
            bool: True if validation succeeds.

        Raises:
            HTTPException: If validation fails.
        """
        try:
            # Check if company exists
            company = await utils.get_by_id(session, models.Company, data.company_id)
            if not company:
                raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Company not found")

            # Check if recruiter owns the company
            if company.owner_id != recruiter_id:
                raise HTTPException(
                    status.HTTP_403_FORBIDDEN,
                    detail="Not authorized to create jobs for this company",
                )

            # Prevent duplicate job title within the same company
            result = await session.exec(
                select(models.Job)
                .where(models.Job.company_id == data.company_id)
                .where(models.Job.title == data.title)
            )
            if result.first():
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    detail="Job title already exists for this company",
                )

            return True
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"Job validation failed: {str(e)}"
            )

    async def validate_job_update(
        self,
        session: AsyncSession,
        data: schemas.JobUpdate,
        existing_job: models.Job,
    ) -> bool:
        """
        Validate updates to a job.

        Args:
            session (AsyncSession): Database session.
            data (JobUpdate): Updated job fields.
            existing_job (Job): Existing job object.

        Returns:
            bool: True if validation succeeds.

        Raises:
            HTTPException: If validation fails.
        """
        try:
            # Validate title uniqueness
            if data.title:
                result = await session.exec(
                    select(models.Job)
                    .where(models.Job.company_id == existing_job.company_id)
                    .where(models.Job.title == data.title)
                )
                job_with_same_title = result.first()
                if job_with_same_title and job_with_same_title.id != existing_job.id:
                    raise HTTPException(
                        status.HTTP_400_BAD_REQUEST,
                        detail="Job title already used within this company",
                    )

            # Validate salary
            if data.salary is not None and data.salary < 0:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST, detail="Salary cannot be negative"
                )

            # Validate type
            valid_types = ["remote", "onsite", "hybrid", None]
            if data.type not in valid_types:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST, detail="Invalid job type"
                )

            return True
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"Job update validation failed: {str(e)}"
            )

    async def create_job(
        self,
        session: AsyncSession,
        job_data: schemas.JobCreate,
        recruiter_id: int,
    ) -> schemas.JobRead:
        """
        Create a new job.

        Args:
            session (AsyncSession): Database session.
            job_data (JobCreate): Job details.
            recruiter_id (int): Authenticated recruiter ID.

        Returns:
            JobRead: Created job details.
        """
        try:
            await self.validate_job(session, job_data, recruiter_id)
            db_job = models.Job(**job_data.model_dump(exclude_unset=False))
            new_job = await utils.save(session, db_job)

            return schemas.JobRead(
                id=new_job.id,
                title=new_job.title,
                description=new_job.description,
                location=new_job.location,
                type=new_job.type,
                salary=new_job.salary,
                tag=new_job.tag,
                company_id=new_job.company_id,
                created_at=new_job.created_at,
            )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Job creation failed: {str(e)}")

    async def update_job_details(
        self,
        session: AsyncSession,
        update_data: schemas.JobUpdate,
        job_id: int,
    ) -> Optional[schemas.JobRead]:
        """
        Update job details.

        Args:
            session (AsyncSession): Database session.
            update_data (JobUpdate): Updated job fields.
            job_id (int): Job ID.

        Returns:
            JobRead | None: Updated job details or None if job not found.
        """
        try:
            db_job = await utils.get_by_id(session, models.Job, job_id)
            if not db_job:
                return None

            await self.validate_job_update(session, update_data, db_job)

            for key, value in update_data.model_dump(exclude_unset=True).items():
                setattr(db_job, key, value)

            updated_job = await utils.save(session, db_job)
            return updated_job
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Job update failed: {str(e)}")

    async def delete_job(self, session: AsyncSession, job_id: int) -> bool:
        """
        Delete a job by ID.

        Args:
            session (AsyncSession): Database session.
            job_id (int): Job ID.

        Returns:
            bool: True if deletion succeeds.
        """
        try:
            db_job = await utils.get_by_id(session, models.Job, job_id)
            if not db_job:
                return False

            await utils.delete(session, db_job)
            return True
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Job deletion failed: {str(e)}")

    async def update_application_status(
        self,
        session: AsyncSession,
        update_data: schemas.ApplicationUpdate,
        application_id: int,
    ) -> Optional[schemas.ApplicationRead]:
        """
        Update status of a job application.

        Args:
            session (AsyncSession): Database session.
            update_data (ApplicationUpdate): Updated application fields.
            application_id (int): Application ID.

        Returns:
            ApplicationRead | None: Updated application details or None if not found.
        """
        try:
            db_application = await utils.get_by_id(session, models.Application, application_id)
            if not db_application:
                return None

            for key, value in update_data.model_dump(exclude_unset=True).items():
                setattr(db_application, key, value)

            updated_app = await utils.save(session, db_application)

            return schemas.ApplicationRead(
                id=updated_app.id,
                user_id=updated_app.user_id,
                job_id=updated_app.job_id,
                resume_url=updated_app.resume_url,
                status=updated_app.status,
                created_at=updated_app.created_at,
            )

        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Application update failed: {str(e)}")


# Instances
jobseekers = Jobseekers()
recruiters = Recruiters()
