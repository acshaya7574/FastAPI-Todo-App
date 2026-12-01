from pydantic import BaseModel, EmailStr, Field

class UserSchema(BaseModel):
    username:str=Field(min_length=5, max_length=50)
    email:EmailStr
    password:str=Field(min_length=8)
    
class TaskSchema(BaseModel):
    title:str=Field(min_length=2,max_length=50)
    description:str=Field(min_length=2,max_length=100)
    
class UserResponse(BaseModel):
    username:str=Field(min_length=5, max_length=50)
    email:EmailStr