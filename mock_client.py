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

# Configuration
SERVER_URL = "ws://localhost:8000"
SENSOR_CODE = "SENSOR-Z1-P01"
CAMERA_CODE = "CAM-Z1-P01"
PLACE_ID = 1  # Adjust based on your database


async def mock_sensor():
    """Mock sensor that detects car entry/exit"""
    uri = f"{SERVER_URL}/ws/sensor/{SENSOR_CODE}"
    
    try:
        async with websockets.connect(uri) as websocket:
            # Receive connection confirmation
            response = await websocket.recv()
            print(f"Sensor connected: {response}")
            
            # Simulate car entry after 2 seconds
            await asyncio.sleep(2)
            
            entry_message = {
                "sensorCode": SENSOR_CODE,
                "placeId": PLACE_ID,
                "isOccupied": True,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            await websocket.send(json.dumps(entry_message))
            print(f"Sensor sent entry detection: {entry_message}")
            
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
            print(f"Sensor sent exit detection: {exit_message}")
            
            # Keep connection alive
            await asyncio.sleep(5)
            
    except Exception as e:
        print(f"Sensor error: {e}")


async def mock_camera():
    """Mock camera that sends images when requested"""
    uri = f"{SERVER_URL}/ws/camera/{CAMERA_CODE}"
    
    try:
        async with websockets.connect(uri) as websocket:
            # Receive connection confirmation
            response = await websocket.recv()
            print(f"Camera connected: {response}")
            
            while True:
                try:
                    # Wait for image request
                    message = await asyncio.wait_for(websocket.recv(), timeout=30.0)
                    data = json.loads(message)
                    
                    if data.get("type") == "image_request":
                        print(f"Camera received image request: {data}")
                        
                        # Simulate image capture delay
                        await asyncio.sleep(1)
                        
                        # Generate mock image data (base64 encoded)
                        mock_image = base64.b64encode(
                            f"Mock image data for {CAMERA_CODE} at {datetime.now(timezone.utc)}".encode()
                        ).decode('utf-8')
                        
                        response_message = {
                            "type": "image_response",
                            "cameraCode": CAMERA_CODE,
                            "placeId": data.get("placeId") or data.get("place_id"),
                            "requestId": data.get("requestId") or data.get("request_id"),
                            "imageData": mock_image,
                            "timestamp": datetime.now(timezone.utc).isoformat()
                        }
                        
                        await websocket.send(json.dumps(response_message))
                        print(f"Camera sent image: {response_message['request_id']}")
                        
                except asyncio.TimeoutError:
                    # No requests, keep connection alive
                    await websocket.ping()
                    await asyncio.sleep(1)
                    
    except Exception as e:
        print(f"Camera error: {e}")


async def main():
    """Run mock sensor and camera"""
    print("Starting mock sensor and camera clients...")
    print(f"Server: {SERVER_URL}")
    print(f"Sensor Code: {SENSOR_CODE}")
    print(f"Camera Code: {CAMERA_CODE}")
    print(f"Place ID: {PLACE_ID}")
    print("\nMake sure the FastAPI server is running!")
    print("Press Ctrl+C to stop\n")
    
    # Run sensor and camera concurrently
    await asyncio.gather(
        mock_sensor(),
        mock_camera()
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped mock clients")

