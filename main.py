from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm,  OAuth2PasswordBearer
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv
import jwt
from jwt.exceptions import InvalidTokenError
from datetime import datetime, timezone, timedelta


from schemas import UserSchema,TaskSchema, UserResponse, TaskResponse
from models import User, Task
from database import get_db
from security import hash_pwd, verify_pwd

app=FastAPI(title="ToDoList")

def authenticate_user(username:str,password:str,db:Session)->bool:
    user=db.query(User).filter_by(username=username).first()
    if user is None:
        return False 
    if not verify_pwd(password,user.hashed_password):
        return False
    return True

load_dotenv()

SECRET_KEY=os.getenv("SECRET_KEY")
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

def create_token(username:str):
    PAYLOAD={ "sub":username,
              "exp":datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
            }
    token=jwt.encode(PAYLOAD,SECRET_KEY,algorithm=ALGORITHM)
    return token


@app.post("/register", response_model=UserResponse)
def register(registeruser:UserSchema,db=Depends(get_db)):
    user=User(username=registeruser.username, email=registeruser.email, hashed_password=hash_pwd(registeruser.password))
    user_exsist=db.query(User).filter_by(username=user.username).first()
    email_exsist=db.query(User).filter_by(email=user.email).first()
    if user_exsist or email_exsist :
        raise HTTPException(status_code=400, detail="User already exsist")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
    
@app.post("/login")
def login(form:OAuth2PasswordRequestForm=Depends(),db:Session=Depends(get_db)):
    username:str=form.username
    password:str=form.password
    if not authenticate_user(username,password,db):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token=create_token(username)
    return {"access_token":token, "token_type":"bearer"}

oauth_scheme=OAuth2PasswordBearer(tokenUrl="/login")
def current_user(token:str=Depends(oauth_scheme)):
    credentialerror=HTTPException(status_code=401, detail="could not validate credentials")
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
    except InvalidTokenError:
        raise credentialerror
    username=payload.get("sub")
    if username is None:
        raise credentialerror 
    return username

@app.post("/todos",response_model=TaskResponse)
def add_task(task:TaskSchema,db:Session=Depends(get_db),username:str=Depends(current_user)):
    user=db.query(User).filter_by(username=username).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    task=Task(title=task.title,description=task.description, user_id=user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.put("/todos/update/{task_id}",response_model=TaskResponse)
def update_task(task_id:int,updatetask:TaskSchema,db:Session=Depends(get_db),username:str=Depends(current_user)):
    user=db.query(User).filter_by(username=username).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    task=db.query(Task).filter_by(id=task_id).first()
    if task is None:
        raise  HTTPException(status_code=404, detail="Task not found")
    if task.user_id != user.id:
        raise HTTPException(status_code=403, detail="Access forbidden")
    task.title=updatetask.title
    task.description=updatetask.description
    db.commit()
    return task
@app.get("/todos/read",response_model=list[TaskResponse])
def read_task(db:Session=Depends(get_db), username:str=Depends(current_user)):
    user=db.query(User).filter_by(username=username).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    tasks=db.query(Task).filter_by(user_id=user.id).all()
    return tasks

@app.get("/todos/read/{task_id}",response_model=TaskResponse)
def read_task_by_id(task_id:int,db:Session=Depends(get_db),username:str=Depends(current_user)):
    user=db.query(User).filter_by(username=username).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    task=db.query(Task).filter_by(id=task_id,user_id=user.id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.delete("/todos/delete/{task_id}")
def delete_task(task_id:int,db:Session=Depends(get_db), username:str=Depends(current_user)):
    user=db.query(User).filter_by(username=username).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    task=db.query(Task).filter_by(id=task_id,user_id=user.id).first()
    if task is None:
        raise  HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}  

 
