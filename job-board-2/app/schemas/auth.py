from sqlmodel import SQLModel
from typing import Optional
#Response Body After Authentication
class Token(SQLModel):
    access_token: str
    token_type: str

#Request Class for User Login
class UserLogin(SQLModel):
    email:str
    password:str

class Response(SQLModel):
    status:int
    message:str
    data:Token