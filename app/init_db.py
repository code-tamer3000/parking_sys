"""
Database initialization script with seed data
"""
import bcrypt
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine, Base
from app.models import (
    User, Car, UserCar, ParkingZone, ParkingPlace, Sensor, Camera,
    Role, PlaceType, DeviceStatus
)

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def init_db():
    """Initialize database with seed data"""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(User).first():
            print("Database already initialized. Skipping seed data.")
            return
        
        # Create users
        admin = User(
            username="admin",
            email="admin@parking.com",
            password=hash_password("admin123"),
            firstName="Admin",
            lastName="User",
            phoneNumber="+1234567890",
            role=Role.ADMIN
        )
        
        operator = User(
            username="operator",
            email="operator@parking.com",
            password=hash_password("operator123"),
            firstName="Operator",
            lastName="User",
            phoneNumber="+1234567891",
            role=Role.OPERATOR
        )
        
        client1 = User(
            username="client1",
            email="client1@parking.com",
            password=hash_password("client123"),
            firstName="John",
            lastName="Doe",
            phoneNumber="+1234567892",
            role=Role.CLIENT
        )
        
        client2 = User(
            username="client2",
            email="client2@parking.com",
            password=hash_password("client123"),
            firstName="Jane",
            lastName="Smith",
            phoneNumber="+1234567893",
            role=Role.CLIENT
        )
        
        db.add_all([admin, operator, client1, client2])
        db.commit()
        db.refresh(admin)
        db.refresh(operator)
        db.refresh(client1)
        db.refresh(client2)
        
        # Create cars
        car1 = Car(
            licensePlate="AB123CD",
            make="Toyota",
            model="Camry",
            color="Blue",
            year=2020
        )
        
        car2 = Car(
            licensePlate="XY789ZW",
            make="Honda",
            model="Civic",
            color="Red",
            year=2021
        )
        
        car3 = Car(
            licensePlate="CD456EF",
            make="Ford",
            model="Focus",
            color="White",
            year=2019
        )
        
        db.add_all([car1, car2, car3])
        db.commit()
        db.refresh(car1)
        db.refresh(car2)
        db.refresh(car3)
        
        # Associate cars with users
        user_car1 = UserCar(
            userId=client1.id,
            carId=car1.id,
            isPrimary=True
        )
        
        user_car2 = UserCar(
            userId=client1.id,
            carId=car2.id,
            isPrimary=False
        )
        
        user_car3 = UserCar(
            userId=client2.id,
            carId=car3.id,
            isPrimary=True
        )
        
        db.add_all([user_car1, user_car2, user_car3])
        db.commit()
        
        # Create parking zones
        zone1 = ParkingZone(
            name="Downtown Parking",
            address="123 Main Street",
            description="Central parking zone in downtown area",
            totalCapacity=50,
            hourlyRate=5.00
        )
        
        zone2 = ParkingZone(
            name="Shopping Mall Parking",
            address="456 Commerce Avenue",
            description="Parking zone near shopping mall",
            totalCapacity=100,
            hourlyRate=3.50
        )
        
        db.add_all([zone1, zone2])
        db.commit()
        db.refresh(zone1)
        db.refresh(zone2)
        
        # Create parking places for zone1
        places_zone1 = []
        for i in range(1, 6):  # Create 5 places
            place = ParkingPlace(
                zoneId=zone1.id,
                placeNumber=f"Z1-P{i:02d}",
                placeType=PlaceType.STANDARD if i <= 4 else PlaceType.HANDICAP,
                isHandicapAccessible=(i == 5)
            )
            places_zone1.append(place)
        
        db.add_all(places_zone1)
        db.commit()
        
        # Create parking places for zone2
        places_zone2 = []
        for i in range(1, 6):  # Create 5 places
            place = ParkingPlace(
                zoneId=zone2.id,
                placeNumber=f"Z2-P{i:02d}",
                placeType=PlaceType.STANDARD if i <= 3 else PlaceType.PREMIUM,
            )
            places_zone2.append(place)
        
        db.add_all(places_zone2)
        db.commit()
        
        # Create sensors and cameras for places
        all_places = places_zone1 + places_zone2
        
        for i, place in enumerate(all_places):
            db.refresh(place)
            
            sensor = Sensor(
                placeId=place.id,
                sensorCode=f"SENSOR-{place.placeNumber}",
                sensorType="Ultrasonic",
                status=DeviceStatus.INACTIVE  # Default to INACTIVE, becomes ACTIVE when WebSocket connects
            )
            
            camera = Camera(
                placeId=place.id,
                cameraCode=f"CAM-{place.placeNumber}",
                cameraType="IP Camera",
                status=DeviceStatus.INACTIVE,  # Default to INACTIVE, becomes ACTIVE when WebSocket connects
                ipAddress=f"192.168.1.{100 + i}"
            )
            
            db.add(sensor)
            db.add(camera)
        
        db.commit()
        
        print("Database initialized successfully!")
        print(f"Created:")
        print(f"  - 4 users (admin, operator, 2 clients)")
        print(f"  - 3 cars")
        print(f"  - 2 parking zones")
        print(f"  - 10 parking places")
        print(f"  - 10 sensors")
        print(f"  - 10 cameras")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()

