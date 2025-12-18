import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List
from datetime import datetime, timezone, timedelta

from app.database import get_db
from app.models import User, UserCar
from app.schemas import UserCreate, UserUpdate, UserResponse, CarResponse
from app.websocket import active_users

router = APIRouter()


def get_password_hash(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user"""
    # Check if username or email already exists
    db_user = db.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username or email already registered")
    
    hashed_password = get_password_hash(user.password)
    db_user = User(**user.dict(exclude={"password"}), password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    # Reload with relationships
    user_with_cars = db.query(User).options(
        joinedload(User.user_cars).joinedload(UserCar.car)
    ).filter(User.id == db_user.id).first()
    return format_user_response(user_with_cars)


@router.get("/", response_model=List[UserResponse])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all users"""
    users = db.query(User).options(
        joinedload(User.user_cars).joinedload(UserCar.car)
    ).offset(skip).limit(limit).all()
    print(f"📋 Запрос списка пользователей: найдено {len(users)} пользователей", flush=True)
    print(f"📋 Активные пользователи в active_users: {list(active_users.keys())}", flush=True)
    return [format_user_response(user) for user in users]


@router.get("/{user_id}", response_model=UserResponse)
def read_user(user_id: int, db: Session = Depends(get_db)):
    """Get a specific user"""
    user = db.query(User).options(
        joinedload(User.user_cars).joinedload(UserCar.car)
    ).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return format_user_response(user)


def format_user_response(user: User) -> dict:
    """Format user with cars list and online status"""
    # Check if user is online (has active WebSocket connection)
    is_online = False
    if user.id in active_users:
        last_activity = active_users[user.id]
        # Consider user online if last activity was within last 5 minutes (increased from 2)
        time_diff = datetime.now(timezone.utc) - last_activity
        if time_diff < timedelta(minutes=5):
            is_online = True
        # Debug logging
        print(f"🔍 User {user.id} ({user.username}): last_activity={last_activity}, time_diff={time_diff.total_seconds():.1f}s, is_online={is_online}", flush=True)
    else:
        print(f"🔍 User {user.id} ({user.username}): not in active_users, is_online=False", flush=True)
    
    user_dict = {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "firstName": user.firstName,
        "lastName": user.lastName,
        "phoneNumber": user.phoneNumber,
        "role": user.role,
        "isActive": user.isActive,
        "isOnline": is_online,  # Real-time online status
        "createdAt": user.createdAt,
        "updatedAt": user.updatedAt,
        "cars": []
    }
    
    # Add user's cars
    if user.user_cars:
        for user_car in user.user_cars:
            if user_car.car:
                car_dict = {
                    "id": user_car.car.id,
                    "licensePlate": user_car.car.licensePlate,
                    "make": user_car.car.make,
                    "model": user_car.car.model,
                    "color": user_car.car.color,
                    "year": user_car.car.year,
                    "createdAt": user_car.car.createdAt,
                    "updatedAt": user_car.car.updatedAt,
                }
                user_dict["cars"].append(car_dict)
    
    return user_dict


@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    """Update a user"""
    user = db.query(User).options(
        joinedload(User.user_cars).joinedload(UserCar.car)
    ).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    # Reload with relationships
    user_updated = db.query(User).options(
        joinedload(User.user_cars).joinedload(UserCar.car)
    ).filter(User.id == user_id).first()
    return format_user_response(user_updated)


@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Delete a user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(user)
    db.commit()
    return {"message": "User deleted successfully"}

