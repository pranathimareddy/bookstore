from fastapi import APIRouter, HTTPException, status, Depends
from typing import Annotated
from .auth import get_current_user, get_db, role_checker
from app.models import User as user, RoleRequest as RoleRequestModel
from sqlalchemy.orm import Session
from schemes.Users import UserResponse

def admin_checker(current_user=Depends(get_current_user)):
    return role_checker(["admin"], current_user)

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(admin_checker)]
)

@router.get("/users", response_model=list[UserResponse])
def get_all_users(db:Annotated[Session,Depends(get_db)]):
    users=db.query(user).all()
    return users

@router.get("/role-requests")
def get_role_requests(db: Annotated[Session, Depends(get_db)]):
    requests = db.query(RoleRequestModel).filter(RoleRequestModel.approved == False).all()
    return requests
 

@router.post("/role-requests/{request_id}/approve")
def approve_role_request(request_id: int, db: Annotated[Session, Depends(get_db)]):
    role_request = db.query(RoleRequestModel).filter(RoleRequestModel.id == request_id).first()
    if not role_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role request not found")

    if role_request.approved:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role request already approved")

    user_to_update = db.query(user).filter(user.id == role_request.user_id).first()
    if not user_to_update:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    user_to_update.role = role_request.requested_role
    db.add(user_to_update)

    role_request.approved = True
    db.add(role_request)

    db.commit()
    

