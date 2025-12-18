"""
WebSocket handlers for sensors and cameras
"""
import json
import base64
import asyncio
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List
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
frontend_connections: List[WebSocket] = []  # Store frontend client connections
active_users: Dict[int, datetime] = {}  # Track online users: user_id -> last_activity timestamp

# Image storage directory
IMAGE_STORAGE_DIR = Path("uploads/images")
IMAGE_STORAGE_DIR.mkdir(parents=True, exist_ok=True)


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
        
        # Broadcast device status update to frontend clients
        await broadcast_update({
            "type": "device_status",
            "device_type": "sensor",
            "sensor_code": sensor_code,
            "place_id": sensor.placeId,
            "status": sensor.status.value
        })
        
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
                # Don't await - let it run in background to avoid blocking sensor loop
                # The camera response will be handled in camera's own loop
                asyncio.create_task(handle_car_entry(detection, db))
            else:
                # Car left - complete parking event
                # Don't await - let it run in background
                asyncio.create_task(handle_car_exit(detection, db))
                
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
                
                # Broadcast device status update to frontend clients
                await broadcast_update({
                    "type": "device_status",
                    "device_type": "sensor",
                    "sensor_code": sensor_code,
                    "place_id": sensor.placeId,
                    "status": DeviceStatus.INACTIVE.value
                })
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
    print(f"📹 Камера {camera_code} пытается подключиться...", flush=True)
    await websocket.accept()
    active_camera_connections[camera_code] = websocket
    print(f"📹 Камера {camera_code} ПОДКЛЮЧЕНА. Активные камеры: {list(active_camera_connections.keys())}", flush=True)
    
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
        
        # Broadcast device status update to frontend clients
        await broadcast_update({
            "type": "device_status",
            "device_type": "camera",
            "camera_code": camera_code,
            "place_id": camera.placeId,
            "status": camera.status.value
        })
        
        await websocket.send_json({
            "type": "connected",
            "status": "connected",
            "camera_code": camera_code,
            "place_id": camera.placeId,
            "device_status": camera.status.value
        })
        
        # Start receiving messages in a loop
        print(f"🔄 Камера {camera_code} готова принимать сообщения...", flush=True)
        
        # Send a test ping to verify bidirectional communication
        test_ping = {"type": "ping", "message": "Test ping from server"}
        await websocket.send_json(test_ping)
        
        while True:
            try:
                # Receive messages from camera client (no timeout - wait indefinitely)
                raw_message = await websocket.receive_text()
                print(f"📨 Камера {camera_code} получила сообщение: {raw_message[:100]}...", flush=True)
                
                # Parse JSON manually
                data = json.loads(raw_message)
                
                if data.get("type") == "pong":
                    # Client responded to our ping - bidirectional communication works!
                    print(f"🏓 ПОНГ получен от камеры {camera_code}! Двусторонняя связь работает!", flush=True)
                    continue
                    
                if data.get("type") == "image_request":
                    # This should NOT happen - server sends requests TO camera clients
                    print(f"⚠️ ВНИМАНИЕ: Камера {camera_code} получила 'image_request' от клиента!", flush=True)
                elif data.get("type") == "image_response":
                    # Camera client is sending image response back to server
                    try:
                        print(f"📥 Камера {camera_code} отправила ответ с изображением")
                        print(f"   requestId: {data.get('requestId')}, placeId: {data.get('placeId')}")
                        print(f"   cameraCode: {data.get('cameraCode')}, timestamp: {data.get('timestamp')}")
                        print(f"   imageData length: {len(data.get('imageData', ''))}")
                        
                        # Validate and convert data
                        image_data_str = str(data.get("imageData"))
                        response_data = {
                            "cameraCode": data.get("cameraCode"),
                            "placeId": int(data.get("placeId")),
                            "requestId": str(data.get("requestId")),
                            "imageData": image_data_str,
                            "timestamp": data.get("timestamp")  # Pydantic will parse this
                        }
                        
                        # Log without full image data (too large)
                        print(f"   Преобразованные данные: cameraCode={response_data['cameraCode']}, placeId={response_data['placeId']}, requestId={response_data['requestId']}, imageData_size={len(image_data_str)} символов")
                        response = CameraImageResponse(**response_data)
                        print(f"✅ Начало обработки ответа от камеры {camera_code} для места {response.placeId}")
                        await handle_image_response(response, db)
                        print(f"✅ Ответ от камеры {camera_code} успешно обработан")
                    except Exception as e:
                        print(f"❌ Ошибка при обработке ответа от камеры {camera_code}: {e}")
                        print(f"   Исходные данные: {data}")
                        import traceback
                        traceback.print_exc()
                else:
                    print(f"Camera {camera_code} received unknown message type: {data.get('type')}")
            except WebSocketDisconnect:
                # Camera disconnected normally
                print(f"Camera {camera_code} disconnected")
                break
            except RuntimeError as e:
                # Connection already closed
                if "disconnect" in str(e).lower():
                    print(f"Camera {camera_code} connection already closed")
                    break
                else:
                    print(f"Runtime error in camera {camera_code}: {e}")
                    break
            except Exception as e:
                # Check if it's a disconnect error
                error_str = str(e).lower()
                if "disconnect" in error_str or "1012" in str(e):
                    print(f"Camera {camera_code} disconnected: {e}")
                    break
                print(f"Error in camera message loop: {e}")
                # Continue the loop to keep connection alive
                await asyncio.sleep(0.1)
                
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
                
                # Broadcast device status update to frontend clients
                await broadcast_update({
                    "type": "device_status",
                    "device_type": "camera",
                    "camera_code": camera_code,
                    "place_id": camera.placeId,
                    "status": DeviceStatus.INACTIVE.value
                })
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
        if not place:
            print(f"⚠️ Место {detection.placeId} не найдено")
            return
            
        if not place.camera:
            print(f"⚠️ Камера не найдена для места {detection.placeId}")
            return
        
        camera = place.camera
        print(f"📷 Найдена камера {camera.cameraCode} для места {detection.placeId}", flush=True)
        print(f"   Активные камеры: {list(active_camera_connections.keys())}", flush=True)
        
        # Request image from camera
        if camera.cameraCode in active_camera_connections:
            camera_ws = active_camera_connections[camera.cameraCode]
            print(f"   WebSocket объект камеры: {camera_ws}", flush=True)
            request_id = f"req_{datetime.now(timezone.utc).timestamp()}"
            
            request_message = {
                "type": "image_request",
                "cameraCode": camera.cameraCode,
                "placeId": detection.placeId,
                "requestId": request_id
            }
            
            print(f"📤 Отправка запроса изображения камере {camera.cameraCode}: {request_message}", flush=True)
            print(f"   Ожидается ответ с типом 'image_response' от камеры {camera.cameraCode}", flush=True)
            
            try:
                await camera_ws.send_json(request_message)
                print(f"✅ Запрос изображения успешно отправлен камере {camera.cameraCode} для места {detection.placeId}", flush=True)
                print(f"   Камера должна получить запрос и отправить ответ обратно", flush=True)
                print(f"   Ожидаю ответ в цикле камеры...", flush=True)
            except WebSocketDisconnect:
                print(f"⚠️ Камера {camera.cameraCode} отключилась во время отправки запроса")
                # Remove from active connections
                if camera.cameraCode in active_camera_connections:
                    del active_camera_connections[camera.cameraCode]
            except RuntimeError as e:
                error_msg = str(e).lower()
                if "disconnect" in error_msg or "1012" in str(e):
                    print(f"⚠️ Камера {camera.cameraCode} отключена. Не удалось отправить запрос.")
                    # Remove from active connections
                    if camera.cameraCode in active_camera_connections:
                        del active_camera_connections[camera.cameraCode]
                else:
                    print(f"⚠️ Ошибка при отправке запроса камере {camera.cameraCode}: {e}")
                    # Remove from active connections if connection is broken
                    if camera.cameraCode in active_camera_connections:
                        del active_camera_connections[camera.cameraCode]
            except Exception as send_error:
                error_msg = str(send_error).lower()
                if "disconnect" in error_msg or "closed" in error_msg:
                    print(f"⚠️ Камера {camera.cameraCode} отключена. Не удалось отправить запрос.")
                else:
                    print(f"⚠️ Ошибка при отправке запроса камере {camera.cameraCode}: {send_error}")
                # Remove from active connections if connection is broken
                if camera.cameraCode in active_camera_connections:
                    try:
                        del active_camera_connections[camera.cameraCode]
                    except:
                        pass
        else:
            print(f"⚠️ Камера {camera.cameraCode} не подключена. Активные камеры: {list(active_camera_connections.keys())}")
            
    except Exception as e:
        print(f"⚠️ Ошибка при обработке въезда автомобиля: {e}")
        # Don't crash, just log the error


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
            # Complete the parking event (creates PENDING payment)
            completed_event, payment = ParkingEventService.complete_parking_event(
                event.id, db
            )
            
            # DON'T auto-process payment - user must pay manually via website
            print(f"Событие парковки {event.id} завершено. Платёж {payment.id} ожидает оплаты: {payment.amount} руб.", flush=True)
            
            # Broadcast event and payment updates to frontend clients
            await broadcast_update({
                "type": "parking_event",
                "action": "completed",
                "event": {
                    "id": event.id,
                    "placeId": event.placeId,
                    "exitTime": completed_event.exitTime.isoformat() if completed_event.exitTime else None,
                }
            })
            
            await broadcast_update({
                "type": "payment",
                "action": "pending",
                "payment": {
                    "id": payment.id,
                    "eventId": payment.eventId,
                    "userId": event.userId,
                    "status": payment.paymentStatus.value,
                    "amount": str(payment.amount),
                }
            })
            
            # Notify user about pending payment via WebSocket
            
    except Exception as e:
        print(f"Error handling car exit: {e}")




