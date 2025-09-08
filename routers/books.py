from fastapi import APIRouter,HTTPException,status,Depends
from typing import Annotated
from .auth import get_current_user,get_db,role_checker
from schemes.books import BookCreate,BookUpdate,BookDelete,BookResponse,BooksListResponse
from app.models import book
from sqlalchemy.orm import Session

router=APIRouter(prefix="/books",
                 tags=["Books"],
                 dependencies=[Depends(get_current_user)]
                 )

db_session=Annotated[Session,Depends(get_db)]
current_user_depends=Annotated[dict,Depends(get_current_user)]


def admin_or_editor_checker(current_user=Depends(get_current_user)):
    return role_checker(["admin", "editor"], current_user)

@router.get("/",
            response_model=BooksListResponse,
            status_code=status.HTTP_200_OK)
async def get_books(db:db_session):
    books=db.query(book).all()
    return {"books":books}

@router.post("/",
             status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(admin_or_editor_checker)]
            )
async def create_book(request:BookCreate,db:db_session,current_user: Annotated[dict, Depends(get_current_user)]):
    new_book=book(title=request.title,
                  author=request.author,
                  description=request.description,
                  user_id=current_user["user_id"]
                )
    db.add(new_book)
    db.commit()

@router.put("/update",
             status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(admin_or_editor_checker)]
            )
async def update_book(request:BookUpdate,db:db_session):
    book_to_update=db.query(book).filter(book.id==request.id).first()
    if not book_to_update:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Book not found")
    if book_to_update.user_id!=current_user_depends().get("user_id"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="You cannot update our other book")
    book_to_update.title=request.title,
    book_to_update.author=request.author,
    book_to_update.description=request.description
    db.commit()

@router.delete("/delete",
                status_code=status.HTTP_204_NO_CONTENT,
                dependencies=[Depends(admin_or_editor_checker)]
            )
async def delete_book(book_id:BookDelete,db:db_session):
    book_to_delete=db.query(book).filter(book.id==book_id.id).first()
    if not book_to_delete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Book not found")
    if book_to_delete.user_id!=current_user_depends().get("user_id"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="You cannot delete our other book")
    db.delete(book_to_delete)
    db.commit()

