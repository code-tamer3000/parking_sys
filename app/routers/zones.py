from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import ParkingZone
from app.schemas import ParkingZoneCreate, ParkingZoneUpdate, ParkingZoneResponse

router = APIRouter()


@router.post("/", response_model=ParkingZoneResponse)
def create_zone(zone: ParkingZoneCreate, db: Session = Depends(get_db)):
    """Create a new parking zone"""
    db_zone = ParkingZone(**zone.dict())
    db.add(db_zone)
    db.commit()
    db.refresh(db_zone)
    return db_zone


@router.get("/", response_model=List[ParkingZoneResponse])
def read_zones(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all parking zones"""
    zones = db.query(ParkingZone).offset(skip).limit(limit).all()
    return zones


@router.get("/{zone_id}", response_model=ParkingZoneResponse)
def read_zone(zone_id: int, db: Session = Depends(get_db)):
    """Get a specific parking zone"""
    zone = db.query(ParkingZone).filter(ParkingZone.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=404, detail="Parking zone not found")
    return zone


@router.put("/{zone_id}", response_model=ParkingZoneResponse)
def update_zone(zone_id: int, zone_update: ParkingZoneUpdate, db: Session = Depends(get_db)):
    """Update a parking zone"""
    zone = db.query(ParkingZone).filter(ParkingZone.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=404, detail="Parking zone not found")
    
    update_data = zone_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(zone, field, value)
    
    db.commit()
    db.refresh(zone)
    return zone


@router.delete("/{zone_id}")
def delete_zone(zone_id: int, db: Session = Depends(get_db)):
    """Delete a parking zone"""
    zone = db.query(ParkingZone).filter(ParkingZone.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=404, detail="Parking zone not found")
    
    db.delete(zone)
    db.commit()
    return {"message": "Parking zone deleted successfully"}

