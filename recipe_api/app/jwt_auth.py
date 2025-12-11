from jose import jwt
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException
from sqlmodel import select
from app.config import get_session
from app.models.models import Users
try:
    from recipe_api.app.jwt_auth import PyJWTError as JWTError
except Exception:
    class JWTError(Exception):
        pass

    
SECRET_KEY = "e7a45ba209ac4f630530e051ef777688"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    # include the subject if provided in data
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token



def get_current_user(token: str = Depends(oauth2_scheme), session=Depends(get_session)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Could not validate credentials")

        stmt = select(Users).where(Users.username == username)
        user = session.exec(stmt).first()
        if not user:
            raise HTTPException(status_code=401, detail='User not found')
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    except Exception:
        raise HTTPException(status_code=401, detail="Could not validate credentials")