# Parking System

A full-stack automated parking management system with sensor and camera integration.

- **Backend**: FastAPI-based REST API with WebSocket support
- **Frontend**: React + Vite with modern UI

## Features

- **User Management**: Users with roles (CLIENT, OPERATOR, ADMIN)
- **Vehicle Management**: Cars and user-car associations
- **Parking Infrastructure**: Zones, places, sensors, and cameras
- **Parking Events**: Automatic event creation when cars enter/exit
- **Payment Processing**: Automated payment calculation and processing
- **WebSocket Integration**: Real-time communication with sensors and cameras
- **License Plate Recognition**: Mock neural network for plate recognition

## Architecture

The system follows this workflow:

1. **Sensor Detection**: Sensor detects a car and sends JSON via WebSocket
2. **Image Request**: Server requests an image from the camera
3. **License Plate Recognition**: Neural network recognizes the license plate
4. **Event Creation**: Parking event is created and linked to the car owner
5. **Exit Detection**: When sensor detects car exit, event is completed
6. **Payment Processing**: Payment is calculated and processed automatically

## Installation

### Prerequisites

- Python 3.8+ installed
- pip (Python package manager)
- Node.js 18+ and npm (for frontend)

### Backend Setup

**Recommended: Use a virtual environment**

```powershell
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# If you get an execution policy error, run:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

```cmd
# Windows CMD
python -m venv venv
venv\Scripts\activate.bat
```

1. Install Python dependencies:
```powershell
# Windows PowerShell/CMD (with venv activated)
pip install -r requirements.txt

# Or if pip is not in PATH:
python -m pip install -r requirements.txt
```

2. Initialize the database with seed data:
```powershell
# Windows PowerShell/CMD
python -m app.init_db

# Or if using Python launcher:
py -m app.init_db
```

## Running the Application

### Backend

Start the FastAPI server:
```bash
# Windows PowerShell/CMD
uvicorn main:app --reload

# Or if uvicorn is not in PATH:
python -m uvicorn main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Frontend

1. Navigate to the frontend directory:
```powershell
# Windows PowerShell
cd frontend

# Or if using CMD:
cd frontend
```

2. Install dependencies:
```powershell
# Windows PowerShell/CMD
npm install
```

3. Start the development server:
```powershell
# Windows PowerShell/CMD
npm run dev
```

The frontend will be available at: http://localhost:3000

See [frontend/README.md](frontend/README.md) for more details.

## Testing with Mock Clients

To test the WebSocket functionality, run the mock sensor and camera client:

```powershell
# Windows PowerShell/CMD
python mock_client.py

# Or if using Python launcher:
py mock_client.py
```

This will simulate:
- A sensor detecting car entry/exit
- A camera sending images when requested

## API Endpoints

### Users
- `POST /api/users/` - Create user
- `GET /api/users/` - List users
- `GET /api/users/{id}` - Get user
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user

### Cars
- `POST /api/cars/` - Create car
- `GET /api/cars/` - List cars
- `GET /api/cars/{id}` - Get car
- `PUT /api/cars/{id}` - Update car
- `DELETE /api/cars/{id}` - Delete car
- `POST /api/cars/user-cars` - Associate car with user
- `GET /api/cars/user-cars/{user_id}` - Get user's cars

### Parking Zones
- `POST /api/zones/` - Create zone
- `GET /api/zones/` - List zones
- `GET /api/zones/{id}` - Get zone
- `PUT /api/zones/{id}` - Update zone
- `DELETE /api/zones/{id}` - Delete zone

### Parking Places
- `POST /api/places/` - Create place
- `GET /api/places/` - List places (optional: `?zone_id=1`)
- `GET /api/places/{id}` - Get place
- `PUT /api/places/{id}` - Update place
- `DELETE /api/places/{id}` - Delete place

### Sensors
- `POST /api/sensors/` - Create sensor
- `GET /api/sensors/` - List sensors
- `GET /api/sensors/{id}` - Get sensor
- `GET /api/sensors/code/{code}` - Get sensor by code
- `PUT /api/sensors/{id}` - Update sensor
- `DELETE /api/sensors/{id}` - Delete sensor

