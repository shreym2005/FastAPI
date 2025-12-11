from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List

from app.config import get_session
from app.models.models import Recipes
from app.schemas.schemas import RecipeCreate, RecipeRead, RecipeUpdate
from app.jwt_auth import get_current_user

router = APIRouter(prefix="/recipes", tags=["recipes"])


@router.post("/", response_model=RecipeRead, status_code=status.HTTP_201_CREATED)
def create_recipe(
    recipe: RecipeCreate,
    user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # check if a recipe with same title exists for this user
    stmt = select(Recipes).where(
        Recipes.title == recipe.title,
        Recipes.user_id == user.id
    )
    existing = session.exec(stmt).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Recipe with this title already exists"
        )

    # add user id to data
    data = recipe.model_dump()
    data["user_id"] = user.id

    # create recipe
    db_recipe = Recipes(**data)
    session.add(db_recipe)
    session.commit()
    session.refresh(db_recipe)

    return db_recipe


@router.get("/", response_model=List[RecipeRead], status_code=status.HTTP_200_OK)
def read_recipes(
    user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # fetch recipes for the logged-in user
    stmt = select(Recipes).where(Recipes.user_id == user.id)
    return session.exec(stmt).all()


@router.put("/{recipe_id}", response_model=RecipeRead, status_code=status.HTTP_200_OK)
def update_recipe(
    recipe_id: int,
    recipe: RecipeUpdate,
    user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # fetch recipe by id and user
    stmt = select(Recipes).where(
        Recipes.id == recipe_id,
        Recipes.user_id == user.id
    )
    db_recipe = session.exec(stmt).first()

    if not db_recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")

    # update only provided fields
    update_data = recipe.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_recipe, key, value)

    session.add(db_recipe)
    session.commit()
    session.refresh(db_recipe)

    return db_recipe


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(
    recipe_id: int,
    user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # fetch recipe by id and user
    stmt = select(Recipes).where(
        Recipes.id == recipe_id,
        Recipes.user_id == user.id
    )
    db_recipe = session.exec(stmt).first()

    if not db_recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")

    # delete recipe
    session.delete(db_recipe)
    session.commit()

    return {"message": f"Recipe {recipe_id} deleted"}
