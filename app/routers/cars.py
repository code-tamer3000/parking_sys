from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List

from app.database import get_db
from app.models import Car, UserCar
from app.schemas import CarCreate, CarUpdate, CarResponse, UserCarCreate, UserCarResponse

router = APIRouter()


@router.post("/", response_model=CarResponse)
def create_car(car: CarCreate, db: Session = Depends(get_db)):
    """Create a new car"""
    # Check if license plate already exists
    db_car = db.query(Car).filter(Car.licensePlate == car.licensePlate).first()
    if db_car:
        raise HTTPException(status_code=400, detail="License plate already registered")
    
    db_car = Car(**car.dict())
    db.add(db_car)
    db.commit()
    db.refresh(db_car)
    return db_car


@router.get("/", response_model=List[CarResponse])
def read_cars(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all cars"""
    cars = db.query(Car).offset(skip).limit(limit).all()
    return cars


@router.get("/{car_id}", response_model=CarResponse)
def read_car(car_id: int, db: Session = Depends(get_db)):
    """Get a specific car"""
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found")
    return car


@router.put("/{car_id}", response_model=CarResponse)
def update_car(car_id: int, car_update: CarUpdate, db: Session = Depends(get_db)):
    """Update a car"""
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found")
    
    update_data = car_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(car, field, value)
    
    db.commit()
    db.refresh(car)
    return car


@router.delete("/{car_id}")
def delete_car(car_id: int, db: Session = Depends(get_db)):
    """Delete a car"""
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found")
    
    db.delete(car)
    db.commit()
    return {"message": "Car deleted successfully"}


@router.post("/user-cars", response_model=UserCarResponse)
def create_user_car(user_car: UserCarCreate, db: Session = Depends(get_db)):
    """Associate a car with a user"""
    # If setting as primary, unset other primary cars for this user
    if user_car.isPrimary:
        db.query(UserCar).filter(
            UserCar.userId == user_car.userId,
            UserCar.isPrimary == True
        ).update({"isPrimary": False})
    
    db_user_car = UserCar(**user_car.dict())
    db.add(db_user_car)
    db.commit()
    db.refresh(db_user_car)
    return db_user_car


@router.get("/user-cars/{user_id}", response_model=List[CarResponse])
def get_user_cars(user_id: int, db: Session = Depends(get_db)):
    """Get all cars for a user"""
    user_cars = db.query(UserCar).options(
        joinedload(UserCar.car)
    ).filter(UserCar.userId == user_id).all()
    
    # Extract Car objects from UserCar relationships
    cars = [user_car.car for user_car in user_cars if user_car.car]
    return cars

