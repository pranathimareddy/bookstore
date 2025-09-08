from fastapi import APIRouter,HTTPException,status,Depends
from typing import Annotated
from .auth import get_current_user,get_db,role_checker,pwd_context
from schemes.Role_request import RoleRequest
from app.models import  User as user,RoleRequest as RoleRequestModel
from sqlalchemy.orm import Session

router=APIRouter(prefix="/users",
                 tags=["Users"],
                 dependencies=[Depends(get_current_user)])
                 
db_session=Annotated[Session,Depends(get_db)]
current_user_depends=Annotated[dict, Depends(get_current_user)]


@router.get("/me")
async def read_users_me(current_user:current_user_depends):
    return current_user


@router.put("/role_reques")
async def role_requests(role_request:RoleRequest,
                           current_user:current_user_depends,
                           db:Session=Depends(get_db)
                           ):
    existing_request = db.query(RoleRequestModel).filter(
        RoleRequestModel.user_id == current_user["user_id"],
        RoleRequestModel.approved == False
    ).first()    
    if existing_request:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="You already have a pending role request.")
    if current_user["role"] == "admin":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Admins cannot request role changes.")
    new_request = RoleRequestModel( user_id=current_user["user_id"],requested_role=role_request.requested_role)
    db.add(new_request)
    db.commit()
    db.refresh(new_request)

