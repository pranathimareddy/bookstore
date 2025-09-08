from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Literal, Optional, Union, List

from app.database import Sessionlocal
from app.models import book as BookModel
from schemes.books import RequestBook, BookResponse

router = APIRouter(prefix="/bookk", tags=["Bookk"])


def get_db():
    db = Sessionlocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=Union[BookResponse, List[BookResponse], dict])
def book_operations(
    action: Literal["create", "update", "delete", "get", "get_all"], 
    book:RequestBook,  
    db: Session = Depends(get_db),
):
   
    if action == "create":
        if  not book.create:
            raise HTTPException(status_code=400, detail="BookCreate data required")
        new_book = BookModel(**book.create.dict())
        db.add(new_book)
        db.commit()
        db.refresh(new_book)
        return new_book

    if action == "get_all":
        return db.query(BookModel).all()

    if action == "get":
        if  not book.get:
            raise HTTPException(status_code=400, detail="BookGet data required")
        book_model = db.query(BookModel).filter(BookModel.id == book.get.id).first()
        if not book_model:
            raise HTTPException(status_code=404, detail="Book not found")
        return book_model

    if action == "update":
        if  not book.update :
            raise HTTPException(status_code=400, detail="BookUpdate data required")
        book_model = db.query(BookModel).filter(BookModel.id == book.update.id).first()
        if not book_model:
            raise HTTPException(status_code=404, detail="Book not found")
        for var, value in vars(book.update).items():
            if value is not None and var != "id":
                setattr(book_model, var, value)
        db.commit()
        db.refresh(book_model)
        return book_model
    
    if action == "delete":
        if not book.delete :
            raise HTTPException(status_code=400, detail="BookDelete data required")
        book_model = db.query(BookModel).filter(BookModel.id == book.delete.id).first()
        if not book_model:
            raise HTTPException(status_code=404, detail="Book not found")
        db.delete(book_model)
        db.commit()
        return {"detail": "Book deleted"}

    raise HTTPException(status_code=400, detail="Invalid action")