### Cameras
- `POST /api/cameras/` - Create camera
- `GET /api/cameras/` - List cameras
- `GET /api/cameras/{id}` - Get camera
- `GET /api/cameras/code/{code}` - Get camera by code
- `PUT /api/cameras/{id}` - Update camera
- `DELETE /api/cameras/{id}` - Delete camera

### Parking Events
- `POST /api/events/` - Create event
- `GET /api/events/` - List events (optional: `?user_id=1&place_id=1`)
- `GET /api/events/{id}` - Get event
- `PUT /api/events/{id}` - Update event
- `DELETE /api/events/{id}` - Delete event

### Payments
- `POST /api/payments/` - Create payment
- `GET /api/payments/` - List payments (optional: `?event_id=1`)
- `GET /api/payments/{id}` - Get payment
- `POST /api/payments/{id}/process` - Process payment
- `POST /api/payments/{id}/refund` - Refund payment
- `PUT /api/payments/{id}` - Update payment

## WebSocket Endpoints

### Sensor WebSocket
```
ws://localhost:8000/ws/sensor/{sensor_code}
```

**Message Format (Sensor → Server):**
```json
{
  "sensorCode": "SENSOR-Z1-P01",
  "placeId": 1,
  "isOccupied": true,
  "timestamp": "2024-01-01T12:00:00"
}
```

### Camera WebSocket
```
ws://localhost:8000/ws/camera/{camera_code}
```

**Message Format (Server → Camera):**
```json
{
  "type": "image_request",
  "camera_code": "CAM-Z1-P01",
  "place_id": 1,
  "request_id": "req_1234567890"
}
```

**Message Format (Camera → Server):**
```json
{
  "type": "image_response",
  "camera_code": "CAM-Z1-P01",
  "place_id": 1,
  "request_id": "req_1234567890",
  "image_data": "base64_encoded_image",
  "timestamp": "2024-01-01T12:00:00"
}
```

## Seed Data

The initialization script creates:
- 4 users (admin, operator, 2 clients)
- 3 cars with license plates: AB123CD, XY789ZW, CD456EF
- 2 parking zones
- 10 parking places (5 per zone)
- 10 sensors (one per place)
- 10 cameras (one per place)

## Mock Services

### License Plate Recognition
The system includes a mock license plate recognition service that:
- Simulates neural network inference
- Returns random license plates from a predefined list
- Has a 90% success rate

### Payment Processing
The payment service:
- Calculates fees based on duration and hourly rate
- Simulates payment gateway processing
- Has a 95% success rate
- Generates mock transaction IDs

## Database

The system uses SQLite by default (can be changed to PostgreSQL, MySQL, etc. in `app/database.py`).

Database file: `parking_system.db`

## Development

### Project Structure
```
.
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── mock_client.py          # Mock sensor/camera client for testing
├── app/                    # Backend application
│   ├── __init__.py
│   ├── database.py        # Database configuration
│   ├── models.py          # SQLAlchemy models
│   ├── schemas.py         # Pydantic schemas
│   ├── websocket.py       # WebSocket handlers
│   ├── init_db.py         # Database initialization
│   ├── routers/           # API route handlers
│   │   ├── users.py
│   │   ├── cars.py
│   │   ├── zones.py
│   │   ├── places.py
│   │   ├── sensors.py
│   │   ├── cameras.py
│   │   ├── events.py
│   │   └── payments.py
│   └── services/          # Business logic services
│       ├── license_plate_recognition.py
│       ├── payment_service.py
│       └── parking_event_service.py
└── frontend/              # React frontend application
    ├── src/
    │   ├── components/    # Reusable UI components
    │   ├── pages/         # Page components
    │   ├── services/      # API and WebSocket services
    │   └── utils/         # Utility functions
    ├── package.json
    └── vite.config.js
```

## Notes

- All services (license plate recognition, payment processing) are mocked for development
- In production, replace mock services with actual implementations
- WebSocket connections are stored in memory (consider using Redis for production)
- Password hashing uses bcrypt
- CORS is enabled for all origins (restrict in production)

## License

This project is for educational/demonstration purposes.

