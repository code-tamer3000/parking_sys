"""
Mock client for testing sensors and cameras
This simulates sensor and camera devices connecting via WebSocket
"""
import asyncio
import json
import websockets
from datetime import datetime, timezone
import base64
import random
import requests

# Configuration
SERVER_URL = "ws://localhost:8000"
API_URL = "http://localhost:8000/api"
SENSOR_CODE = "SENSOR-C-01"  # Matches database format
CAMERA_CODE = "CAM-C-01"  # Matches database format
PLACE_ID = 1  # Adjust based on your database


def get_license_plates():
    """Получить номерные знаки из базы данных существующих пользователей"""
    try:
        # Get all cars
        response = requests.get(f"{API_URL}/cars")
        if response.status_code == 200:
            cars = response.json()
            license_plates = [car["licensePlate"] for car in cars if car.get("licensePlate")]
            print(f"Найдено {len(license_plates)} номерных знаков: {license_plates}")
            return license_plates
        else:
            print(f"Ошибка получения автомобилей: {response.status_code}")
            return []
    except Exception as e:
        print(f"Ошибка получения номерных знаков: {e}")
        # Return default license plates if API is not available
        return ["A123BC777", "B456DE777", "E789FG777"]


async def mock_sensor(license_plates):
    """Mock sensor that detects car entry/exit"""
    uri = f"{SERVER_URL}/ws/sensor/{SENSOR_CODE}"
    
    try:
        async with websockets.connect(uri) as websocket:
            # Receive connection confirmation
            response = await websocket.recv()
            print(f"Датчик подключен: {response}")
            
            # Simulate car entry after 2 seconds
            await asyncio.sleep(2)
            
            entry_message = {
                "sensorCode": SENSOR_CODE,
                "placeId": PLACE_ID,
                "isOccupied": True,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            await websocket.send(json.dumps(entry_message))
            print(f"Датчик отправил обнаружение въезда: {entry_message}")
            
            # Wait for parking event to be created
            await asyncio.sleep(5)
            
            # Simulate car exit after 10 seconds (simulating parking duration)
            await asyncio.sleep(10)
            
            exit_message = {
                "sensorCode": SENSOR_CODE,
                "placeId": PLACE_ID,
                "isOccupied": False,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            await websocket.send(json.dumps(exit_message))
            print(f"Датчик отправил обнаружение выезда: {exit_message}")
            
            # Keep connection alive
            await asyncio.sleep(5)
            
    except Exception as e:
        print(f"Ошибка датчика: {e}")


async def mock_camera(license_plates):
    """Mock camera that sends images when requested"""
    uri = f"{SERVER_URL}/ws/camera/{CAMERA_CODE}"
    
    try:
        async with websockets.connect(uri) as websocket:
            # Receive connection confirmation
            response = await websocket.recv()
            print(f"Камера подключена: {response}")
            
            while True:
                try:
                    # Wait for image request
                    message = await asyncio.wait_for(websocket.recv(), timeout=30.0)
                    data = json.loads(message)
                    
                    if data.get("type") == "image_request":
                        print(f"Камера получила запрос изображения: {data}")
                        
                        # Simulate image capture delay
                        await asyncio.sleep(1)
                        
                        # Select a random license plate from existing users
                        selected_plate = random.choice(license_plates) if license_plates else "А123БВ777"
                        
                        # Generate mock image data with license plate info (base64 encoded)
                        mock_image_data = f"Mock image data for {CAMERA_CODE} at {datetime.now(timezone.utc)} - License Plate: {selected_plate}"
                        mock_image = base64.b64encode(mock_image_data.encode()).decode('utf-8')
                        
                        response_message = {
                            "type": "image_response",
                            "cameraCode": CAMERA_CODE,
                            "placeId": data.get("placeId") or data.get("place_id"),
                            "requestId": data.get("requestId") or data.get("request_id"),
                            "imageData": mock_image,
                            "timestamp": datetime.now(timezone.utc).isoformat()
                        }
                        
                        await websocket.send(json.dumps(response_message))
                        print(f"Камера отправила изображение с номерным знаком: {selected_plate}")
                        
                except asyncio.TimeoutError:
                    # No requests, keep connection alive
                    await websocket.ping()
                    await asyncio.sleep(1)
                    
    except Exception as e:
        print(f"Ошибка камеры: {e}")


async def main():
    """Запуск симуляции датчика и камеры"""
    print("Запуск клиентов симуляции датчика и камеры...")
    print(f"Сервер: {SERVER_URL}")
    print(f"Код датчика: {SENSOR_CODE}")
    print(f"Код камеры: {CAMERA_CODE}")
    print(f"ID места: {PLACE_ID}")
    print("\nПолучение номерных знаков из базы данных...")
    
    # Get license plates from existing users
    license_plates = get_license_plates()
    
    if not license_plates:
        print("Предупреждение: Номерные знаки не найдены. Используются значения по умолчанию.")
        license_plates = ["А123БВ777", "В456ГД777", "Е789ЖЗ777"]
    
    print(f"Используются номерные знаки: {license_plates}")
    print("\nУбедитесь, что сервер FastAPI запущен!")
    print("Нажмите Ctrl+C для остановки\n")
    
    # Run sensor and camera concurrently
    await asyncio.gather(
        mock_sensor(license_plates),
        mock_camera(license_plates)
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nОстановлены клиенты симуляции")

