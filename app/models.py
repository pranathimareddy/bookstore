from .database import Base
from sqlalchemy import Column,String,Integer,Boolean,ForeignKey
from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "users"
    id=Column(Integer,primary_key=True,index=True)
    username=Column(String,unique=True,index=True)
    email=Column(String,unique=True,index=True)
    hashed_password=Column(String)
    role=Column(String,default='user')
    role_requests = relationship("RoleRequest", back_populates="user")


class RoleRequest(Base):
    __tablename__ = "roles_requests"
    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,ForeignKey("users.id"))
    requested_role=Column(String) 
    approved = Column(Boolean, default=False, nullable=False)
    user = relationship("User", back_populates="role_requests")


class book(Base):
    __tablename__ = "books"
    id=Column(Integer,primary_key=True,index=True)
    title=Column(String,index=True)
    author=Column(String,index=True)
    description=Column(String,index=True)
    available=Column(Boolean,default=True)
    user_id=Column(Integer,ForeignKey("users.id"))