async def handle_image_response(response: CameraImageResponse, db: Session):
    """
    Handle image response from camera and process license plate recognition.
    Saves the image to disk and processes license plate recognition.
    """
    try:
        print(f"🔍 Обработка ответа изображения от камеры {response.cameraCode}")
        print(f"   Место: {response.placeId}, RequestId: {response.requestId}")
        print(f"   Размер данных изображения: {len(response.imageData)} байт")
        
        # Save image to disk
        image_filename = None
        try:
            # Generate unique filename: camera_code_placeId_timestamp_requestId.jpg
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            image_filename = f"{response.cameraCode}_{response.placeId}_{timestamp}_{response.requestId}.jpg"
            image_path = IMAGE_STORAGE_DIR / image_filename
            
            # Decode base64 and save
            image_bytes = base64.b64decode(response.imageData)
            with open(image_path, 'wb') as f:
                f.write(image_bytes)
            
            print(f"💾 Изображение сохранено: {image_path} ({len(image_bytes)} байт)")
        except Exception as e:
            print(f"⚠️ Ошибка сохранения изображения: {e}")
            image_filename = None
        
        # Recognize license plate from image
        license_plate = LicensePlateRecognitionService.recognize_plate(
            response.imageData
        )
        
        if license_plate:
            print(f"✅ Распознан номерной знак: {license_plate} для места {response.placeId}")
            
            # Create parking entry event
            event = ParkingEventService.create_entry_event(
                license_plate,
                response.placeId,
                db
            )
            
            if event:
                print(f"✅ Событие парковки {event.id} создано для автомобиля {license_plate}")
                # Broadcast event update to frontend clients
                await broadcast_update({
                    "type": "parking_event",
                    "action": "created",
                    "event": {
                        "id": event.id,
                        "placeId": event.placeId,
                        "userId": event.userId,
                        "carId": event.carId,
                        "entryTime": event.entryTime.isoformat() if event.entryTime else None,
                    }
                })
            else:
                print(f"Could not create parking event for {license_plate} - car or owner not found")
        else:
            print(f"Could not recognize license plate from image")
            
    except Exception as e:
        print(f"Error handling image response: {e}")


