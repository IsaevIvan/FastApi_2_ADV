from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import JWTError, jwt

from app.database import create_tables, get_db, User
from app.models import LoginRequest, Token
from app.auth import create_access_token
from app.routers import advertisements, users

app = FastAPI(title="Advertisement Service", version="2.0.0")


# Создаем таблицы при запуске
@app.on_event("startup")
def startup():
    create_tables()


# Роут для логина
@app.post("/login", response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.username == login_data.username,
        User.is_active == True
    ).first()

    if not user or not user.check_password(login_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token({
        "user_id": user.id,
        "username": user.username,
        "group": user.group
    })

    return {"access_token": access_token, "token_type": "bearer"}


# Подключаем роутеры
app.include_router(advertisements.router)
app.include_router(users.router)


@app.get("/")
def root():
    return {"message": "Advertisement Service API with Authentication"}