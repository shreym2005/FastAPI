from sqlmodel import SQLModel
from datetime import datetime
from app.models.user import UserRole
#Base class
class UserBase(SQLModel):
    username: str
    email: str
    role:UserRole


#Request Body Class for User creation
class UserCreate(UserBase):
    password: str

#Converter class
class UserRead(UserBase):
    id: int
    created_at: datetime
    
    model_config = {"from_attributes": True}

#Response Body Class 
class UserResponse(SQLModel):
    status:int
    message:str
    data:UserRead