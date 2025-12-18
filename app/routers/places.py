from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import ParkingPlace, ParkingEvent
from app.schemas import ParkingPlaceCreate, ParkingPlaceUpdate, ParkingPlaceResponse, ParkingPlaceWithDevicesResponse

router = APIRouter()


@router.post("/", response_model=ParkingPlaceResponse)
def create_place(place: ParkingPlaceCreate, db: Session = Depends(get_db)):
    """Create a new parking place"""
    db_place = ParkingPlace(**place.dict())
    db.add(db_place)
    db.commit()
    db.refresh(db_place)
    return db_place


@router.get("/", response_model=List[ParkingPlaceResponse])
def read_places(skip: int = 0, limit: int = 100, zone_id: int = None, db: Session = Depends(get_db)):
    """Get all parking places, optionally filtered by zone"""
    query = db.query(ParkingPlace)
    if zone_id:
        query = query.filter(ParkingPlace.zoneId == zone_id)
    places = query.offset(skip).limit(limit).all()
    
    # Check for active events to determine occupancy (not using isReserved anymore)
    for place in places:
        active_event = db.query(ParkingEvent).filter(
            ParkingEvent.placeId == place.id,
            ParkingEvent.exitTime.is_(None)
        ).first()
        # Set isReserved based on active events for backward compatibility with frontend
        place.isReserved = active_event is not None
    
    return places


@router.get("/with-devices/", response_model=List[ParkingPlaceWithDevicesResponse])
def read_places_with_devices(skip: int = 0, limit: int = 100, zone_id: int = None, db: Session = Depends(get_db)):
    """Get all parking places with sensor and camera information"""
    query = db.query(ParkingPlace)
    if zone_id:
        query = query.filter(ParkingPlace.zoneId == zone_id)
    places = query.offset(skip).limit(limit).all()
    
    # Check for active events to determine occupancy (not using isReserved anymore)
    for place in places:
        active_event = db.query(ParkingEvent).filter(
            ParkingEvent.placeId == place.id,
            ParkingEvent.exitTime.is_(None)
        ).first()
        # Set isReserved based on active events for backward compatibility with frontend
        place.isReserved = active_event is not None
    
    return places


@router.get("/{place_id}", response_model=ParkingPlaceResponse)
def read_place(place_id: int, db: Session = Depends(get_db)):
    """Get a specific parking place"""
    place = db.query(ParkingPlace).filter(ParkingPlace.id == place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="Parking place not found")
    return place


@router.put("/{place_id}", response_model=ParkingPlaceResponse)
def update_place(place_id: int, place_update: ParkingPlaceUpdate, db: Session = Depends(get_db)):
    """Update a parking place"""
    place = db.query(ParkingPlace).filter(ParkingPlace.id == place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="Parking place not found")
    
    update_data = place_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(place, field, value)
    
    db.commit()
    db.refresh(place)
    return place


@router.delete("/{place_id}")
def delete_place(place_id: int, db: Session = Depends(get_db)):
    """Delete a parking place"""
    place = db.query(ParkingPlace).filter(ParkingPlace.id == place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="Parking place not found")
    
    db.delete(place)
    db.commit()
    return {"message": "Parking place deleted successfully"}

