"""
License Plate Recognition Service
Uses the car-number-detection project to recognize license plates from images.
"""
import base64
import re
from typing import Optional

from app.services.car_plate_detection import CarPlateDetectionService

class LicensePlateRecognitionService:
    """
    Service for license plate recognition using neural network models.
    Integrates with the car-number-detection project.
    """
    
    # License plate patterns for validation
    PLATE_PATTERNS = [
        r'[A-Z]\d{3}[A-Z]{2}\d{2,3}',  # Format: A123BC777 (Russian format)
        r'[A-Z]{2}\d{3}[A-Z]{2}',      # Format: AB123CD
        r'\d{3}[A-Z]{3}',               # Format: 123ABC
        r'[A-Z]\d{4}[A-Z]{2}',         # Format: A1234BC
    ]
    
    @staticmethod
    def recognize_plate(image_base64: str) -> Optional[str]:
        """
        Recognize license plate from base64 encoded image using neural network models.
        
        Args:
            image_base64: Base64 encoded image string
            
        Returns:
            Recognized license plate string or None if not found
        """
        try:
            # Use the car plate detection service
            plate = CarPlateDetectionService.detect_plate_from_base64(image_base64)
            
            if plate:
                # Validate the plate format
                if LicensePlateRecognitionService.validate_plate_format(plate):
                    return plate
                else:
                    # Return even if format doesn't match (might be valid but not in our patterns)
                    print(f"⚠️ Plate detected but format not validated: {plate}")
                    return plate
            
            return None
            
        except Exception as e:
            print(f"❌ Error recognizing license plate: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    @staticmethod
    def validate_plate_format(plate: str) -> bool:
        """
        Validate if a license plate matches common formats.
        
        Args:
            plate: License plate string to validate
            
        Returns:
            True if format is valid, False otherwise
        """
        plate = plate.upper().replace(" ", "").replace("_", "")
        for pattern in LicensePlateRecognitionService.PLATE_PATTERNS:
            if re.match(pattern, plate):
                return True
        return False

