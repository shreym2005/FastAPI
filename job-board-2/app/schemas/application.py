from sqlmodel import SQLModel
from datetime import datetime
from typing import Optional
from app.schemas.user import UserRead
from app.schemas.jobs import JobRead


class ApplicationBase(SQLModel):
    resume_url: Optional[str] 
    status:str="pending"
#Request Body Class for Application creation
class ApplicationCreate(ApplicationBase):

    user_id: Optional[int]
    job_id: int
    created_at: Optional[datetime] = None

#Request Body for Company Update only by recruiter
class ApplicationUpdate(SQLModel):
    status:Optional[str]=None

    model_config = {"from_attributes": True}

 
class ApplicationRead(ApplicationBase):
    id: int
    user_id: int
    job_id: int
    created_at: datetime
    

    user: Optional["UserRead"] = None
    job: Optional["JobRead"] = None

    model_config = {"from_attributes": True}
    
#Response Body Class
class ApplicationResponse(SQLModel):
    status:int
    message:str
    data:ApplicationRead

