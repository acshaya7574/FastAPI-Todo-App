from pydantic import BaseModel, EmailStr, Field,ConfigDict

class UserSchema(BaseModel):
    username:str=Field(min_length=5, max_length=50)
    email:EmailStr
    password:str=Field(min_length=8)
    
class TaskSchema(BaseModel):
    title:str=Field(min_length=2,max_length=50)
    description:str=Field(min_length=2,max_length=100)
    
class UserResponse(BaseModel):
    username:str
    email:EmailStr
    
    model_config=ConfigDict(from_attributes=True)
    
class TaskResponse(BaseModel):
    title:str
    description:str
    
    model_config=ConfigDict(from_attributes=True)