"""
WebSocket handlers for sensors and cameras
"""
import json
import base64
from datetime import datetime, timezone
from typing import Dict
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app.models import Sensor, Camera, ParkingPlace, ParkingEvent, DeviceStatus
from app.services.license_plate_recognition import LicensePlateRecognitionService
from app.services.parking_event_service import ParkingEventService
from app.services.payment_service import PaymentService
from app.schemas import SensorDetectionMessage, CameraImageRequest, CameraImageResponse

router = APIRouter()

# Store active WebSocket connections
active_sensor_connections: Dict[str, WebSocket] = {}
active_camera_connections: Dict[str, WebSocket] = {}


@router.websocket("/ws/sensor/{sensor_code}")
async def sensor_websocket(websocket: WebSocket, sensor_code: str):
    """
    WebSocket endpoint for sensor connections.
    Sensors send detection messages when cars enter/leave parking places.
    """
    await websocket.accept()
    active_sensor_connections[sensor_code] = websocket
    
    db = SessionLocal()
    sensor = None
    
    try:
        sensor = db.query(Sensor).filter(Sensor.sensorCode == sensor_code).first()
        
        if not sensor:
            await websocket.send_json({
                "error": f"Sensor {sensor_code} not found"
            })
            await websocket.close()
            return
        
        # Set sensor status to ACTIVE when connection is established
        sensor.status = DeviceStatus.ACTIVE
        db.commit()
        db.refresh(sensor)
        
        await websocket.send_json({
            "status": "connected",
            "sensor_code": sensor_code,
            "place_id": sensor.placeId,
            "device_status": sensor.status.value
        })
        
        while True:
            # Receive sensor detection message
            data = await websocket.receive_json()
            
            # Parse sensor message
            detection = SensorDetectionMessage(**data)
            
            if detection.isOccupied:
                # Car detected - start parking event
                await handle_car_entry(detection, db)
            else:
                # Car left - complete parking event
                await handle_car_exit(detection, db)
                
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"Error in sensor WebSocket: {e}")
    finally:
        # Set sensor status to INACTIVE when connection ends
        if sensor:
            try:
                sensor.status = DeviceStatus.INACTIVE
                db.commit()
                print(f"Sensor {sensor_code} status set to INACTIVE")
            except Exception as e:
                print(f"Error updating sensor status: {e}")
                db.rollback()
        
        if sensor_code in active_sensor_connections:
            del active_sensor_connections[sensor_code]
        
        db.close()


@router.websocket("/ws/camera/{camera_code}")
async def camera_websocket(websocket: WebSocket, camera_code: str):
    """
    WebSocket endpoint for camera connections.
    Cameras send images when requested by the server.
    """
    await websocket.accept()
    active_camera_connections[camera_code] = websocket
    
    db = SessionLocal()
    camera = None
    
    try:
        camera = db.query(Camera).filter(Camera.cameraCode == camera_code).first()
        
        if not camera:
            await websocket.send_json({
                "error": f"Camera {camera_code} not found"
            })
            await websocket.close()
            return
        
        # Set camera status to ACTIVE when connection is established
        camera.status = DeviceStatus.ACTIVE
        db.commit()
        db.refresh(camera)
        
        await websocket.send_json({
            "status": "connected",
            "camera_code": camera_code,
            "place_id": camera.placeId,
            "device_status": camera.status.value
        })
        
        while True:
            # Receive image request or image data
            data = await websocket.receive_json()
            
            if data.get("type") == "image_request":
                # Server is requesting an image
                request = CameraImageRequest(**data)
                # Generate mock image and send it back
                mock_image_data = base64.b64encode(
                    f"Mock image data for {camera_code} at {datetime.now(timezone.utc)}".encode()
                ).decode('utf-8')
                
                response = {
                    "type": "image_response",
                    "cameraCode": camera_code,
                    "placeId": request.placeId,
                    "requestId": request.requestId,
                    "imageData": mock_image_data,
                    "timestamp": datetime.now(timezone.utc)
                }
                
                await websocket.send_json({
                    "type": "image_response",
                    "cameraCode": camera_code,
                    "placeId": request.placeId,
                    "requestId": request.requestId,
                    "imageData": mock_image_data,
                    "timestamp": datetime.now(timezone.utc).isoformat()
                })
                print(f"Camera {camera_code} sent image for request {request.requestId}")
                
                # Process the image response
                await handle_image_response(CameraImageResponse(**response), db)
            elif data.get("type") == "image_response":
                # Camera is sending an image (in case camera sends it directly)
                response = CameraImageResponse(**data)
                await handle_image_response(response, db)
                
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"Error in camera WebSocket: {e}")
    finally:
        # Set camera status to INACTIVE when connection ends
        if camera:
            try:
                camera.status = DeviceStatus.INACTIVE
                db.commit()
                print(f"Camera {camera_code} status set to INACTIVE")
            except Exception as e:
                print(f"Error updating camera status: {e}")
                db.rollback()
        
        if camera_code in active_camera_connections:
            del active_camera_connections[camera_code]
        
        db.close()


