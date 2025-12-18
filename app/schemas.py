from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from decimal import Decimal

from app.models import (
    Role, PlaceType, DeviceStatus, EventType, PaymentStatus, PaymentMethod
)

# User Schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    firstName: str
    lastName: str
    phoneNumber: Optional[str] = None
    role: Role = Role.CLIENT

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    phoneNumber: Optional[str] = None
    role: Optional[Role] = None
    isActive: Optional[bool] = None

class UserResponse(UserBase):
    id: int
    isActive: bool
    isOnline: Optional[bool] = False  # Real-time online status
    createdAt: datetime
    updatedAt: datetime
    cars: Optional[List["CarResponse"]] = []  # List of user's cars
    
    class Config:
        from_attributes = True

# Car Schemas
class CarBase(BaseModel):
    licensePlate: str
    make: Optional[str] = None
    model: Optional[str] = None
    color: Optional[str] = None
    year: Optional[int] = None

class CarCreate(CarBase):
    pass

class CarUpdate(BaseModel):
    make: Optional[str] = None
    model: Optional[str] = None
    color: Optional[str] = None
    year: Optional[int] = None

class CarResponse(CarBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    
    class Config:
        from_attributes = True

# UserCar Schemas
class UserCarBase(BaseModel):
    userId: int
    carId: int
    isPrimary: bool = False

class UserCarCreate(UserCarBase):
    pass

class UserCarResponse(UserCarBase):
    id: int
    registeredAt: datetime
    
    class Config:
        from_attributes = True

# ParkingZone Schemas
class ParkingZoneBase(BaseModel):
    name: str
    address: str
    description: Optional[str] = None
    totalCapacity: int
    hourlyRate: Decimal

class ParkingZoneCreate(ParkingZoneBase):
    pass

class ParkingZoneUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    totalCapacity: Optional[int] = None
    hourlyRate: Optional[Decimal] = None
    isActive: Optional[bool] = None

class ParkingZoneResponse(ParkingZoneBase):
    id: int
    isActive: bool
    createdAt: datetime
    updatedAt: datetime
    
    class Config:
        from_attributes = True

# ParkingPlace Schemas
class ParkingPlaceBase(BaseModel):
    zoneId: int
    placeNumber: str
    placeType: PlaceType = PlaceType.STANDARD
    isHandicapAccessible: bool = False

class ParkingPlaceCreate(ParkingPlaceBase):
    pass

class ParkingPlaceUpdate(BaseModel):
    placeNumber: Optional[str] = None
    placeType: Optional[PlaceType] = None
    isReserved: Optional[bool] = None
    isHandicapAccessible: Optional[bool] = None

class ParkingPlaceResponse(ParkingPlaceBase):
    id: int
    isReserved: bool
    createdAt: datetime
    updatedAt: datetime
    
    class Config:
        from_attributes = True

class ParkingPlaceWithDevicesResponse(ParkingPlaceResponse):
    sensor: Optional["SensorResponse"] = None
    camera: Optional["CameraResponse"] = None
    
    class Config:
        from_attributes = True

# Sensor Schemas
class SensorBase(BaseModel):
    placeId: int
    sensorCode: str
    sensorType: Optional[str] = None
    status: DeviceStatus = DeviceStatus.ACTIVE

class SensorCreate(SensorBase):
    pass

class SensorUpdate(BaseModel):
    sensorType: Optional[str] = None
    status: Optional[DeviceStatus] = None
    lastMaintenanceDate: Optional[datetime] = None

class SensorResponse(SensorBase):
    id: int
    lastMaintenanceDate: Optional[datetime]
    createdAt: datetime
    updatedAt: datetime
    
    class Config:
        from_attributes = True

# Camera Schemas
class CameraBase(BaseModel):
    placeId: int
    cameraCode: str
    cameraType: Optional[str] = None
    status: DeviceStatus = DeviceStatus.ACTIVE
    ipAddress: Optional[str] = None

class CameraCreate(CameraBase):
    pass

class CameraUpdate(BaseModel):
    cameraType: Optional[str] = None
    status: Optional[DeviceStatus] = None
    ipAddress: Optional[str] = None
    lastMaintenanceDate: Optional[datetime] = None

class CameraResponse(CameraBase):
    id: int
    lastMaintenanceDate: Optional[datetime]
    createdAt: datetime
    updatedAt: datetime
    
    class Config:
        from_attributes = True

# ParkingEvent Schemas
class ParkingEventBase(BaseModel):
    userId: int
    carId: int
    placeId: int
    eventType: EventType
    entryTime: datetime
    notes: Optional[str] = None

class ParkingEventCreate(ParkingEventBase):
    pass

class ParkingEventUpdate(BaseModel):
    exitTime: Optional[datetime] = None
    duration: Optional[int] = None
    notes: Optional[str] = None

class ParkingEventResponse(ParkingEventBase):
    id: int
    exitTime: Optional[datetime]
    duration: Optional[int]
    createdAt: datetime
    updatedAt: datetime
    # Additional fields from relationships
    userName: Optional[str] = None  # firstName + lastName
    carLicensePlate: Optional[str] = None
    zoneName: Optional[str] = None
    
    class Config:
        from_attributes = True

# Payment Schemas
class PaymentBase(BaseModel):
    eventId: int
    amount: Decimal
    paymentMethod: PaymentMethod

class PaymentCreate(PaymentBase):
    pass

class PaymentUpdate(BaseModel):
    paymentStatus: Optional[PaymentStatus] = None
    transactionId: Optional[str] = None

class PaymentResponse(PaymentBase):
    id: int
    paymentStatus: PaymentStatus
    transactionId: Optional[str]
    processedAt: Optional[datetime]
    createdAt: datetime
    updatedAt: datetime
    
    class Config:
        from_attributes = True

# WebSocket Message Schemas
class SensorDetectionMessage(BaseModel):
    sensorCode: str
    placeId: int
    isOccupied: bool
    timestamp: datetime

class CameraImageRequest(BaseModel):
    cameraCode: str
    placeId: int
    requestId: str

class CameraImageResponse(BaseModel):
    cameraCode: str
    placeId: int
    requestId: str
    imageData: str  # Base64 encoded image
    timestamp: datetime

# Resolve forward references - this ensures Pydantic can resolve the forward references
# after all model classes are defined
if not TYPE_CHECKING:
    import sys
    # Rebuild models with forward references at runtime using module globals
    current_module = sys.modules[__name__]
    ParkingPlaceWithDevicesResponse.model_rebuild(_types_namespace=vars(current_module))
    UserResponse.model_rebuild(_types_namespace=vars(current_module))

