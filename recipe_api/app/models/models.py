from sqlmodel import SQLModel, Field
from typing import Optional


class Users(SQLModel, table=True):
    __tablename__ = "users"
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str
    email: Optional[str] = None
    hashed_password: str



class Recipes(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    ingredients: str
    instructions: str
    user_id: int = Field(foreign_key="users.id")

    