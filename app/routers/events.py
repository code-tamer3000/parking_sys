from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List

from app.database import get_db
from app.models import ParkingEvent, ParkingPlace
from app.schemas import ParkingEventCreate, ParkingEventUpdate, ParkingEventResponse

router = APIRouter()


@router.post("/", response_model=ParkingEventResponse)
def create_event(event: ParkingEventCreate, db: Session = Depends(get_db)):
    """Create a new parking event"""
    db_event = ParkingEvent(**event.dict())
    db.add(db_event)
    db.commit()
    # Reload with relationships
    db.refresh(db_event)
    event_with_relations = db.query(ParkingEvent).options(
        joinedload(ParkingEvent.user),
        joinedload(ParkingEvent.car),
        joinedload(ParkingEvent.place).joinedload(ParkingPlace.zone)
    ).filter(ParkingEvent.id == db_event.id).first()
    return format_event_response(event_with_relations)


@router.get("/", response_model=List[ParkingEventResponse])
def read_events(
    skip: int = 0,
    limit: int = 100,
    user_id: int = None,
    place_id: int = None,
    db: Session = Depends(get_db)
):
    """Get all parking events, optionally filtered by user or place"""
    query = db.query(ParkingEvent).options(
        joinedload(ParkingEvent.user),
        joinedload(ParkingEvent.car),
        joinedload(ParkingEvent.place).joinedload(ParkingPlace.zone)
    )
    if user_id:
        query = query.filter(ParkingEvent.userId == user_id)
    if place_id:
        query = query.filter(ParkingEvent.placeId == place_id)
    events = query.order_by(ParkingEvent.createdAt.desc()).offset(skip).limit(limit).all()
    return [format_event_response(event) for event in events]


def format_event_response(event: ParkingEvent) -> dict:
    """Format event with additional user, car, and zone information"""
    event_dict = {
        "id": event.id,
        "userId": event.userId,
        "carId": event.carId,
        "placeId": event.placeId,
        "eventType": event.eventType,
        "entryTime": event.entryTime,
        "exitTime": event.exitTime,
        "duration": event.duration,
        "notes": event.notes,
        "createdAt": event.createdAt,
        "updatedAt": event.updatedAt,
        "userName": None,
        "carLicensePlate": None,
        "zoneName": None,
    }
    
    # Add user name
    if event.user:
        event_dict["userName"] = f"{event.user.firstName} {event.user.lastName}".strip()
    
    # Add car license plate
    if event.car:
        event_dict["carLicensePlate"] = event.car.licensePlate
    
    # Add zone name
    if event.place and event.place.zone:
        event_dict["zoneName"] = event.place.zone.name
    
    return event_dict


@router.get("/{event_id}", response_model=ParkingEventResponse)
def read_event(event_id: int, db: Session = Depends(get_db)):
    """Get a specific parking event"""
    event = db.query(ParkingEvent).options(
        joinedload(ParkingEvent.user),
        joinedload(ParkingEvent.car),
        joinedload(ParkingEvent.place).joinedload(ParkingPlace.zone)
    ).filter(ParkingEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Parking event not found")
    return format_event_response(event)


@router.put("/{event_id}", response_model=ParkingEventResponse)
def update_event(event_id: int, event_update: ParkingEventUpdate, db: Session = Depends(get_db)):
    """Update a parking event"""
    event = db.query(ParkingEvent).options(
        joinedload(ParkingEvent.user),
        joinedload(ParkingEvent.car),
        joinedload(ParkingEvent.place).joinedload(ParkingPlace.zone)
    ).filter(ParkingEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Parking event not found")
    
    update_data = event_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)
    
    db.commit()
    # Reload with relationships after update
    db.refresh(event)
    event_updated = db.query(ParkingEvent).options(
        joinedload(ParkingEvent.user),
        joinedload(ParkingEvent.car),
        joinedload(ParkingEvent.place).joinedload(ParkingPlace.zone)
    ).filter(ParkingEvent.id == event_id).first()
    return format_event_response(event_updated)


@router.delete("/{event_id}")
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Delete a parking event"""
    event = db.query(ParkingEvent).filter(ParkingEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Parking event not found")
    
    db.delete(event)
    db.commit()
    return {"message": "Parking event deleted successfully"}

