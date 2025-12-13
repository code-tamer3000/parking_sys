"""
Mock License Plate Recognition Service
In a real implementation, this would use a neural network model
to recognize license plates from images.
"""
import base64
import re
from typing import Optional
import random

class LicensePlateRecognitionService:
    """
    Mock service for license plate recognition.
    In production, this would use a trained neural network model.
    """
    
    # Mock patterns for license plates (Latin characters only)
    PLATE_PATTERNS = [
        r'[A-Z]\d{3}[A-Z]{2}\d{2,3}',  # Format: A123BC777
        r'[A-Z]{2}\d{3}[A-Z]{2}',      # Format: AB123CD
        r'\d{3}[A-Z]{3}',               # Format: 123ABC
        r'[A-Z]\d{4}[A-Z]{2}',         # Format: A1234BC
    ]
    
    # Mock license plates for testing (Latin characters only)
    MOCK_PLATES = [
        "A123BC777", "B456DE777", "E789FG777", "K012LM777",
        "N345OP777", "R678ST777", "U901FX777", "C234SH777"
    ]
    
    @staticmethod
    def recognize_plate(image_base64: str) -> Optional[str]:
        """
        Mock license plate recognition from base64 encoded image.
        
        Args:
            image_base64: Base64 encoded image string
            
        Returns:
            Recognized license plate string or None if not found
        """
        # In a real implementation, this would:
        # 1. Decode the base64 image
        # 2. Preprocess the image
        # 3. Run it through a neural network model
        # 4. Extract and return the license plate text
        
        # Mock implementation: Try to extract license plate from mock image data
        try:
            # Decode the base64 string to get the text
            decoded = base64.b64decode(image_base64).decode('utf-8')
            
            # Try to extract license plate from the decoded text
            # The mock_client.py now includes license plate in the format:
            # "Mock image data for CAM-... - License Plate: AB123CD"
            if "License Plate:" in decoded:
                plate = decoded.split("License Plate:")[-1].strip()
                # Validate the extracted plate
                if LicensePlateRecognitionService.validate_plate_format(plate):
                    return plate
            
            # Fallback: try regex extraction
            extracted = LicensePlateRecognitionService.extract_plate_from_text(decoded)
            if extracted:
                return extracted
        except Exception as e:
            print(f"Error extracting license plate from mock data: {e}")
        
        # Fallback: randomly return a plate or None (for backward compatibility)
        if random.random() > 0.1:  # 90% success rate
            return random.choice(LicensePlateRecognitionService.MOCK_PLATES)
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
        plate = plate.upper().replace(" ", "")
        for pattern in LicensePlateRecognitionService.PLATE_PATTERNS:
            if re.match(pattern, plate):
                return True
        return False
    
    @staticmethod
    def extract_plate_from_text(text: str) -> Optional[str]:
        """
        Extract license plate from text using regex patterns.
        This is a fallback method if OCR/ML fails.
        
        Args:
            text: Text string that might contain a license plate
            
        Returns:
            Extracted license plate or None
        """
        text = text.upper().replace(" ", "")
        for pattern in LicensePlateRecognitionService.PLATE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                return match.group()
        return None

