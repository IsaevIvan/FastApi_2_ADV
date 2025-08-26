from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database import get_db, Advertisement
from app.models import AdvertisementCreate, AdvertisementResponse, AdvertisementUpdate
from app.auth import get_current_active_user
from app.dependencies import check_advertisement_permission

router = APIRouter(prefix="/advertisement", tags=["advertisements"])


@router.post("/", response_model=AdvertisementResponse, status_code=201)
def create_advertisement(
        advertisement: AdvertisementCreate,
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
):
    db_advertisement = Advertisement(
        **advertisement.model_dump(),
        owner_id=current_user.id
    )
    db.add(db_advertisement)
    db.commit()
    db.refresh(db_advertisement)
    return db_advertisement


@router.get("/{advertisement_id}", response_model=AdvertisementResponse)
def get_advertisement(advertisement_id: int, db: Session = Depends(get_db)):
    advertisement = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if not advertisement:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return advertisement


@router.patch("/{advertisement_id}", response_model=AdvertisementResponse)
def update_advertisement(
        advertisement_id: int,
        advertisement_data: AdvertisementUpdate,
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
):
    advertisement = check_advertisement_permission(advertisement_id, current_user, db)

    update_data = advertisement_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(advertisement, key, value)

    db.commit()
    db.refresh(advertisement)
    return advertisement


@router.delete("/{advertisement_id}", status_code=204)
def delete_advertisement(
        advertisement_id: int,
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
):
    advertisement = check_advertisement_permission(advertisement_id, current_user, db)

    db.delete(advertisement)
    db.commit()
    return


@router.get("/", response_model=List[AdvertisementResponse])
def search_advertisements(
        title: Optional[str] = None,
        author: Optional[str] = None,
        min_price: Optional[float] = Query(None, gt=0),
        max_price: Optional[float] = Query(None, gt=0),
        db: Session = Depends(get_db)
):
    query = db.query(Advertisement)

    if title:
        query = query.filter(Advertisement.title.ilike(f"%{title}%"))
    if author:
        query = query.filter(Advertisement.author.ilike(f"%{author}%"))
    if min_price:
        query = query.filter(Advertisement.price >= min_price)
    if max_price:
        query = query.filter(Advertisement.price <= max_price)

    return query.order_by(Advertisement.created_at.desc()).all()