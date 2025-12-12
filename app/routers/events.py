from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import ParkingEvent
from app.schemas import ParkingEventCreate, ParkingEventUpdate, ParkingEventResponse

router = APIRouter()


@router.post("/", response_model=ParkingEventResponse)
def create_event(event: ParkingEventCreate, db: Session = Depends(get_db)):
    """Create a new parking event"""
    db_event = ParkingEvent(**event.dict())
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event


@router.get("/", response_model=List[ParkingEventResponse])
def read_events(
    skip: int = 0,
    limit: int = 100,
    user_id: int = None,
    place_id: int = None,
    db: Session = Depends(get_db)
):
    """Get all parking events, optionally filtered by user or place"""
    query = db.query(ParkingEvent)
    if user_id:
        query = query.filter(ParkingEvent.userId == user_id)
    if place_id:
        query = query.filter(ParkingEvent.placeId == place_id)
    events = query.order_by(ParkingEvent.createdAt.desc()).offset(skip).limit(limit).all()
    return events


@router.get("/{event_id}", response_model=ParkingEventResponse)
def read_event(event_id: int, db: Session = Depends(get_db)):
    """Get a specific parking event"""
    event = db.query(ParkingEvent).filter(ParkingEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Parking event not found")
    return event


@router.put("/{event_id}", response_model=ParkingEventResponse)
def update_event(event_id: int, event_update: ParkingEventUpdate, db: Session = Depends(get_db)):
    """Update a parking event"""
    event = db.query(ParkingEvent).filter(ParkingEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Parking event not found")
    
    update_data = event_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)
    
    db.commit()
    db.refresh(event)
    return event


@router.delete("/{event_id}")
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Delete a parking event"""
    event = db.query(ParkingEvent).filter(ParkingEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Parking event not found")
    
    db.delete(event)
    db.commit()
    return {"message": "Parking event deleted successfully"}

