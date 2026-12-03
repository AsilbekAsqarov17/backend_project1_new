from fastapi import APIRouter, Depends, Path, HTTPException, status, Query
import psycopg
from typing import Annotated

from app.db.dependencies import get_db_connection
from app.schemas.tasks import TaskCreate, TaskResponse, TaskUpdate, PaginatedTasksResponse
from app.repositories.tasks import(
    tasks_get,
    task_get,
    task_get_by_user_id,
    task_create,
    task_replace,
    task_update,
    task_delete
)
router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)

@router.get("", response_model=PaginatedTasksResponse, status_code=status.HTTP_200_OK)
def get_tasks(
    completed : Annotated[bool |None , Query()] = None,
    priority : Annotated[int | None, Query(ge=1, le=5)] = None, 
    user_id : Annotated[int | None, Query(gt=0)] = None,
    page : Annotated[int, Query(gt=0)] = 1,
    connection=Depends(get_db_connection)):

    return tasks_get(
        connection,
        completed = completed,
        priority=priority,
        user_id=user_id,
        page=page
        )
    

@router.get("/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK)
def get_task(task_id : int = Path(gt=0), connection=Depends(get_db_connection)):

    task = task_get(task_id=task_id, conection=connection)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return task

@router.get("/by_user/{user_id}", response_model=list[TaskResponse],status_code=status.HTTP_200_OK)
def get_by_user_id(user_id : int = Path(gt=0), connection= Depends(get_db_connection)):
    task = task_get_by_user_id(user_id=user_id, connection=connection)
    
    return task

@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task : TaskCreate, connection=Depends(get_db_connection)):
    try:
        created_task = task_create(task=task, connection=connection)
        return created_task
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not Found"
        )

@router.put("/{task_id}",response_model=TaskResponse)
def replace_task(task_id : Annotated[int ,Path(gt=0)], 
    task : TaskCreate, 
    connection=Depends(get_db_connection)):

    try:
        replaced = task_replace(task_id=task_id, task=task, connection=connection)
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="ForeignKeyViolation"
        )
    if replaced is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
    return replaced

@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(task_id : Annotated[int, Path(gt=0)], task : TaskUpdate, conneciton=Depends(get_db_connection)):
    
    try:
        updated = task_update(task_id=task_id, task=task, connection=conneciton)
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="ForeignKeyViolation"
        )
    if updated is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
    return updated

@router.delete("/{task_id}", response_model=TaskResponse,status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id : Annotated[int, Path(gt=0)], connection= Depends(get_db_connection)):
    deleted = task_delete(task_id=task_id, conection=connection)
        
    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not Found"
        )
    return deleted