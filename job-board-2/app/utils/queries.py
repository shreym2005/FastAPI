from typing import Type
from fastapi import HTTPException
from sqlmodel import SQLModel, select
from sqlmodel.ext.asyncio.session import AsyncSession


async def save(session: AsyncSession, instance: SQLModel) -> SQLModel:
    """
    Save an instance to the database.

    Args:
        session (AsyncSession): Database session.
        instance (SQLModel): SQLModel instance to save.

    Returns:
        SQLModel: Saved instance with refreshed fields.

    Raises:
        HTTPException: If saving fails.
    """
    try:
        session.add(instance)
        await session.commit()
        await session.refresh(instance)
        return instance
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to save {type(instance).__name__}: {str(e)}"
        )


async def get_by_id(
    session: AsyncSession,
    model: Type[SQLModel],
    object_id: int,
    raise_exception: bool = True,
) -> SQLModel | None:
    """
    Retrieve an object by its ID.

    Args:
        session (AsyncSession): Database session.
        model (Type[SQLModel]): SQLModel class to query.
        object_id (int): ID of the object to fetch.
        raise_exception (bool, optional): Whether to raise 404 if not found. Defaults to True.

    Returns:
        SQLModel | None: Retrieved object or None.

    Raises:
        HTTPException: If object not found and raise_exception is True.
    """
    try:
        result = await session.exec(select(model).where(model.id == object_id))
        obj = result.first()
        if not obj and raise_exception:
            raise HTTPException(
                status_code=404, detail=f"{model.__name__} not found"
            )
        return obj
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch {model.__name__} by id: {str(e)}"
        )


async def delete(session: AsyncSession, instance: SQLModel) -> bool:
    """
    Delete an instance from the database.

    Args:
        session (AsyncSession): Database session.
        instance (SQLModel): Instance to delete.

    Returns:
        bool: True if deletion succeeds.

    Raises:
        HTTPException: If deletion fails.
    """
    try:
        session.delete(instance)
        await session.commit()
        return True
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to delete {type(instance).__name__}: {str(e)}"
        )
