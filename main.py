from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import engine, Base, get_db
from app.routers import (
    users, cars, zones, places, sensors, cameras, events, payments
)
from app.websocket import router as websocket_router

# Create database tables
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Parking System API",
    description="Automated parking management system with sensor and camera integration",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(cars.router, prefix="/api/cars", tags=["Cars"])
app.include_router(zones.router, prefix="/api/zones", tags=["Parking Zones"])
app.include_router(places.router, prefix="/api/places", tags=["Parking Places"])
app.include_router(sensors.router, prefix="/api/sensors", tags=["Sensors"])
app.include_router(cameras.router, prefix="/api/cameras", tags=["Cameras"])
app.include_router(events.router, prefix="/api/events", tags=["Parking Events"])
app.include_router(payments.router, prefix="/api/payments", tags=["Payments"])

# Include WebSocket router
app.include_router(websocket_router, tags=["WebSocket"])

@app.get("/")
async def root():
    return {
        "message": "Parking System API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

