from datetime import datetime, timedelta
from typing import Annotated, Dict

from fastapi import APIRouter, Depends, HTTPException, status
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer

from app.database import Sessionlocal
from app.models import User as user
from schemes.Users import  UserRequest 

# ---------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------
SECRET_KEY = "f47ac10b58cc4372a5670e02b2c3d479e5c1a8b74b91f9c6ad3d98f0c7e3d9a1"
ALGORITHM = "HS256"

oauth2_bearer=OAuth2PasswordBearer(tokenUrl='auth/login')
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
router = APIRouter(prefix="/auth", tags=["auth"])

# ---------------------------------------------------------------------
# Database Dependency
# ---------------------------------------------------------------------
def get_db():
    db = Sessionlocal()
    try:
        yield db
    finally:
        db.close()

DBSession = Annotated[Session, Depends(get_db)]

# ---------------------------------------------------------------------
# Auth Helpers
# ---------------------------------------------------------------------
def authenticate_user(db: DBSession, username: str, password: str):
    """Verify user credentials."""
    user_model = db.query(user).filter(user.username == username).first()
    if not user_model or not pwd_context.verify(password, user_model.hashed_password):
        return False
    return True
async def create_access_token(username: str,user_id:int, role: str, expires_delta: int) -> str:
    """Generate a JWT access token."""
    payload = {
        "user_name": username,
        'user_id': user_id,
        "role": role,
        "exp": datetime.utcnow() + timedelta(minutes=expires_delta),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(token:Annotated[str,Depends(oauth2_bearer)]) :

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("user_name")
        user_id: int = payload.get("user_id")
        role: str = payload.get("role")
        if username is None or user_id is None or role is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
    return {"user_name": username, "user_id": user_id, "role": role}


def role_checker(required_role: list[str], current_user: Annotated[Dict, Depends(get_current_user)]):
    if current_user["role"] not in required_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation not permitted"
        )
            
# ---------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------
@router.post("/register", status_code=status.HTTP_201_CREATED)
async  def register(user_request: UserRequest, db: DBSession):
    user_model = user(
        username=user_request.username,
        email=user_request.email,
        hashed_password=pwd_context.hash(user_request.password),
    )
    db.add(user_model)
    db.commit()
    db.refresh(user_model)
@router.post("/login")
async def login( db: DBSession,form_data:OAuth2PasswordRequestForm=Depends()):
    user1=authenticate_user(db, form_data.username, form_data.password)
    if not user1:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    user_model = db.query(user).filter(user.username == form_data.username).first()
    access_token = await create_access_token(
        username=user_model.username,
        user_id=user_model.id,
        role=user_model.role,
        expires_delta=30,  # Token valid for 30 minutes
    )
    return {"access_token": access_token, "token_type": "bearer"}



