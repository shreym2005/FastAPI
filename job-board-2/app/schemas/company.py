from sqlmodel import SQLModel
from datetime import datetime
from typing import Optional,List

#Base class
class CompanyBase(SQLModel):
    name: str
    description: Optional[str] = None
    website: Optional[str] = None

#Request Body Class for Company creation
class CompanyCreate(CompanyBase):
    owner_id: Optional[int] = None 
    created_at: Optional[datetime] = None
    

#Request Body for Company Update
class CompanyUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    owner_id: Optional[int] = None 
    model_config = {"from_attributes": True}

#Converter class
class CompanyRead(CompanyBase):
    id: int
    owner_id: int
    created_at: datetime
    
    model_config = {"from_attributes": True}

#Response Body Class 
class CompanyResponse(SQLModel):
    status:int
    message:str
    data:CompanyRead
    

