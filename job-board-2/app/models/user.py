from sqlmodel import Field, Relationship,SQLModel
import enum
from typing import Optional,List,TYPE_CHECKING
from app.models.base import BaseTable
from app.models.company import Company
from app.models.application import Application

class UserRole(str,enum.Enum):
    ADMIN = "admin"
    RECRUITER = "recruiter"
    JOBSEEKER = "jobseeker"

#User Table :Jobseeker or Recruiter
class User(BaseTable, table=True):

    username: str = Field(index=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str
    role:UserRole=Field(default=UserRole.JOBSEEKER)
    company: Optional["Company"] = Relationship(back_populates="employees",sa_relationship_kwargs={"cascade":"all, delete-orphan","single_parent":"True"})

    applications: Optional[List["Application"]] = Relationship(back_populates="user",sa_relationship_kwargs={"cascade":"all, delete-orphan"})