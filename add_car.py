"""
Script to add a car with license plate H3860E76 to a user
"""
from app.database import SessionLocal
from app.models import User, Car, UserCar
import sys

def add_car_to_user(license_plate: str, make: str, model: str, user_id: int = None):
    """
    Add a car to a user. If user_id is not specified, uses the first CLIENT user.
    
    Args:
        license_plate: License plate number
        make: Car manufacturer
        model: Car model
        user_id: Optional user ID. If None, uses first CLIENT user
    """
    db = SessionLocal()
    
    try:
        # Find user
        if user_id:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                print(f"[ERROR] User with ID {user_id} not found")
                return False
        else:
            # Find first CLIENT user
            user = db.query(User).filter(User.role == "CLIENT").first()
            if not user:
                print("[ERROR] No CLIENT users found in database")
                return False
        
        print(f"[OK] Found user: {user.firstName} {user.lastName} (ID: {user.id})")
        
        # Check if car already exists
        existing_car = db.query(Car).filter(Car.licensePlate == license_plate).first()
        if existing_car:
            print(f"[WARN] Car with license plate {license_plate} already exists (ID: {existing_car.id})")
            car = existing_car
        else:
            # Create new car
            car = Car(
                licensePlate=license_plate,
                make=make,
                model=model,
                color=None,
                year=None
            )
            db.add(car)
            db.commit()
            db.refresh(car)
            print(f"[OK] Created car: {license_plate} - {make} {model} (ID: {car.id})")
        
        # Check if user already has this car
        existing_user_car = db.query(UserCar).filter(
            UserCar.userId == user.id,
            UserCar.carId == car.id
        ).first()
        
        if existing_user_car:
            print(f"[WARN] User already has this car assigned")
            return True
        
        # Check if user has any primary car
        has_primary = db.query(UserCar).filter(
            UserCar.userId == user.id,
            UserCar.isPrimary == True
        ).first()
        
        # Create UserCar association
        user_car = UserCar(
            userId=user.id,
            carId=car.id,
            isPrimary=not has_primary  # Set as primary if user has no primary car
        )
        db.add(user_car)
        db.commit()
        db.refresh(user_car)
        
        print(f"[OK] Car {license_plate} assigned to user {user.firstName} {user.lastName}")
        print(f"   Primary: {user_car.isPrimary}")
        return True
        
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    license_plate = "H3860E76"
    make = "Lada"
    model = "VAZ2109"
    
    # Optional: specify user_id as command line argument
    user_id = None
    if len(sys.argv) > 1:
        try:
            user_id = int(sys.argv[1])
        except ValueError:
            print(f"⚠️ Invalid user_id: {sys.argv[1]}. Using first CLIENT user instead.")
    
    print(f"Adding car {license_plate} ({make} {model}) to user...")
    success = add_car_to_user(license_plate, make, model, user_id)
    
    if success:
        print("\n[OK] Successfully added car to user!")
    else:
        print("\n[ERROR] Failed to add car to user")
        sys.exit(1)

