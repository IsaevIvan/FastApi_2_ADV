from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db, User
from app.models import UserCreate, UserResponse, UserUpdate
from app.auth import get_current_active_user
from app.dependencies import check_user_permission

router = APIRouter(prefix="/user", tags=["users"])


@router.post("/", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # Проверяем, существует ли пользователь
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username already registered"
        )

    db_user = User(
        username=user.username,
        group=user.group
    )
    db_user.set_password(user.password)

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
        user_id: int,
        db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(
        user_id: int,
        user_data: UserUpdate,
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
):
    target_user = check_user_permission(user_id, current_user, db)

    update_data = user_data.model_dump(exclude_unset=True)

    if "username" in update_data:
        # Проверяем, не занят ли новый username
        if update_data["username"] != target_user.username:
            existing_user = db.query(User).filter(
                User.username == update_data["username"],
                User.id != user_id
            ).first()
            if existing_user:
                raise HTTPException(
                    status_code=400,
                    detail="Username already taken"
                )
        target_user.username = update_data["username"]

    if "password" in update_data and update_data["password"]:
        target_user.set_password(update_data["password"])

    if "group" in update_data and current_user.group == "admin":
        target_user.group = update_data["group"]

    db.commit()
    db.refresh(target_user)
    return target_user


@router.delete("/{user_id}", status_code=204)
def delete_user(
        user_id: int,
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
):
    target_user = check_user_permission(user_id, current_user, db)

    # Для admin - полное удаление, для user - деактивация
    if current_user.group == "admin":
        db.delete(target_user)
    else:
        target_user.is_active = False

    db.commit()
    return