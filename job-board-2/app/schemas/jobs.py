from sqlmodel import SQLModel
from datetime import datetime
from typing import Optional,List
#Base class
class JobBase(SQLModel):
    title: str
    description: Optional[str] = None
    location: Optional[str] = None  
    type: Optional[str] = None
    salary: Optional[int] = None
    tag: Optional[str] = None

#Request Body Class for Job creation
class JobCreate(JobBase):
    company_id: int
    created_at: Optional[datetime] = None

#Request Body for Company Update
class JobUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    type: Optional[str] = None
    salary: Optional[int] = None
    tag:Optional[str] = None
    is_active: Optional[bool] = None

    model_config = {"from_attributes": True}

#Converter class
class JobRead(JobBase):
    id: int
    company_id: int
    created_at: datetime

    model_config = {"from_attributes": True}
#Response Body Class 
class JobResponse(SQLModel):
    status:int
    message:str
    data:JobRead

#List Response Body Class
class JobResponses(SQLModel):
    status:int
    message:str
    data:List["JobRead"]



