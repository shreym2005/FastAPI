from app import models, schemas, utils
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import status, HTTPException


class OwnerService:
    """
    Service layer for managing owner-related operations,
    including company validation, creation, and deletion.
    """

    async def validate_company(
        self,
        session: AsyncSession,
        company: schemas.CompanyCreate,
        owner_id: int,
    ) -> bool:
        """
        Validate company details before creation.

        Args:
            session (AsyncSession): Database session.
            company (CompanyCreate): Company details to validate.
            owner_id (int): ID of the company owner.

        Returns:
            bool: True if validation succeeds.

        Raises:
            HTTPException: If owner does not exist or company name is taken.
        """
        try:
            # Check if owner exists
            owner = await utils.get_by_id(session, models.User, owner_id)
            if not owner:
                raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Owner not found")

            # Check if company name already exists
            if await self.get_company_by_name(session, company.name):
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    detail="Company already registered",
                )

            return True

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail=f"Company validation failed: {str(e)}")

    async def create_company(
        self,
        session: AsyncSession,
        company: schemas.CompanyCreate,
        owner_id: int,
    ) -> schemas.CompanyRead:
        """
        Create a new company in the database.

        Args:
            session (AsyncSession): Database session.
            company (CompanyCreate): Company details.
            owner_id (int): ID of the authenticated owner.

        Returns:
            CompanyRead: Created company information.

        Raises:
            HTTPException: If validation fails or database operation fails.
        """
        try:
            # Validate company details
            await self.validate_company(session, company, owner_id)

            # Assign owner to company
            company.owner_id = owner_id

            # Save to database
            db_company = models.Company(**company.model_dump(exclude_unset=False))
            await utils.save(session, db_company)

            return schemas.CompanyRead(
                id=db_company.id,
                name=db_company.name,
                description=db_company.description,
                website=db_company.website,
                owner_id=owner_id,
                created_at=db_company.created_at,
            )

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail=f"Company creation failed: {str(e)}")

    async def remove_company(
        self,
        session: AsyncSession,
        company_id: int,
    ) -> bool:
        """
        Remove a company from the database.

        Args:
            session (AsyncSession): Database session.
            company_id (int): ID of the company to delete.

        Returns:
            bool: True if deletion succeeds.

        Raises:
            HTTPException: If company not found or deletion fails.
        """
        try:
            # Fetch company by ID
            db_company = await utils.get_by_id(session, models.Company, company_id)

            # Delete from database
            await utils.delete(session, db_company)
            return True

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail=f"Company deletion failed: {str(e)}")

    async def get_company_by_name(
        self,
        session: AsyncSession,
        name: str,
    ) -> models.Company | None:
        """
        Retrieve a company by its name.

        Args:
            session (AsyncSession): Database session.
            name (str): Name of the company.

        Returns:
            Company | None: Company instance if found, else None.
        """
        try:
            result = await session.exec(
                select(models.Company).where(models.Company.name == name)
            )
            return result.first()

        except Exception as e:
            raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail=f"Failed to fetch company by name: {str(e)}")


# Owner Services Instance
owner = OwnerService()
