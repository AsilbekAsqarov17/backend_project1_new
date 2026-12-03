from pydantic import BaseModel, Field
from typing import Annotated, Literal
from datetime import datetime
class TaskCreate(BaseModel):
    title : str = Field(min_length=3, max_length=125)
    description : Annotated[str | None, Field(max_length=250)] = None
    priority : Literal[1, 2, 3, 4, 5]
    completed : bool = False
    user_id : int = Field(gt=0)

class TaskResponse(BaseModel):
    id : int 
    title : str
    description : str | None
    priority : int
    completed  : bool = False
    user_id : int
    created_at : datetime

class TaskUpdate(BaseModel):
    title : Annotated[str | None, Field(min_length=3,max_length=125)] = None
    description : Annotated[str | None, Field(max_length=250)] = None
    priority : Literal[1,2, 3, 4, 5] = None
    completed : bool | None = None
    user_id : Annotated[int | None, Field(gt=0)] = None

class PaginatedTasksResponse(BaseModel):
    items: list[TaskResponse]
    total: int
    limit: int
    offset: int