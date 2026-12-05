from pydantic import BaseModel, Field
from typing import Annotated
from datetime import datetime
EMAIL_REGEX = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
EmailType = Annotated[str, Field(pattern=EMAIL_REGEX, min_length=5, max_length=150)]

class UserCreate(BaseModel):
    username : str = Field(min_length=3, max_length=100)
    email : EmailType = Field(max_length=150)
    age : int = Field(ge=18, le=100)
    is_active : bool = False

class UserResponse(BaseModel):
    id : int 
    username : str
    email : EmailType
    age : int
    is_active : bool
    created_at : datetime

class UserUpdate(BaseModel):
    username : Annotated[str| None, Field(min_length=3, max_length=100)] = None
    email : Annotated[EmailType | None, Field(max_length=150)] = None
    age : Annotated[int | None, Field(ge=18)] = None
    is_active : bool | None = None