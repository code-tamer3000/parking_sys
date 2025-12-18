from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum as SQLEnum, Numeric, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from app.database import Base

# Enums
class Role(str, enum.Enum):
    CLIENT = "CLIENT"
    OPERATOR = "OPERATOR"
    ADMIN = "ADMIN"

class PlaceType(str, enum.Enum):
    STANDARD = "STANDARD"
    PREMIUM = "PREMIUM"
    HANDICAP = "HANDICAP"
    ELECTRIC_CHARGING = "ELECTRIC_CHARGING"

class DeviceStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    MAINTENANCE = "MAINTENANCE"
    ERROR = "ERROR"

class EventType(str, enum.Enum):
    ENTRY = "ENTRY"
    EXIT = "EXIT"
    RESERVATION = "RESERVATION"
    CANCELLATION = "CANCELLATION"

class PaymentStatus(str, enum.Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"
    CANCELLED = "CANCELLED"

class PaymentMethod(str, enum.Enum):
    CASH = "CASH"
    CARD = "CARD"

# Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    firstName = Column(String, nullable=False)
    lastName = Column(String, nullable=False)
    phoneNumber = Column(String)
    role = Column(SQLEnum(Role), default=Role.CLIENT, nullable=False)
    createdAt = Column(DateTime, default=func.now(), nullable=False)
    updatedAt = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    isActive = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    user_cars = relationship("UserCar", back_populates="user", cascade="all, delete-orphan")
    parking_events = relationship("ParkingEvent", back_populates="user")

class Car(Base):
    __tablename__ = "cars"
    
    id = Column(Integer, primary_key=True, index=True)
    licensePlate = Column(String, unique=True, index=True, nullable=False)
    make = Column(String)
    model = Column(String)
    color = Column(String)
    year = Column(Integer)
    createdAt = Column(DateTime, default=func.now(), nullable=False)
    updatedAt = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    user_cars = relationship("UserCar", back_populates="car", cascade="all, delete-orphan")
    parking_events = relationship("ParkingEvent", back_populates="car")

class UserCar(Base):
    __tablename__ = "user_cars"
    
    id = Column(Integer, primary_key=True, index=True)
    userId = Column(Integer, ForeignKey("users.id"), nullable=False)
    carId = Column(Integer, ForeignKey("cars.id"), nullable=False)
    isPrimary = Column(Boolean, default=False, nullable=False)
    registeredAt = Column(DateTime, default=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="user_cars")
    car = relationship("Car", back_populates="user_cars")

class ParkingZone(Base):
    __tablename__ = "parking_zones"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    address = Column(String, nullable=False)
    description = Column(Text)
    totalCapacity = Column(Integer, nullable=False)
    hourlyRate = Column(Numeric(10, 2), nullable=False)
    createdAt = Column(DateTime, default=func.now(), nullable=False)
    updatedAt = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    isActive = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    parking_places = relationship("ParkingPlace", back_populates="zone", cascade="all, delete-orphan")

class ParkingPlace(Base):
    __tablename__ = "parking_places"
    
    id = Column(Integer, primary_key=True, index=True)
    zoneId = Column(Integer, ForeignKey("parking_zones.id"), nullable=False)
    placeNumber = Column(String, nullable=False)
    placeType = Column(SQLEnum(PlaceType), default=PlaceType.STANDARD, nullable=False)
    isReserved = Column(Boolean, default=False, nullable=False)
    isHandicapAccessible = Column(Boolean, default=False, nullable=False)
    createdAt = Column(DateTime, default=func.now(), nullable=False)
    updatedAt = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    zone = relationship("ParkingZone", back_populates="parking_places")
    sensor = relationship("Sensor", back_populates="place", uselist=False, cascade="all, delete-orphan")
    camera = relationship("Camera", back_populates="place", uselist=False, cascade="all, delete-orphan")
    parking_events = relationship("ParkingEvent", back_populates="place")

class Sensor(Base):
    __tablename__ = "sensors"
    
    id = Column(Integer, primary_key=True, index=True)
    placeId = Column(Integer, ForeignKey("parking_places.id"), unique=True, nullable=False)
    sensorCode = Column(String, unique=True, index=True, nullable=False)
    sensorType = Column(String)
    status = Column(SQLEnum(DeviceStatus), default=DeviceStatus.INACTIVE, nullable=False)
    lastMaintenanceDate = Column(DateTime)
    createdAt = Column(DateTime, default=func.now(), nullable=False)
    updatedAt = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    place = relationship("ParkingPlace", back_populates="sensor")

class Camera(Base):
    __tablename__ = "cameras"
    
    id = Column(Integer, primary_key=True, index=True)
    placeId = Column(Integer, ForeignKey("parking_places.id"), unique=True, nullable=False)
    cameraCode = Column(String, unique=True, index=True, nullable=False)
    cameraType = Column(String)
    status = Column(SQLEnum(DeviceStatus), default=DeviceStatus.INACTIVE, nullable=False)
    ipAddress = Column(String)
    lastMaintenanceDate = Column(DateTime)
    createdAt = Column(DateTime, default=func.now(), nullable=False)
    updatedAt = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    place = relationship("ParkingPlace", back_populates="camera")

class ParkingEvent(Base):
    __tablename__ = "parking_events"
    
    id = Column(Integer, primary_key=True, index=True)
    userId = Column(Integer, ForeignKey("users.id"), nullable=False)
    carId = Column(Integer, ForeignKey("cars.id"), nullable=False)
    placeId = Column(Integer, ForeignKey("parking_places.id"), nullable=False)
    eventType = Column(SQLEnum(EventType), nullable=False)
    entryTime = Column(DateTime, nullable=False)
    exitTime = Column(DateTime, nullable=True)
    duration = Column(Integer, nullable=True)  # Duration in minutes
    notes = Column(Text, nullable=True)
    createdAt = Column(DateTime, default=func.now(), nullable=False)
    updatedAt = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="parking_events")
    car = relationship("Car", back_populates="parking_events")
    place = relationship("ParkingPlace", back_populates="parking_events")
    payment = relationship("Payment", back_populates="event", uselist=False, cascade="all, delete-orphan")

class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    eventId = Column(Integer, ForeignKey("parking_events.id"), unique=True, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    paymentStatus = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    paymentMethod = Column(SQLEnum(PaymentMethod), nullable=False)
    transactionId = Column(String, nullable=True)
    processedAt = Column(DateTime, nullable=True)
    createdAt = Column(DateTime, default=func.now(), nullable=False)
    updatedAt = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    event = relationship("ParkingEvent", back_populates="payment")

