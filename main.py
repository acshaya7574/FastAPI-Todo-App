from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm,  OAuth2PasswordBearer
from sqlalchemy.orm import Session
import secrets
import jwt
from jwt.exceptions import InvalidTokenError
from datetime import datetime, timezone, timedelta


from schemas import UserSchema,TaskSchema, UserResponse
from models import User, Task
from database import get_db
from security import hash_pwd, verify_pwd

app=FastAPI()

def authenticate_user(username:str,password:str,db:Session)->bool:
    user=db.query(User).filter_by(username=username).first()
    if user is None:
        return False 
    if not verify_pwd(password,user.hashed_password):
        return False
    return True


SECRET_KEY=secrets.token_hex(32)
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

def create_token(username:str):
    PAYLOAD={ "sub":username,
              "exp":datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
            }
    token=jwt.encode(PAYLOAD,SECRET_KEY,algorithm=ALGORITHM)
    return token


@app.post("/register")
def register(user:UserSchema,db=Depends(get_db)):
    user=User(username=user.username, email=user.email, hashed_password=hash_pwd(user.password))
    user_exsist=db.query(User).filter_by(username=user.username).first()
    if user_exsist:
        raise HTTPException(status_code=400, detail="Username already exsist")
    db.add(user)
    db.commit()
    return {"username":user.username, "email":user.email}
    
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

@app.post("/todos")
def add_task(task:TaskSchema,db:Session=Depends(get_db),username:str=Depends(current_user)):
    user=db.query(User).filter_by(username=username).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    task=Task(title=task.title,description=task.description, user_id=user.id)
    db.add(task)
    db.commit()
    return {"title":task.title,"description":task.description}


@app.put("/todos/{task_id}")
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
    db.add(task)
    db.commit()
    return {"title":task.title,"description":task.description}

