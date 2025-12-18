"""
Car Plate Detection Service
Integrates the car-number-detection project to detect license plates from images.
"""
import os
import sys
import base64
import cv2
import numpy as np
import torch
from typing import Optional
from pathlib import Path

# Add car-number-detection to path
CAR_DETECTION_DIR = Path(__file__).parent.parent.parent / "car-number-detection"
if str(CAR_DETECTION_DIR) not in sys.path:
    sys.path.insert(0, str(CAR_DETECTION_DIR))

try:
    from colour_detection.detect_color import detect_color
    from lpr_net.model.lpr_net import build_lprnet
    from lpr_net.rec_plate import rec_plate, CHARS
    from object_detection.detect_car_YOLO import ObjectDetection
    from track_logic import check_numbers_overlaps
    CAR_DETECTION_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Warning: Could not import car-number-detection modules: {e}")
    print(f"   CAR_DETECTION_DIR: {CAR_DETECTION_DIR}")
    print(f"   Make sure car-number-detection project is in the correct location")
    CAR_DETECTION_AVAILABLE = False
    # Set dummy values to prevent errors
    CHARS = []
    detect_color = None
    build_lprnet = None
    rec_plate = None
    ObjectDetection = None
    check_numbers_overlaps = None


class CarPlateDetectionService:
    """
    Service for detecting license plates from images using the car-number-detection project.
    Uses singleton pattern to load models once and reuse them.
    """
    
    _instance = None
    _detector = None
    _lprnet = None
    _device = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(CarPlateDetectionService, cls).__new__(cls)
        return cls._instance
    
    @classmethod
    def _initialize_models(cls):
        """
        Initialize YOLO and LPR models once.
        """
        if cls._initialized:
            return
        
        if not CAR_DETECTION_AVAILABLE:
            raise ImportError("car-number-detection modules are not available. Please check the installation.")
        
        try:
            # Get paths to model files
            yolo_model_path = CAR_DETECTION_DIR / "object_detection" / "YOLOS_cars.pt"
            lpr_model_path = CAR_DETECTION_DIR / "lpr_net" / "model" / "weights" / "LPRNet__iteration_2000_28.09.pth"
            
            # Check if model files exist
            if not yolo_model_path.exists():
                raise FileNotFoundError(f"YOLO model not found: {yolo_model_path}")
            if not lpr_model_path.exists():
                raise FileNotFoundError(f"LPR model not found: {lpr_model_path}")
            
            # Set device
            cls._device = 'cuda' if torch.cuda.is_available() else 'cpu'
            print(f"🔧 Initializing car plate detection models on device: {cls._device}")
            
            # Initialize YOLO detector
            print(f"📦 Loading YOLO model from: {yolo_model_path}")
            cls._detector = ObjectDetection(
                str(yolo_model_path),
                conf=0.5,
                iou=0.4,
                device=cls._device
            )
            
            # Initialize LPR model
            print(f"📦 Loading LPR model from: {lpr_model_path}")
            cls._lprnet = build_lprnet(
                lpr_max_len=9,
                phase=False,
                class_num=len(CHARS),
                dropout_rate=0
            )
            cls._lprnet.to(torch.device(cls._device))
            cls._lprnet.load_state_dict(
                torch.load(str(lpr_model_path), map_location=cls._device)
            )
            cls._lprnet.eval()
            
            cls._initialized = True
            print("✅ Car plate detection models loaded successfully")
            
        except Exception as e:
            print(f"❌ Error initializing car plate detection models: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    @staticmethod
    def preprocess(image: np.ndarray, size: tuple = (640, 480)) -> np.ndarray:
        """
        Preprocess image before sending to YOLO.
        Resize and normalize.
        """
        image = cv2.resize(
            image, size, fx=0, fy=0, interpolation=cv2.INTER_CUBIC
        )
        return image
    
    @staticmethod
    def get_boxes(results, frame):
        """
        Extract bounding boxes from YOLO results with confidence scores.
        
        Returns:
            dict with labels, coordinates, and confidence scores
        """
        labels, cord = results
        
        n = len(labels)
        x_shape, y_shape = frame.shape[1], frame.shape[0]
        
        labls_cords = {}
        numbers = []  # Format: (x1, y1, x2, y2, confidence)
        cars = []
        trucks = []
        buses = []
        
        for i in range(n):
            row = cord[i]
            x1, y1, x2, y2 = (
                int(row[0] * x_shape),
                int(row[1] * y_shape),
                int(row[2] * x_shape),
                int(row[3] * y_shape),
            )
            # Get confidence score (5th element in YOLO output: [x1, y1, x2, y2, conf, class])
            # In detect_car_YOLO, cord = results.xyxyn[0][:, :-1] which gives [x1, y1, x2, y2, conf]
            confidence = float(row[4]) if len(row) >= 5 else 0.5
            
            if labels[i] == 0:
                numbers.append((x1, y1, x2, y2, confidence))
            elif labels[i] == 1:
                cars.append((x1, y1, x2, y2, confidence))
            elif labels[i] == 2:
                trucks.append((x1, y1, x2, y2, confidence))
            elif labels[i] == 3:
                buses.append((x1, y1, x2, y2, confidence))
        
        labls_cords["numbers"] = numbers
        labls_cords["cars"] = cars
        labls_cords["trucks"] = trucks
        labls_cords["busses"] = buses
        
        return labls_cords
    
    @classmethod
    def detect_plate_from_image_path(cls, image_path: str) -> Optional[str]:
        """
        Detect license plate from an image file path.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Detected license plate number or None
        """
        if not os.path.exists(image_path):
            print(f"⚠️ Image file not found: {image_path}")
            return None
        
        try:
            image = cv2.imread(image_path)
            if image is None:
                print(f"⚠️ Could not load image: {image_path}")
                return None
            
            return cls.detect_plate_from_image(image)
        except Exception as e:
            print(f"❌ Error processing image from path {image_path}: {e}")
            return None
    
    @classmethod
    def detect_plate_from_base64(cls, image_base64: str) -> Optional[str]:
        """
        Detect license plate from base64 encoded image.
        
        Args:
            image_base64: Base64 encoded image string
            
        Returns:
            Detected license plate number or None
        """
        try:
            # Decode base64 to image
            image_bytes = base64.b64decode(image_base64)
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                print("⚠️ Could not decode base64 image")
                return None
            
            return cls.detect_plate_from_image(image)
        except Exception as e:
            print(f"❌ Error processing base64 image: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    @classmethod
    def detect_plate_from_image(cls, image: np.ndarray) -> Optional[str]:
        """
        Detect license plate from a numpy image array.
        
        Args:
            image: OpenCV image (numpy array)
            
        Returns:
            Detected license plate number or None
        """
        if not CAR_DETECTION_AVAILABLE:
            print("❌ car-number-detection modules are not available")
            return None
        
        # Initialize models if not already done
        if not cls._initialized:
            try:
                cls._initialize_models()
            except Exception as e:
                print(f"❌ Failed to initialize models: {e}")
                return None
        
        if cls._detector is None or cls._lprnet is None:
            print("❌ Models not initialized")
            return None
        
        try:
            # Preprocess image
            proc_frame = cls.preprocess(image, (640, 480))
            
            # Run YOLO detection
            results = cls._detector.score_frame(proc_frame)
            labls_cords = cls.get_boxes(results, image)
            
            # Convert to format expected by check_numbers_overlaps (remove confidence for compatibility)
            # But keep track of confidence for later selection
            labls_cords_for_matching = {
                "numbers": [(x1, y1, x2, y2) for x1, y1, x2, y2, *_ in labls_cords["numbers"]],
                "cars": [(x1, y1, x2, y2) for x1, y1, x2, y2, *_ in labls_cords["cars"]],
                "trucks": [(x1, y1, x2, y2) for x1, y1, x2, y2, *_ in labls_cords["trucks"]],
                "busses": [(x1, y1, x2, y2) for x1, y1, x2, y2, *_ in labls_cords["busses"]]
            }
            
            # Match license plates with cars
            new_cars = check_numbers_overlaps(labls_cords_for_matching)
            
            # If no cars with plates found
            if not new_cars:
                print("⚠️ No cars with license plates detected")
                return None
            
            # Select car with highest confidence
            # Find matching objects with confidence scores
            best_car = None
            best_confidence = 0.0
            
            for car_match in new_cars:
                plate_coords_match = car_match[0]  # (x1, y1, x2, y2)
                car_coords_match = car_match[1]    # (x1, y1, x2, y2)
                
                # Find corresponding objects with confidence from original labls_cords
                plate_conf = 0.5  # default
                car_conf = 0.5    # default
                
                # Find plate confidence
                for plate in labls_cords["numbers"]:
                    if len(plate) >= 5 and plate[0] == plate_coords_match[0] and plate[1] == plate_coords_match[1]:
                        plate_conf = plate[4]
                        break
                
                # Find car confidence (check cars, trucks, buses)
                for vehicle_list_name in ["cars", "trucks", "busses"]:
                    for vehicle in labls_cords[vehicle_list_name]:
                        if len(vehicle) >= 5 and vehicle[0] == car_coords_match[0] and vehicle[1] == car_coords_match[1]:
                            car_conf = vehicle[4]
                            break
                    if car_conf != 0.5:  # Found it
                        break
                
                # Use average confidence of plate and car
                avg_confidence = (plate_conf + car_conf) / 2.0
                if avg_confidence > best_confidence:
                    best_confidence = avg_confidence
                    best_car = car_match
            
            # If no car found with confidence, use first one
            if best_car is None:
                best_car = new_cars[0]
                print(f"⚠️ Using first detected car (confidence not available)")
            else:
                print(f"✅ Selected car with highest confidence: {best_confidence:.3f}")
            
            # Process the selected car with plate
            car = best_car
            plate_coords = car[0]
            car_coords = car[1]
            
            # Extract plate region
            # plate_coords format from check_numbers_overlaps: (x1, y1, x2, y2)
            x1_plate, y1_plate, x2_plate, y2_plate = plate_coords[0], plate_coords[1], plate_coords[2], plate_coords[3]
            
            # Check if plate region is valid
            if x2_plate <= x1_plate or y2_plate <= y1_plate:
                print("⚠️ Invalid plate coordinates")
                return None
            
            plate_box_image = image[y1_plate:y2_plate, x1_plate:x2_plate]
            
            # Check if plate region is not empty
            if plate_box_image.size == 0:
                print("⚠️ Empty plate region")
                return None
            
            # Recognize plate text
            plate_text = rec_plate(cls._lprnet, plate_box_image, device=cls._device)
            
            # Clean plate text (remove underscores and validate format)
            plate_text_clean = plate_text.replace('_', '').strip()
            
            # Validate Russian license plate format: A123BC777
            import re
            if re.match(r"[A-Z]{1}[0-9]{3}[A-Z]{2}[0-9]{2,3}", plate_text_clean):
                print(f"✅ Detected license plate: {plate_text_clean}")
                return plate_text_clean
            elif plate_text_clean:
                # Return even if format doesn't match (might be valid but not Russian format)
                print(f"⚠️ Detected plate (format not validated): {plate_text_clean}")
                return plate_text_clean
            else:
                print("⚠️ Could not recognize license plate text")
                return None
                
        except Exception as e:
            print(f"❌ Error during plate detection: {e}")
            import traceback
            traceback.print_exc()
            return None

