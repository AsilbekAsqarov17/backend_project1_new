from fastapi import APIRouter, Depends, HTTPException, Path, status
from app.db.dependencies import get_db_connection
from typing import Annotated
import psycopg
from app.schemas.users import UserCreate, UserResponse, UserUpdate
from app.repositories.users import (
    users_get,
    user_get,
    user_create,
    user_replace,
    user_update,
    user_delete
    )
router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("",response_model=list[UserResponse])
def get_users(connection=Depends(get_db_connection)):
    return users_get(connection)

   

@router.get("/{user_id}",response_model=UserResponse)
def get_users_id(user_id : Annotated[int, Path(gt=0) ], connection=Depends(get_db_connection)):
    user = user_get(user_id=user_id, connection= connection)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found!"
        )

    return user

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user : UserCreate, connection=Depends(get_db_connection)):

    try:
        return user_create(user=user, connection=connection)
    except psycopg.errors.UniqueViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or Email already exist",
        )
    except psycopg.errors.CheckViolation:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid field value (e.g., age constraint failed)",
        )

@router.put("/{user_id}", response_model=UserResponse)
def replace_user(user_id : int, user : UserCreate, connection = Depends(get_db_connection)):

    try:
        replaced = user_replace(user_id=user_id, user=user, connection=connection)
    except psycopg.errors.UniqueViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or Email already exist",
        )

    if replaced is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not Found")
    return replaced

@router.patch("/{user_id}", response_model=UserResponse)
def update_user(user_id : Annotated[int, Path(gt=0)], user : UserUpdate, connection=Depends(get_db_connection)):

    try:
        updated = user_update(user_id=user_id, user=user, connection=connection)
    except psycopg.errors.UniqueViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or Email already exist"
        )

    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return updated

@router.delete("/{user_id}", response_model=UserResponse, status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id : int , connection=Depends(get_db_connection)):
    user = user_delete(user_id=user_id, connection=connection)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
    )
    return user