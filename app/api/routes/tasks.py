from fastapi import APIRouter, Depends, Path, HTTPException, status
import psycopg
from typing import Annotated

from app.db.dependencies import get_db_connection
from app.schemas.tasks import TaskCreate, TaskResponse, TaskUpdate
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

@router.get("", response_model=list[TaskResponse])
def get_tasks(connection=Depends(get_db_connection)):
    return tasks_get(connection=connection)
    

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id : int = Path(gt=0), connection=Depends(get_db_connection)):

    task = task_get(task_id=task_id, conection=connection)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return task

@router.get("/by_user/{user_id}", response_model=list[TaskResponse])
def get_by_user_id(user_id : int = Path(gt=0), connection= Depends(get_db_connection)):
    task = task_get_by_user_id(user_id=user_id, connection=connection)
    
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with userID: {user_id} not found"
        )
    return task

@router.post("", response_model=TaskResponse)
def create_task(task : TaskCreate, connection=Depends(get_db_connection)):
    try:
        task = task_create(task=task, connection=connection)
        return task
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

@router.delete("/{task_id}", response_model=TaskResponse)
def delete_task(task_id : Annotated[int, Path(gt=0)], connection= Depends(get_db_connection)):
    deleted = task_delete(task_id=task_id, conection=connection)
        
    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not Found"
        )
    return deleted