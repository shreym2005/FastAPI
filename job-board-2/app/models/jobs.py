from sqlmodel import Field, Relationship
from typing import Optional,List
from app.models.base import BaseTable
from app.models.company import Company
from app.models.application import Application

class Job(BaseTable, table=True):
    
    title: str
    description: Optional[str] = None
    type: Optional[str] = None
    location: Optional[str] = None
    salary: Optional[float] = None
    is_active: bool = Field(default=True)
    tag: Optional[str] = None

    # Relationships :Job->Company:Many to One
    company_id: int = Field(foreign_key="company.id",ondelete="CASCADE")
    company: Optional["Company"] = Relationship(back_populates="jobs",
                                                sa_relationship_kwargs={"foreign_keys":"[Job.company_id]"})

    #Relationships :Job->Application:One to Many
    applications: Optional[List["Application"]] = Relationship(back_populates="job",sa_relationship_kwargs={"cascade":"all, delete-orphan"})