async def handle_car_entry(detection: SensorDetectionMessage, db: Session):
    """
    Handle car entry detection from sensor.
    """
    try:
        # Get camera for this place
        place = db.query(ParkingPlace).filter(ParkingPlace.id == detection.placeId).first()
        if not place or not place.camera:
            print(f"No camera found for place {detection.placeId}")
            return
        
        camera = place.camera
        
        # Request image from camera
        if camera.cameraCode in active_camera_connections:
            camera_ws = active_camera_connections[camera.cameraCode]
            request_id = f"req_{datetime.now(timezone.utc).timestamp()}"
            
            await camera_ws.send_json({
                "type": "image_request",
                "cameraCode": camera.cameraCode,
                "placeId": detection.placeId,
                "requestId": request_id
            })
            
            # Store request for later processing
            # In a real implementation, you'd use a proper queue or cache
            print(f"Requested image from camera {camera.cameraCode} for place {detection.placeId}")
        else:
            print(f"Camera {camera.cameraCode} not connected")
            
    except Exception as e:
        print(f"Error handling car entry: {e}")


async def handle_car_exit(detection: SensorDetectionMessage, db: Session):
    """
    Handle car exit detection from sensor.
    """
    try:
        # Find active parking event for this place
        event = db.query(ParkingEvent).filter(
            ParkingEvent.placeId == detection.placeId,
            ParkingEvent.exitTime.is_(None)
        ).first()
        
        if event:
            # Complete the parking event
            completed_event, payment = ParkingEventService.complete_parking_event(
                event.id, db
            )
            
            # Process payment
            processed_payment = await PaymentService.process_payment(
                payment.eventId,
                payment.amount,
                payment.paymentMethod
            )
            
            print(f"Parking event {event.id} completed. Payment: {processed_payment.paymentStatus}")
            
            # In a real implementation, notify the user about the payment
            # This could be done via WebSocket, email, push notification, etc.
            
    except Exception as e:
        print(f"Error handling car exit: {e}")




async def handle_image_response(response: CameraImageResponse, db: Session):
    """
    Handle image response from camera and process license plate recognition.
    """
    try:
        # Recognize license plate from image
        license_plate = LicensePlateRecognitionService.recognize_plate(
            response.imageData
        )
        
        if license_plate:
            print(f"Recognized license plate: {license_plate} for place {response.placeId}")
            
            # Create parking entry event
            event = ParkingEventService.create_entry_event(
                license_plate,
                response.placeId,
                db
            )
            
            if event:
                print(f"Parking event {event.id} created for car {license_plate}")
            else:
                print(f"Could not create parking event for {license_plate} - car or owner not found")
        else:
            print(f"Could not recognize license plate from image")
            
    except Exception as e:
        print(f"Error handling image response: {e}")

