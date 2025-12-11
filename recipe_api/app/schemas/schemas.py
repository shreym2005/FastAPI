from sqlmodel import SQLModel, Field
from typing import Optional 

class RecipeCreate(SQLModel):
    title: str
    ingredients: str
    instructions: str
    

class RecipeRead(SQLModel):
    id: int
    title: str
    ingredients: str
    instructions: str
    user_id: int
    model_config = {
        "from_attributes": True
    }

class RecipeUpdate(SQLModel):
    title: Optional[str] = None
    ingredients: Optional[str] = None
    instructions: Optional[str] = None

class UserCreate(SQLModel):
    username: str
    password: str
class UserRead(SQLModel):
    username: str

class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"
    username: str
