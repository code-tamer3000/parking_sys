from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Sensor
from app.schemas import SensorCreate, SensorUpdate, SensorResponse

router = APIRouter()


@router.post("/", response_model=SensorResponse)
def create_sensor(sensor: SensorCreate, db: Session = Depends(get_db)):
    """Create a new sensor"""
    # Check if sensor code already exists
    db_sensor = db.query(Sensor).filter(Sensor.sensorCode == sensor.sensorCode).first()
    if db_sensor:
        raise HTTPException(status_code=400, detail="Sensor code already exists")
    
    db_sensor = Sensor(**sensor.dict())
    db.add(db_sensor)
    db.commit()
    db.refresh(db_sensor)
    return db_sensor


@router.get("/", response_model=List[SensorResponse])
def read_sensors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all sensors"""
    sensors = db.query(Sensor).offset(skip).limit(limit).all()
    return sensors


@router.get("/{sensor_id}", response_model=SensorResponse)
def read_sensor(sensor_id: int, db: Session = Depends(get_db)):
    """Get a specific sensor"""
    sensor = db.query(Sensor).filter(Sensor.id == sensor_id).first()
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    return sensor


@router.get("/code/{sensor_code}", response_model=SensorResponse)
def read_sensor_by_code(sensor_code: str, db: Session = Depends(get_db)):
    """Get a sensor by its code"""
    sensor = db.query(Sensor).filter(Sensor.sensorCode == sensor_code).first()
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    return sensor


@router.put("/{sensor_id}", response_model=SensorResponse)
def update_sensor(sensor_id: int, sensor_update: SensorUpdate, db: Session = Depends(get_db)):
    """Update a sensor"""
    sensor = db.query(Sensor).filter(Sensor.id == sensor_id).first()
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    
    update_data = sensor_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(sensor, field, value)
    
    db.commit()
    db.refresh(sensor)
    return sensor


@router.delete("/{sensor_id}")
def delete_sensor(sensor_id: int, db: Session = Depends(get_db)):
    """Delete a sensor"""
    sensor = db.query(Sensor).filter(Sensor.id == sensor_id).first()
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    
    db.delete(sensor)
    db.commit()
    return {"message": "Sensor deleted successfully"}

