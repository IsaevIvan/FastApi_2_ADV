from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db, Advertisement, User
from app.auth import get_current_active_user
from app.models import UserGroup


# Проверка прав для объявлений
def check_advertisement_permission(advertisement_id: int, user, db: Session):
    advertisement = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if not advertisement:
        raise HTTPException(status_code=404, detail="Advertisement not found")

    # Admin может всё
    if user.group == UserGroup.ADMIN:
        return advertisement

    # User может управлять только своими объявлениями
    if advertisement.owner_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    return advertisement


# Проверка прав для пользователей
def check_user_permission(target_user_id: int, current_user, db: Session):
    target_user = db.query(User).filter(User.id == target_user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")

    # Admin может всё
    if current_user.group == UserGroup.ADMIN:
        return target_user

    # User может управлять только собой
    if target_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    return target_user


# Зависимость для проверки admin прав
async def get_admin_user(current_user: User = Depends(get_current_active_user)):
    if current_user.group != UserGroup.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user