async def broadcast_update(message: dict):
    """Broadcast update to all connected frontend clients"""
    if not frontend_connections:
        return
    
    disconnected = []
    for connection in frontend_connections:
        try:
            await connection.send_json(message)
        except Exception as e:
            print(f"Error broadcasting to frontend client: {e}")
            disconnected.append(connection)
    
    # Remove disconnected clients
    for conn in disconnected:
        if conn in frontend_connections:
            frontend_connections.remove(conn)


@router.websocket("/ws/frontend")
async def frontend_websocket(websocket: WebSocket):
    """
    WebSocket endpoint for frontend clients to receive real-time updates.
    Expects user_id in first message to track online status.
    """
    await websocket.accept()
    frontend_connections.append(websocket)
    user_id = None
    
    try:
        # Send initial connection confirmation
        await websocket.send_json({
            "type": "connected",
            "message": "Connected to real-time updates"
        })
        
        # Keep connection alive and process messages
        while True:
            try:
                # Wait for any message (register, ping/pong or other)
                data = await websocket.receive_json()
                
                # Handle registration message (can arrive at any time, not just first)
                if data.get("type") == "register" and "user_id" in data:
                    new_user_id = int(data["user_id"])  # Ensure it's an integer
                    if new_user_id != user_id:
                        # User registered or changed
                        if user_id and user_id in active_users:
                            # Remove old user_id if it was different
                            del active_users[user_id]
                        user_id = new_user_id
                        was_online = user_id in active_users
                        active_users[user_id] = datetime.now(timezone.utc)
                        print(f"✅ Пользователь {user_id} подключен (онлайн)", flush=True)
                        
                        # Broadcast user online status to other clients if they just came online
                        if not was_online:
                            await broadcast_update({
                                "type": "user_status",
                                "action": "online",
                                "user_id": user_id
                            })
                    else:
                        # Same user, just update activity
                        active_users[user_id] = datetime.now(timezone.utc)
                elif user_id:
                    # Update last activity timestamp for user (for non-registration messages)
                    active_users[user_id] = datetime.now(timezone.utc)
                
                # Echo back if needed, or handle client messages
                if data.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
            except Exception:
                # Client disconnected or error
                break
                
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"Error in frontend WebSocket: {e}")
    finally:
        if websocket in frontend_connections:
            frontend_connections.remove(websocket)
        
        # Mark user as offline
        if user_id and user_id in active_users:
            del active_users[user_id]
            print(f"❌ Пользователь {user_id} отключен (оффлайн)")
            
            # Broadcast user offline status to other clients
            try:
                await broadcast_update({
                    "type": "user_status",
                    "action": "offline",
                    "user_id": user_id
                })
            except Exception as e:
                print(f"Error broadcasting user offline status: {e}")

