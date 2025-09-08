from fastapi import FastAPI
from routers import auth,books,users,admin,bookk
from .database import engine,Base

app=FastAPI()
Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(books.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(bookk.router)

