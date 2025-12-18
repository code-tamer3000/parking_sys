# Parking System

A full-stack automated parking management system with sensor and camera integration, real-time license plate recognition, and automated payment processing.

## Table of Contents

- [Overview](#overview)
- [Technologies](#technologies)
- [Backend Features](#backend-features)
- [Frontend Features](#frontend-features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [WebSocket Endpoints](#websocket-endpoints)
- [Database Models](#database-models)
- [License Plate Recognition](#license-plate-recognition)
- [Project Structure](#project-structure)

---

## Overview

This parking management system provides automated vehicle detection, license plate recognition, parking event tracking, and payment processing. The system integrates with IoT sensors and cameras via WebSocket connections to provide real-time monitoring and management capabilities.

**Key Workflow:**
1. Sensor detects a car entering/exiting a parking place
2. Server requests an image from the associated camera
3. License plate recognition neural network processes the image
4. Parking event is automatically created and linked to the car owner
5. When car exits, event is completed and payment is calculated
6. Users can view and pay for their parking sessions via the web interface

---

## Technologies

### Backend Technologies

- **Python 3.8+** - Core programming language
- **FastAPI 0.104.1** - Modern, fast web framework for building APIs
- **Uvicorn** - ASGI server for running FastAPI
- **SQLAlchemy 2.0.23** - ORM for database operations
- **SQLite** - Default database (configurable to PostgreSQL/MySQL)
- **Pydantic 2.5.0** - Data validation using Python type annotations
- **WebSockets** - Real-time bidirectional communication
- **bcrypt 4.0.1** - Password hashing
- **python-jose** - JWT token generation and validation
- **OpenCV** - Computer vision and image processing
- **PyTorch 2.0+** - Deep learning framework for license plate recognition
- **YOLOv5** - Object detection model (cars, license plates, vehicles)
- **LPRNet** - License plate recognition neural network
- **NumPy** - Numerical computing
- **Pillow** - Image processing
- **aiofiles** - Async file operations
- **python-multipart** - Form data parsing

### Frontend Technologies

- **React 18.2.0** - UI library
- **React Router DOM 6.20.0** - Client-side routing
- **Vite 5.0.8** - Build tool and dev server
- **Axios 1.6.2** - HTTP client for API requests
- **Tailwind CSS 3.3.6** - Utility-first CSS framework
- **PostCSS** - CSS processing
- **Autoprefixer** - CSS vendor prefixing
- **Lucide React** - Icon library
- **date-fns 2.30.0** - Date formatting utilities
- **ESLint** - Code linting

### License Plate Recognition System

- **YOLOv5** - Custom-trained model for detecting:
  - License plates (class 0)
  - Passenger cars (class 1)
  - Trucks (class 2)
  - Buses (class 3)
- **LPRNet** - Neural network for OCR on license plates
- **Color Detection** - KNN-based color classification using BGR color space
- **OpenCV** - Image preprocessing and manipulation

---

## Backend Features

### Authentication & Authorization

- **JWT-based Authentication**
  - Token-based authentication with 30-day expiration
  - Secure password hashing using bcrypt
  - Role-based access control (CLIENT, OPERATOR, ADMIN)
  - Protected routes with role verification
  - User session management

- **User Management**
  - User registration and profile management
  - User roles: CLIENT, OPERATOR, ADMIN
  - User activation/deactivation
  - Real-time online status tracking via WebSocket
  - User-car associations (multiple cars per user)
  - Primary car designation

### Vehicle Management

- **Car Registration**
  - License plate registration (unique constraint)
  - Vehicle details: make, model, color, year
  - Car ownership management
  - User-car relationship tracking
  - Primary car designation per user

### Parking Infrastructure Management

- **Parking Zones**
  - Zone creation and management
  - Address and description tracking
  - Total capacity management
  - Hourly rate configuration per zone
  - Zone activation/deactivation

- **Parking Places**
  - Place management within zones
  - Place types: STANDARD, PREMIUM, HANDICAP, ELECTRIC_CHARGING
  - Handicap accessibility flags
  - Reservation status tracking
  - Real-time occupancy tracking via active events

- **Sensors**
  - Sensor registration and management
  - Sensor code-based identification
  - Device status tracking (ACTIVE, INACTIVE, MAINTENANCE, ERROR)
  - WebSocket connection management
  - Real-time status updates
  - Maintenance date tracking

- **Cameras**
  - Camera registration and management
  - Camera code-based identification
  - IP address configuration
  - Device status tracking
  - WebSocket connection management
  - Real-time image capture requests

### Parking Event Management

- **Automatic Event Creation**
  - Entry detection via sensors
  - License plate recognition integration
  - Automatic car-owner matching
  - Event type tracking: ENTRY, EXIT, RESERVATION, CANCELLATION
  - Entry/exit time recording
  - Duration calculation (in minutes)

- **Event Tracking**
  - Real-time event status updates
  - Active event monitoring
  - Event filtering by user, place, or date
  - Event history and analytics
  - Notes and annotations

### Payment Processing

- **Automated Payment Calculation**
  - Duration-based fee calculation
  - Hourly rate application
  - Round-up to nearest hour billing
  - Minimum 1-minute billing

- **Payment Management**
  - Payment status tracking: PENDING, PAID, FAILED, REFUNDED, CANCELLED
  - Payment methods: CASH, CARD
  - Transaction ID generation
  - Payment processing with retry capability
  - Payment cancellation (admin/operator only)
  - Refund processing
  - User-specific payment filtering
  - Pending payments tracking

### WebSocket Real-Time Communication

- **Sensor WebSocket** (`/ws/sensor/{sensor_code}`)
  - Real-time car detection notifications
  - Occupancy status updates
  - Automatic event triggering
  - Connection status management

- **Camera WebSocket** (`/ws/camera/{camera_code}`)
  - Image request/response handling
  - Base64 image transmission
  - Bidirectional communication
  - Connection health monitoring

- **Frontend WebSocket** (`/ws/frontend`)
  - Real-time updates broadcasting
  - User online status tracking
  - Parking event notifications
  - Payment status updates
  - Device status updates
  - Automatic reconnection

### License Plate Recognition

- **Neural Network Integration**
  - YOLOv5 for car and plate detection
  - LPRNet for OCR on license plates
  - Russian license plate format validation
  - Multiple plate format support
  - Confidence-based detection
  - Image preprocessing and enhancement

- **Image Processing**
  - Base64 image decoding
  - Image storage to disk
  - Image listing and deletion API
  - Automatic image filename generation
  - Image metadata tracking

### Image Management

- **Image Storage**
  - Automatic image saving from cameras
  - Organized file structure (`uploads/images/`)
  - Unique filename generation
  - Image listing API
  - Image deletion API
  - Security: path traversal prevention

### API Features

- **RESTful API Design**
  - Standard HTTP methods (GET, POST, PUT, DELETE)
  - Query parameter filtering
  - Pagination support (skip/limit)
  - Comprehensive error handling
  - OpenAPI/Swagger documentation
  - ReDoc documentation

- **Data Validation**
  - Pydantic schema validation
  - Type checking and conversion
  - Email validation
  - Required field validation
  - Enum validation

- **CORS Support**
  - Configurable CORS middleware
  - Development: all origins allowed
  - Production-ready configuration

---

## Frontend Features

### User Interface

- **Modern React Application**
  - Component-based architecture
  - Responsive design with Tailwind CSS
  - Dark/light theme support (via Tailwind)
  - Mobile-friendly layouts
  - Loading states and error handling

### Authentication & Authorization

- **Login System**
  - JWT token management
  - Secure token storage
  - Automatic token refresh
  - Role-based route protection
  - Protected route components
  - Session persistence

### Dashboard

- **Real-Time Statistics**
  - Total parking zones count
  - Total parking places count
  - Active parking events
  - Total revenue (admin/operator only)
  - Today's events count
  - Pending payments count
  - Recent events table with live updates

- **WebSocket Integration**
  - Real-time data updates
  - Automatic reconnection
  - User activity tracking
  - Live event notifications

### Parking Zones Management

- **Zone Management** (Admin/Operator only)
  - Create, read, update, delete zones
  - Zone details: name, address, description
  - Capacity and hourly rate configuration
  - Zone activation/deactivation
  - Zone listing with filtering

### Parking Places Management

- **Place Management** (Admin/Operator only)
  - Create, read, update, delete places
  - Place assignment to zones
  - Place type selection
  - Handicap accessibility flags
  - Reservation status management
  - Real-time occupancy status

### Interactive Map View

- **Real-Time Parking Map**
  - Visual representation of parking places
  - Zone-based filtering
  - Place status indicators (available/occupied)
  - Sensor status indicators (online/offline)
  - Camera status indicators (online/offline)
  - Real-time device status updates via WebSocket
  - Color-coded place types
  - Handicap accessibility indicators

### Parking Events

- **Event Management**
  - View all parking events
  - Filter by user (for clients: own events only)
  - Filter by place
  - Event details: entry/exit times, duration
  - Real-time event status updates
  - Active events highlighting
  - Event history with timestamps

### Payment Management

- **Payment Interface**
  - View all payments
  - Filter by user (for clients: own payments only)
  - Payment status indicators
  - Payment processing (retry failed payments)
  - Payment cancellation (admin/operator)
  - Pending payments list
  - Payment history
  - Currency formatting
  - Transaction ID display

### Vehicle Management

- **Car Registration**
  - Register new vehicles
  - View registered cars
  - Associate cars with user account
  - Set primary car
  - Car details: license plate, make, model, color, year
  - Edit car information
  - Delete car registration

### User Management

- **User Administration** (Admin/Operator only)
  - Create, read, update, delete users
  - User role assignment
  - User activation/deactivation
  - Real-time online status indicators
  - User-car associations view
  - User profile management

### Real-Time Features

- **WebSocket Integration**
  - Real-time parking event updates
  - Live payment status changes
  - Device status monitoring
  - User online/offline status
  - Automatic reconnection on disconnect
  - Ping/pong heartbeat mechanism

### Notification System

- **Context-Based Notifications**
  - Success/error notifications
  - Payment processing notifications
  - Event creation notifications
  - Real-time update notifications

### Utility Features

- **Date & Time Formatting**
  - Human-readable date formats
  - Duration formatting (hours, minutes)
  - Timezone handling
  - Current duration calculation for active events

- **Currency Formatting**
  - Localized currency display
  - Decimal precision handling

---

## Architecture

### System Workflow

1. **Car Entry Detection**
   - Sensor detects car presence → sends WebSocket message
   - Server receives detection → requests image from camera
   - Camera captures image → sends base64 image via WebSocket
   - Server saves image → processes with license plate recognition
   - LPR system detects plate → matches with registered cars
   - Parking event created → linked to car owner
   - Frontend receives real-time update

2. **Car Exit Detection**
   - Sensor detects car departure → sends WebSocket message
   - Server finds active parking event for place
   - Event completed → exit time recorded, duration calculated
   - Payment created → amount calculated based on duration and hourly rate
   - Payment status: PENDING → user notified
   - Frontend receives real-time update

3. **Payment Processing**
   - User initiates payment → API call to process payment
   - Payment service simulates gateway processing
   - Payment status updated → PAID or FAILED
   - Transaction ID generated
   - Frontend receives real-time update

### Database Schema

- **Users** - User accounts with roles
- **Cars** - Vehicle information
- **UserCars** - Many-to-many relationship between users and cars
- **ParkingZones** - Parking zone definitions
- **ParkingPlaces** - Individual parking spots
- **Sensors** - IoT sensor devices
- **Cameras** - Camera devices
- **ParkingEvents** - Parking session records
- **Payments** - Payment transactions

### Service Layer

- **ParkingEventService** - Event creation and completion logic
- **PaymentService** - Payment calculation and processing
- **LicensePlateRecognitionService** - LPR integration and validation
- **CarPlateDetectionService** - YOLO and LPRNet model integration

---

## Installation

### Prerequisites

- Python 3.8+ installed
- pip (Python package manager)
- Node.js 18+ and npm (for frontend)
- CUDA-capable GPU (optional, for faster license plate recognition)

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

```bash
# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

1. Install Python dependencies:
```powershell
# Windows PowerShell/CMD (with venv activated)
pip install -r requirements.txt

# Or if pip is not in PATH:
python -m pip install -r requirements.txt
```

```bash
# macOS / Linux (with venv activated)
pip install -r requirements.txt

# Or if pip is not in PATH:
python3 -m pip install -r requirements.txt
```

**For CUDA support (optional):**
```powershell
# Windows - Uninstall CPU version
pip uninstall torch torchvision

# Windows - Install CUDA version (CUDA 12.1)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

```bash
# macOS / Linux - Uninstall CPU version
pip uninstall torch torchvision

# macOS / Linux - Install CUDA version (CUDA 12.1)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

2. Initialize the database with seed data:
```powershell
# Windows PowerShell/CMD
python -m app.init_db

# Or if using Python launcher:
py -m app.init_db
```

```bash
# macOS / Linux
python3 -m app.init_db
```

### Frontend Setup

1. Navigate to the frontend directory:
```powershell
# Windows PowerShell/CMD
cd frontend
```

```bash
# macOS / Linux
cd frontend
```

2. Install dependencies:
```powershell
# Windows PowerShell/CMD
npm install
```

```bash
# macOS / Linux
npm install
```

---

## Running the Application

### Backend

Start the FastAPI server:
```powershell
# Windows PowerShell/CMD
uvicorn main:app --reload

# Or if uvicorn is not in PATH:
python -m uvicorn main:app --reload
```

```bash
# macOS / Linux
uvicorn main:app --reload

# Or if uvicorn is not in PATH:
python3 -m uvicorn main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs (Swagger)**: http://localhost:8000/docs
- **Alternative Docs (ReDoc)**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### Frontend

Start the development server:
```powershell
# Windows PowerShell/CMD
cd frontend
npm run dev
```

```bash
# macOS / Linux
cd frontend
npm run dev
```

The frontend will be available at: **http://localhost:5173** (Vite default port)

### Testing with Mock Clients

To test the WebSocket functionality, run the mock sensor and camera client:

```powershell
# Windows PowerShell/CMD
python mock_client.py

# Or if using Python launcher:
py mock_client.py
```

```bash
# macOS / Linux
python3 mock_client.py
```

This will simulate:
- A sensor detecting car entry/exit
- A camera sending images when requested

---

## API Endpoints

### Authentication

- `POST /api/auth/login` - User login (returns JWT token)
- `GET /api/auth/me` - Get current user information

### Users

- `POST /api/users/` - Create user
- `GET /api/users/` - List users (with online status)
- `GET /api/users/{id}` - Get user details
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user

### Cars

- `POST /api/cars/` - Create car
- `GET /api/cars/` - List cars
- `GET /api/cars/{id}` - Get car details
- `PUT /api/cars/{id}` - Update car
- `DELETE /api/cars/{id}` - Delete car
- `POST /api/cars/user-cars` - Associate car with user
- `GET /api/cars/user-cars/{user_id}` - Get user's cars

### Parking Zones

- `POST /api/zones/` - Create zone
- `GET /api/zones/` - List zones
- `GET /api/zones/{id}` - Get zone details
- `PUT /api/zones/{id}` - Update zone
- `DELETE /api/zones/{id}` - Delete zone

### Parking Places

- `POST /api/places/` - Create place
- `GET /api/places/` - List places (optional: `?zone_id=1`)
- `GET /api/places/{id}` - Get place details (with devices)
- `PUT /api/places/{id}` - Update place
- `DELETE /api/places/{id}` - Delete place

### Sensors

- `POST /api/sensors/` - Create sensor
- `GET /api/sensors/` - List sensors
- `GET /api/sensors/{id}` - Get sensor details
- `GET /api/sensors/code/{code}` - Get sensor by code
- `PUT /api/sensors/{id}` - Update sensor
- `DELETE /api/sensors/{id}` - Delete sensor

### Cameras

- `POST /api/cameras/` - Create camera
- `GET /api/cameras/` - List cameras
- `GET /api/cameras/{id}` - Get camera details
- `GET /api/cameras/code/{code}` - Get camera by code
- `PUT /api/cameras/{id}` - Update camera
- `DELETE /api/cameras/{id}` - Delete camera

### Parking Events

- `POST /api/events/` - Create event
- `GET /api/events/` - List events (optional: `?user_id=1&place_id=1`)
- `GET /api/events/{id}` - Get event details
- `PUT /api/events/{id}` - Update event
- `DELETE /api/events/{id}` - Delete event

### Payments

- `POST /api/payments/` - Create payment
- `GET /api/payments/` - List payments (optional: `?event_id=1&user_id=1`)
- `GET /api/payments/pending/{user_id}` - Get pending payments for user
- `GET /api/payments/{id}` - Get payment details
- `POST /api/payments/{id}/process` - Process payment
- `POST /api/payments/{id}/cancel` - Cancel payment (admin/operator)
- `POST /api/payments/{id}/refund` - Refund payment
- `PUT /api/payments/{id}` - Update payment

### Images

- `GET /api/images/` - List all saved images
- `DELETE /api/images/{image_filename}` - Delete image

---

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

**Server Response:**
```json
{
  "status": "connected",
  "sensor_code": "SENSOR-Z1-P01",
  "place_id": 1,
  "device_status": "ACTIVE"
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
  "cameraCode": "CAM-Z1-P01",
  "placeId": 1,
  "requestId": "req_1234567890"
}
```

**Message Format (Camera → Server):**
```json
{
  "type": "image_response",
  "cameraCode": "CAM-Z1-P01",
  "placeId": 1,
  "requestId": "req_1234567890",
  "imageData": "base64_encoded_image",
  "timestamp": "2024-01-01T12:00:00"
}
```

**Server Response:**
```json
{
  "type": "connected",
  "status": "connected",
  "camera_code": "CAM-Z1-P01",
  "place_id": 1,
  "device_status": "ACTIVE"
}
```

### Frontend WebSocket
```
ws://localhost:8000/ws/frontend
```

**Client Registration:**
```json
{
  "type": "register",
  "user_id": 1
}
```

**Client Ping:**
```json
{
  "type": "ping"
}
```

**Server Messages:**
- `parking_event` - Event created/completed
- `payment` - Payment status updates
- `device_status` - Sensor/camera status changes
- `user_status` - User online/offline status

---

## Database Models

### User Model
- `id` - Primary key
- `username` - Unique username
- `email` - Unique email address
- `password` - Hashed password (bcrypt)
- `firstName` - First name
- `lastName` - Last name
- `phoneNumber` - Phone number (optional)
- `role` - Enum: CLIENT, OPERATOR, ADMIN
- `isActive` - Boolean flag
- `createdAt` - Timestamp
- `updatedAt` - Timestamp

### Car Model
- `id` - Primary key
- `licensePlate` - Unique license plate
- `make` - Car manufacturer
- `model` - Car model
- `color` - Car color
- `year` - Manufacturing year
- `createdAt` - Timestamp
- `updatedAt` - Timestamp

### UserCar Model (Association)
- `id` - Primary key
- `userId` - Foreign key to User
- `carId` - Foreign key to Car
- `isPrimary` - Boolean flag
- `registeredAt` - Timestamp

### ParkingZone Model
- `id` - Primary key
- `name` - Zone name
- `address` - Zone address
- `description` - Zone description (optional)
- `totalCapacity` - Total number of places
- `hourlyRate` - Decimal (10,2)
- `isActive` - Boolean flag
- `createdAt` - Timestamp
- `updatedAt` - Timestamp

### ParkingPlace Model
- `id` - Primary key
- `zoneId` - Foreign key to ParkingZone
- `placeNumber` - Place identifier
- `placeType` - Enum: STANDARD, PREMIUM, HANDICAP, ELECTRIC_CHARGING
- `isReserved` - Boolean flag
- `isHandicapAccessible` - Boolean flag
- `createdAt` - Timestamp
- `updatedAt` - Timestamp

### Sensor Model
- `id` - Primary key
- `placeId` - Foreign key to ParkingPlace (unique)
- `sensorCode` - Unique sensor identifier
- `sensorType` - Sensor type description
- `status` - Enum: ACTIVE, INACTIVE, MAINTENANCE, ERROR
- `lastMaintenanceDate` - Timestamp (optional)
- `createdAt` - Timestamp
- `updatedAt` - Timestamp

### Camera Model
- `id` - Primary key
- `placeId` - Foreign key to ParkingPlace (unique)
- `cameraCode` - Unique camera identifier
- `cameraType` - Camera type description
- `status` - Enum: ACTIVE, INACTIVE, MAINTENANCE, ERROR
- `ipAddress` - IP address (optional)
- `lastMaintenanceDate` - Timestamp (optional)
- `createdAt` - Timestamp
- `updatedAt` - Timestamp

### ParkingEvent Model
- `id` - Primary key
- `userId` - Foreign key to User
- `carId` - Foreign key to Car
- `placeId` - Foreign key to ParkingPlace
- `eventType` - Enum: ENTRY, EXIT, RESERVATION, CANCELLATION
- `entryTime` - Timestamp
- `exitTime` - Timestamp (optional)
- `duration` - Integer (minutes)
- `notes` - Text (optional)
- `createdAt` - Timestamp
- `updatedAt` - Timestamp

### Payment Model
- `id` - Primary key
- `eventId` - Foreign key to ParkingEvent (unique)
- `amount` - Decimal (10,2)
- `paymentStatus` - Enum: PENDING, PAID, FAILED, REFUNDED, CANCELLED
- `paymentMethod` - Enum: CASH, CARD
- `transactionId` - String (optional)
- `processedAt` - Timestamp (optional)
- `createdAt` - Timestamp
- `updatedAt` - Timestamp

---

## License Plate Recognition

### System Overview

The license plate recognition system integrates the `car-number-detection` project, which uses:

1. **YOLOv5** - Object detection model trained on custom dataset
   - Detects: license plates, cars, trucks, buses
   - Model file: `car-number-detection/object_detection/YOLOS_cars.pt`
   - Performance: ~2.76 FPS on CPU, higher on GPU

2. **LPRNet** - License plate OCR neural network
   - Recognizes text on license plates
   - Model file: `car-number-detection/lpr_net/model/weights/LPRNet__iteration_2000_28.09.pth`
   - Accuracy: 89.6% text recognition accuracy

3. **Color Detection** - KNN-based color classification
   - Detects car color using BGR color space
   - Training dataset: `car-number-detection/colour_detection/training_dataset/`
   - Colors: black, blue, green, orange, red, violet, white, yellow

### Recognition Pipeline

1. **Image Preprocessing**
   - Resize to 640x480
   - Normalize pixel values

2. **Object Detection (YOLOv5)**
   - Detect cars and license plates
   - Extract bounding boxes with confidence scores
   - Match plates to cars using overlap detection

3. **License Plate Recognition (LPRNet)**
   - Extract plate region from image
   - Run OCR on plate region
   - Clean and validate plate text

4. **Format Validation**
   - Validate Russian license plate format: `A123BC777`
   - Support multiple formats via regex patterns

### Model Performance

**YOLOv5n (Nano) - Selected Model:**
- Overall mAP50: 0.855
- License Plates mAP50: 0.907
- Cars mAP50: 0.851
- Trucks mAP50: 0.87
- Buses mAP50: 0.792

### Integration

The LPR system is integrated via:
- `app/services/car_plate_detection.py` - Main detection service
- `app/services/license_plate_recognition.py` - LPR wrapper with validation
- Singleton pattern for model loading (loads once, reuses)
- Automatic model initialization on first use
- GPU support (CUDA) when available

---

## Project Structure

```
.
├── main.py                          # FastAPI application entry point
├── run.py                           # Alternative entry point
├── requirements.txt                 # Python dependencies
├── mock_client.py                   # Mock sensor/camera client for testing
├── device_simulator.html            # HTML device simulator
├── parking_system.db                # SQLite database file
├── parking_system_uml.puml          # UML diagram source
│
├── app/                             # Backend application
│   ├── __init__.py
│   ├── database.py                  # Database configuration (SQLAlchemy)
│   ├── models.py                    # SQLAlchemy ORM models
│   ├── schemas.py                   # Pydantic validation schemas
│   ├── websocket.py                 # WebSocket handlers
│   ├── init_db.py                   # Database initialization with seed data
│   │
│   ├── routers/                     # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py                  # Authentication endpoints
│   │   ├── users.py                 # User management endpoints
│   │   ├── cars.py                  # Car management endpoints
│   │   ├── zones.py                 # Zone management endpoints
│   │   ├── places.py                # Place management endpoints
│   │   ├── sensors.py               # Sensor management endpoints
│   │   ├── cameras.py               # Camera management endpoints
│   │   ├── events.py                # Event management endpoints
│   │   ├── payments.py              # Payment management endpoints
│   │   └── images.py                # Image management endpoints
│   │
│   └── services/                    # Business logic services
│       ├── __init__.py
│       ├── car_plate_detection.py   # YOLO + LPRNet integration
│       ├── license_plate_recognition.py  # LPR service wrapper
│       ├── parking_event_service.py     # Event creation/completion logic
│       └── payment_service.py          # Payment calculation/processing
│
├── frontend/                        # React frontend application
│   ├── package.json                # Node.js dependencies
│   ├── vite.config.js              # Vite configuration
│   ├── tailwind.config.js          # Tailwind CSS configuration
│   ├── postcss.config.js           # PostCSS configuration
│   │
│   ├── src/
│   │   ├── main.jsx                # React entry point
│   │   ├── App.jsx                 # Main app component with routing
│   │   ├── index.css               # Global styles
│   │   │
│   │   ├── components/             # Reusable UI components
│   │   │   ├── Button.jsx
│   │   │   ├── Card.jsx
│   │   │   ├── Layout.jsx
│   │   │   └── ProtectedRoute.jsx
│   │   │
│   │   ├── contexts/               # React contexts
│   │   │   ├── AuthContext.jsx     # Authentication state
│   │   │   └── NotificationContext.jsx  # Notification state
│   │   │
│   │   ├── pages/                  # Page components
│   │   │   ├── Login.jsx           # Login page
│   │   │   ├── Dashboard.jsx       # Dashboard with statistics
│   │   │   ├── Zones.jsx           # Zone management (admin/operator)
│   │   │   ├── Places.jsx          # Place management (admin/operator)
│   │   │   ├── Map.jsx             # Interactive parking map
│   │   │   ├── Events.jsx          # Event listing
│   │   │   ├── Payments.jsx        # Payment management
│   │   │   ├── Cars.jsx            # Car registration
│   │   │   └── Users.jsx           # User management (admin/operator)
│   │   │
│   │   ├── services/               # API and WebSocket services
│   │   │   ├── api.js              # Axios API client
│   │   │   └── websocket.js        # WebSocket service
│   │   │
│   │   └── utils/                  # Utility functions
│   │       └── format.js           # Date, currency, duration formatting
│   │
│   └── dist/                       # Production build output
│
├── car-number-detection/           # License plate recognition project
│   ├── main.py                     # LPR main script
│   ├── requirements.txt            # LPR dependencies
│   ├── README.md                   # LPR project documentation
│   │
│   ├── object_detection/           # YOLOv5 integration
│   │   ├── detect_car_YOLO.py
│   │   └── YOLOS_cars.pt           # Trained YOLOv5 model
│   │
│   ├── lpr_net/                    # LPRNet OCR
│   │   ├── model/
│   │   │   ├── lpr_net.py          # LPRNet architecture
│   │   │   └── weights/
│   │   │       └── LPRNet__iteration_2000_28.09.pth  # Trained model
│   │   └── rec_plate.py            # Plate recognition function
│   │
│   ├── colour_detection/           # Color detection
│   │   ├── detect_color.py
│   │   └── training_dataset/       # Color training images
│   │       ├── black/
│   │       ├── blue/
│   │       ├── green/
│   │       ├── orange/
│   │       ├── red/
│   │       ├── violet/
│   │       ├── white/
│   │       └── yellow/
│   │
│   └── track_logic.py             # Plate-to-car matching logic
│
└── uploads/                        # Uploaded files
    └── images/                     # Camera images storage
```

---

## Seed Data

The initialization script (`app/init_db.py`) creates:

- **4 Users:**
  - Admin (username: `admin`, password: `admin123`)
  - Operator (username: `operator`, password: `operator123`)
  - Client 1 (username: `client1`, password: `client123`)
  - Client 2 (username: `client2`, password: `client123`)

- **4 Cars:**
  - License plate: `A123BC777` (Lada Granta) - assigned to Client 1 (primary)
  - License plate: `B456DE777` (Toyota Camry) - assigned to Client 1
  - License plate: `E789FG777` (Hyundai Solaris) - assigned to Client 2 (primary)
  - License plate: `H3860E76` (Lada VAZ2109) - assigned to Client 1

- **2 Parking Zones:**
  - Zone 1: "Центральная парковка"
  - Zone 2: "Парковка у входа"

- **10 Parking Places:**
  - 5 places per zone
  - Mix of STANDARD, PREMIUM, HANDICAP types

- **10 Sensors:**
  - One sensor per place
  - Codes: `SENSOR-Z1-P01` through `SENSOR-Z2-P05`

- **10 Cameras:**
  - One camera per place
  - Codes: `CAM-Z1-P01` through `CAM-Z2-P05`

---

## Development Notes

### Security Considerations

- **Password Hashing**: Uses bcrypt with automatic salt generation
- **JWT Tokens**: 30-day expiration, HS256 algorithm
- **CORS**: Currently open for development (restrict in production)
- **Path Traversal**: Prevented in image deletion endpoint
- **SQL Injection**: Protected by SQLAlchemy ORM
- **Input Validation**: Pydantic schemas validate all inputs

### Production Recommendations

1. **Database**: Switch from SQLite to PostgreSQL or MySQL
2. **WebSocket Storage**: Use Redis for WebSocket connection management
3. **CORS**: Restrict to specific origins
4. **JWT Secret**: Use environment variable for secret key
5. **Payment Gateway**: Replace mock payment service with real integration
6. **Image Storage**: Use cloud storage (S3, Azure Blob) instead of local files
7. **Logging**: Implement structured logging
8. **Monitoring**: Add health checks and metrics
9. **Rate Limiting**: Implement API rate limiting
10. **HTTPS**: Use SSL/TLS certificates

### Performance Optimizations

- **Model Loading**: Singleton pattern prevents multiple model loads
- **Database Queries**: Uses SQLAlchemy eager loading (joinedload) to prevent N+1 queries
- **WebSocket**: Async operations prevent blocking
- **Image Processing**: Background tasks for heavy operations
- **Caching**: Consider Redis for frequently accessed data

---

## License

This project is for educational/demonstration purposes.

---

## Acknowledgments

- **YOLOv5** - Ultralytics
- **LPRNet** - Sirius AI
- **FastAPI** - Sebastián Ramírez
- **React** - Meta (Facebook)
- **Tailwind CSS** - Tailwind Labs
