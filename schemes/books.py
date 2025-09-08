
from pydantic import BaseModel
from typing import Optional,List

class BookCreate(BaseModel):
    title: str
    author: str
    description: str

class BookUpdate(BaseModel):
    id: int
    title: Optional[str] = None
    author: Optional[str] = None
    description: Optional[str] = None

class BookDelete(BaseModel):
    id: int


class BookGet(BaseModel):
    id: int


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    description: Optional[str] = None
    class Config:
        orm_mode = True 

class BooksListResponse(BaseModel):
    books: List[BookResponse]

class RequestBook(BaseModel):
    update : Optional[BookUpdate] = None
    create : Optional[BookCreate] = None
    get : Optional[BookGet] = None
    delete : Optional[BookDelete] = None
    class Config:
        orm_mode = True