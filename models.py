from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped, relationship


class Base(DeclarativeBase):
    pass 

class User(Base):
    __tablename__="users_table"
    id:Mapped[int]=mapped_column(primary_key=True)
    username:Mapped[str]=mapped_column(String(50))
    email:Mapped[str]=mapped_column(String(100))
    hashed_password:Mapped[str]=mapped_column(String(255))
    
    task:Mapped[list["Task"]]=relationship(back_populates="user")
    
class Task(Base):
    __tablename__="tasks_table"
    id:Mapped[int]=mapped_column(primary_key=True)
    title:Mapped[str]=mapped_column(String(50))
    description:Mapped[str]=mapped_column(String(100))
    
    user_id:Mapped[int]=mapped_column(ForeignKey("users_table.id"))
    
    user:Mapped["User"]=relationship(back_populates="task")
    
