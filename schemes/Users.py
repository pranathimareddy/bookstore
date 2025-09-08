from pydantic import Field,BaseModel
class UserRequest(BaseModel):
    username:str=Field(min_length=3,max_length=20)
    email:str
    password:str
class UserResponse(BaseModel):
    id:int
    username:str
    email:str
    role:str
    class Config:
        orm_mode=True 
    