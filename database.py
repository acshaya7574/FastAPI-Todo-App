from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,Session
import os
from dotenv import load_dotenv

from models import Base


load_dotenv()
 
DB_USER:str=os.getenv("DB_USER")
DB_PWD=os.getenv("DB_PASSWORD")
DB_HOST=os.getenv("DB_HOST")
DB_PORT=os.getenv("DB_PORT")
DB_NAME=os.getenv("DB_NAME")
DATABASE_URL=f"mysql+mysqlconnector://{DB_USER}:{DB_PWD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


engine=create_engine(DATABASE_URL)

Base.metadata.create_all(engine)

SessionLocal=sessionmaker(engine)
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
