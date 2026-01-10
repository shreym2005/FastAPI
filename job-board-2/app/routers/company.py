from fastapi import APIRouter, Depends, status
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app import schemas, utils, services, models
from app.core import database

router = APIRouter(prefix="/company", tags=["company"])


@router.post("/", response_model=schemas.CompanyResponse, status_code=status.HTTP_201_CREATED)
async def create_company(
    company: schemas.CompanyCreate,
    session: AsyncSession = Depends(database.get_session),
    user=Depends(utils.get_current_user),
):
    """
    Create a new company for the authenticated user.

    Args:
        company (CompanyCreate): Company details.
        session (AsyncSession): Database session.
        user (User): Current authenticated user.

    Returns:
        CompanyResponse: Status, message, and created company data.
    """
    # Delegate company creation to service layer
    data = await services.owner.create_company(session, company, user.id)

    return schemas.CompanyResponse(
        status=status.HTTP_201_CREATED,
        message="Company created successfully",
        data=data,
    )


@router.get("/{company_id}", response_model=schemas.CompanyResponse)
async def get_company(
    company_id: int,
    session: AsyncSession = Depends(database.get_session),
):
    """
    Retrieve company details by ID.

    Args:
        company_id (int): ID of the company.
        session (AsyncSession): Database session.

    Returns:
        CompanyResponse: Status, message, and company data.
    """
    # Fetch company or raise error if not found
    data = await utils.get_by_id(session, models.Company, company_id)

    return schemas.CompanyResponse(
        status=status.HTTP_200_OK,
        message="Company details retrieved successfully",
        data=data,
    )


@router.delete("/{company_id}")
async def delete_company(
    company_id: int,
    session: AsyncSession = Depends(database.get_session),
):
    """
    Delete a company by ID.

    Args:
        company_id (int): ID of the company to delete.
        session (AsyncSession): Database session.

    Returns:
        dict: Status and message confirming deletion.
    """
    # Delegate company deletion to service layer
    await services.owner.remove_company(session, company_id)

    return {
        "status": status.HTTP_200_OK,
        "message": "Company deleted successfully",
    }


@router.get("/")
async def get_companies(
    session: AsyncSession = Depends(database.get_session),
):
    """
    Retrieve all registered companies.

    Args:
        session (AsyncSession): Database session.

    Returns:
        List[Company]: List of all companies in the system.
    """
    result = await session.exec(select(models.Company))
    companies = result.all()
    return companies
