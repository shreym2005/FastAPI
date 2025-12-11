from app.password import hash_pwd, verify_pwd
from app.jwt_auth import create_access_token
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from app.config import get_session
from app.models.models import Users
from app.schemas.schemas import UserCreate, UserRead, Token

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, session: Session = Depends(get_session)):
    # check if username already exists
    stmt = select(Users).where(Users.username == user.username)
    existing_user = session.exec(stmt).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

    # hash the password
    hashed_pwd = hash_pwd(user.password)

    # create user
    db_user = Users(username=user.username, hashed_password=hashed_pwd)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    return UserRead(username=db_user.username)


@router.post("/login", response_model=Token, status_code=status.HTTP_200_OK)
def login_user(user: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    # find user by username
    stmt = select(Users).where(Users.username == user.username)
    db_user = session.exec(stmt).first()

    # verify credentials
    if not db_user or not verify_pwd(user.password, db_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    # generate token
    access_token = create_access_token(data={"sub": db_user.username})

    return Token(access_token=access_token, token_type="bearer", username=db_user.username)
