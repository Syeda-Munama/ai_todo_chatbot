from sqlmodel import SQLModel
from src.database.engine import engine
from src.models.user import User
from src.models.task import Task
from src.models.token_blacklist import TokenBlacklist

def create_db_and_tables():
    print("Creating database tables...")
    SQLModel.metadata.create_all(engine)
    print("Tables created successfully!")

if __name__ == "__main__":
    create_db_and_tables()