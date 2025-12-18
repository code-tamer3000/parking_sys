"""
Parking Event Processing Service
Handles the logic for creating and managing parking events.
"""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.models import (
    ParkingEvent, Car, UserCar, ParkingPlace, ParkingZone,
    EventType, Payment, PaymentMethod, PaymentStatus
)
from app.services.payment_service import PaymentService

class ParkingEventService:
    """
    Service for managing parking events and their lifecycle.
    """
    
    @staticmethod
    def find_car_owner(license_plate: str, db: Session) -> Optional[int]:
        """
        Find the user ID who owns a car with the given license plate.
        
        Args:
            license_plate: License plate to search for
            db: Database session
            
        Returns:
            User ID if found, None otherwise
        """
        car = db.query(Car).filter(Car.licensePlate == license_plate).first()
        if not car:
            return None
        
        # Find the primary owner or first owner
        user_car = db.query(UserCar).filter(
            UserCar.carId == car.id
        ).order_by(UserCar.isPrimary.desc()).first()
        
        if user_car:
            return user_car.userId
        return None
    
    @staticmethod
    def create_entry_event(
        license_plate: str,
        place_id: int,
        db: Session
    ) -> Optional[ParkingEvent]:
        """
        Create a parking entry event when a car is detected.
        
        Args:
            license_plate: Detected license plate
            place_id: Parking place ID
            db: Database session
            
        Returns:
            Created ParkingEvent or None if car owner not found
        """
        # Find the car
        car = db.query(Car).filter(Car.licensePlate == license_plate).first()
        if not car:
            return None
        
        # Find the owner
        user_id = ParkingEventService.find_car_owner(license_plate, db)
        if not user_id:
            return None
        
        # Check if place is available (check for active events instead of isReserved)
        place = db.query(ParkingPlace).filter(ParkingPlace.id == place_id).first()
        if not place:
            return None
        
        # Check if there's already an active event for this place
        active_event = db.query(ParkingEvent).filter(
            ParkingEvent.placeId == place_id,
            ParkingEvent.exitTime.is_(None)
        ).first()
        
        if active_event:
            # Place is already occupied
            return None
        
        # Create entry event
        event = ParkingEvent(
            userId=user_id,
            carId=car.id,
            placeId=place_id,
            eventType=EventType.ENTRY,
            entryTime=datetime.now(timezone.utc)
        )
        
        # Don't mark place as reserved - use active events to track occupancy instead
        # place.isReserved = True  # Removed - we track occupancy via active events
        
        db.add(event)
        db.commit()
        db.refresh(event)
        
        return event
    
    @staticmethod
    def complete_parking_event(
        event_id: int,
        db: Session
    ) -> tuple[ParkingEvent, Payment]:
        """
        Complete a parking event when car leaves and create payment.
        
        Args:
            event_id: Parking event ID
            db: Database session
            
        Returns:
            Tuple of (updated ParkingEvent, created Payment)
        """
        event = db.query(ParkingEvent).filter(ParkingEvent.id == event_id).first()
        if not event:
            raise ValueError(f"Event {event_id} not found")
        
        if event.exitTime:
            raise ValueError(f"Event {event_id} already completed")
        
        # Set exit time
        event.exitTime = datetime.now(timezone.utc)
        
        # Ensure entryTime is timezone-aware (SQLAlchemy may return naive datetime)
        entry_time = event.entryTime
        if entry_time.tzinfo is None:
            entry_time = entry_time.replace(tzinfo=timezone.utc)
        
        # Calculate duration (always calculate, even if very small)
        duration = (event.exitTime - entry_time).total_seconds() / 60  # minutes
        # Round to 2 decimal places for precision, but store as integer minutes
        # For very short durations, we'll round up to at least 1 minute minimum for billing
        event.duration = max(1, int(round(duration)))  # Minimum 1 minute for billing purposes
        
        # Get hourly rate from zone
        place = db.query(ParkingPlace).filter(ParkingPlace.id == event.placeId).first()
        zone = db.query(ParkingZone).filter(ParkingZone.id == place.zoneId).first()
        
        # Calculate amount
        amount = PaymentService.calculate_amount(event.duration, zone.hourlyRate)
        
        # Create payment
        payment = Payment(
            eventId=event.id,
            amount=amount,
            paymentMethod=PaymentMethod.CARD,  # Default to CARD
            paymentStatus=PaymentStatus.PENDING
        )
        
        # Don't need to release isReserved - we track occupancy via active events
        # place.isReserved = False  # Removed - we track occupancy via active events
        
        db.add(payment)
        db.commit()
        db.refresh(event)
        db.refresh(payment)
        
        return event, payment

