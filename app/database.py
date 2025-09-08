from sqlalchemy import create_engine
from  sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "postgresql+psycopg2://postgres:1234@localhost:5432/bookstore"

engine=create_engine(DATABASE_URL)
Base=declarative_base()
Sessionlocal=sessionmaker(bind=engine)
