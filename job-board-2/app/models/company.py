from sqlmodel import  Field, Relationship
from typing import Optional,List,TYPE_CHECKING
from app.models import BaseTable

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.jobs import Job

class Company(BaseTable, table=True):

    name: str = Field(index=True, unique=True)
    description: Optional[str] = None
    website: Optional[str] = None

    owner_id: int = Field(foreign_key="user.id")

    employees:Optional[List["User"]] = Relationship(back_populates="company",sa_relationship_kwargs={
        "cascade": "all, delete-orphan",
        "single_parent": True
    })
    jobs: Optional[List["Job"] ]= Relationship(back_populates="company",sa_relationship_kwargs={"cascade":"all, delete-orphan"})
