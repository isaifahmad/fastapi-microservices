from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine 
from app.core.config import DATABASE_URL

db_engine = create_engine(DATABASE_URL)
db_session = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)

def get_db_session(): 
    database_session = db_session() 
    try:
        yield database_session
    finally:
        database_session.close() 