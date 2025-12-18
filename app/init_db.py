"""
Database initialization script with seed data
"""
import sys
import os
from pathlib import Path

# Add parent directory to path to allow imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import bcrypt
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine, Base
from app.models import (
    User, Car, UserCar, ParkingZone, ParkingPlace, Sensor, Camera, ParkingEvent, Payment,
    Role, PlaceType, DeviceStatus
)

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def init_db():
    """Инициализация базы данных с тестовыми данными на русском языке"""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Удаляем все существующие данные
        print("Удаление существующих данных...")
        db.query(UserCar).delete()
        db.query(ParkingEvent).delete()
        db.query(Payment).delete()
        db.query(Sensor).delete()
        db.query(Camera).delete()
        db.query(ParkingPlace).delete()
        db.query(ParkingZone).delete()
        db.query(Car).delete()
        db.query(User).delete()
        db.commit()
        print("Существующие данные удалены.")
        
        # Создание пользователей (логины на английском)
        admin = User(
            username="admin",
            email="admin@parking.com",
            password=hash_password("admin123"),
            firstName="Администратор",
            lastName="Системы",
            phoneNumber="+79991234567",
            role=Role.ADMIN
        )
        
        operator = User(
            username="operator",
            email="operator@parking.com",
            password=hash_password("operator123"),
            firstName="Оператор",
            lastName="Парковки",
            phoneNumber="+79991234568",
            role=Role.OPERATOR
        )
        
        client1 = User(
            username="client1",
            email="ivanov@mail.ru",
            password=hash_password("client123"),
            firstName="Иван",
            lastName="Иванов",
            phoneNumber="+79991234569",
            role=Role.CLIENT
        )
        
        client2 = User(
            username="client2",
            email="petrova@mail.ru",
            password=hash_password("client123"),
            firstName="Мария",
            lastName="Петрова",
            phoneNumber="+79991234570",
            role=Role.CLIENT
        )
        
        db.add_all([admin, operator, client1, client2])
        db.commit()
        db.refresh(admin)
        db.refresh(operator)
        db.refresh(client1)
        db.refresh(client2)
        
        # Создание автомобилей (все поля кроме цвета на английском)
        car1 = Car(
            licensePlate="A123BC777",
            make="Lada",
            model="Granta",
            color="Белый",
            year=2020
        )
        
        car2 = Car(
            licensePlate="B456DE777",
            make="Toyota",
            model="Camry",
            color="Черный",
            year=2021
        )
        
        car3 = Car(
            licensePlate="E789FG777",
            make="Hyundai",
            model="Solaris",
            color="Серый",
            year=2019
        )
        
        car4 = Car(
            licensePlate="H3860E76",
            make="Lada",
            model="VAZ2109",
            color=None,
            year=None
        )
        
        db.add_all([car1, car2, car3, car4])
        db.commit()
        db.refresh(car1)
        db.refresh(car2)
        db.refresh(car3)
        db.refresh(car4)
        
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
        
        user_car4 = UserCar(
            userId=client1.id,
            carId=car4.id,
            isPrimary=False
        )
        
        user_car3 = UserCar(
            userId=client2.id,
            carId=car3.id,
            isPrimary=True
        )
        
        db.add_all([user_car1, user_car2, user_car4, user_car3])
        db.commit()
        
        # Создание зон парковки
        zone1 = ParkingZone(
            name="Парковка Центральная",
            address="г. Москва, ул. Тверская, д. 1",
            description="Центральная парковочная зона в центре города",
            totalCapacity=50,
            hourlyRate=150.00  # 150 рублей в час
        )
        
        zone2 = ParkingZone(
            name="Парковка Торговый Центр",
            address="г. Москва, пр-т Мира, д. 100",
            description="Парковочная зона рядом с торговым центром",
            totalCapacity=100,
            hourlyRate=100.00  # 100 рублей в час
        )
        
        db.add_all([zone1, zone2])
        db.commit()
        db.refresh(zone1)
        db.refresh(zone2)
        
        # Создание парковочных мест для зоны 1
        places_zone1 = []
        for i in range(1, 6):  # Создать 5 мест
            place = ParkingPlace(
                zoneId=zone1.id,
                placeNumber=f"C-{i:02d}",
                placeType=PlaceType.STANDARD if i <= 4 else PlaceType.HANDICAP,
                isHandicapAccessible=(i == 5)
            )
            places_zone1.append(place)
        
        db.add_all(places_zone1)
        db.commit()
        
        # Создание парковочных мест для зоны 2
        places_zone2 = []
        for i in range(1, 6):  # Создать 5 мест
            place = ParkingPlace(
                zoneId=zone2.id,
                placeNumber=f"M-{i:02d}",
                placeType=PlaceType.STANDARD if i <= 3 else PlaceType.PREMIUM,
            )
            places_zone2.append(place)
        
        db.add_all(places_zone2)
        db.commit()
        
        # Создание датчиков и камер для мест (все неактивны по умолчанию)
        all_places = places_zone1 + places_zone2
        
        for i, place in enumerate(all_places):
            db.refresh(place)
            
            sensor = Sensor(
                placeId=place.id,
                sensorCode=f"SENSOR-{place.placeNumber}",
                sensorType="Ultrasonic",
                status=DeviceStatus.INACTIVE  # Неактивен по умолчанию, активируется только через WebSocket
            )
            
            camera = Camera(
                placeId=place.id,
                cameraCode=f"CAM-{place.placeNumber}",
                cameraType="IP Camera",
                status=DeviceStatus.INACTIVE,  # Неактивна по умолчанию, активируется только через WebSocket
                ipAddress=f"192.168.1.{100 + i}"
            )
            
            db.add(sensor)
            db.add(camera)
        
        db.commit()
        
        print("База данных успешно инициализирована!")
        print(f"Создано:")
        print(f"  - 4 пользователя (админ, оператор, 2 клиента)")
        print(f"  - 4 автомобиля")
        print(f"  - 2 зоны парковки")
        print(f"  - 10 парковочных мест")
        print(f"  - 10 датчиков (все неактивны)")
        print(f"  - 10 камер (все неактивны)")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()

