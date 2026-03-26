from sqlalchemy import Column, Integer, String, Boolean
from app.models.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    full_name = Column(String)
    email = Column(String, unique=True)
    hashed_password = Column(String)
    role = Column(String, default="employee")
    department = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)