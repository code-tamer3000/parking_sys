from fastapi import APIRouter, HTTPException
from pathlib import Path
import os

router = APIRouter()

# Image storage directory (same as in websocket.py)
IMAGE_STORAGE_DIR = Path("uploads/images")


@router.delete("/{image_filename}")
def delete_image(image_filename: str):
    """Delete an image file by filename"""
    # Security: prevent path traversal
    if ".." in image_filename or "/" in image_filename or "\\" in image_filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    image_path = IMAGE_STORAGE_DIR / image_filename
    
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    
    try:
        os.remove(image_path)
        return {"message": f"Image {image_filename} deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting image: {str(e)}")


@router.get("/")
def list_images():
    """List all saved images"""
    try:
        images = []
        if IMAGE_STORAGE_DIR.exists():
            for image_file in IMAGE_STORAGE_DIR.glob("*.jpg"):
                stat = image_file.stat()
                images.append({
                    "filename": image_file.name,
                    "size": stat.st_size,
                    "created": stat.st_ctime
                })
        # Sort by creation time (newest first)
        images.sort(key=lambda x: x["created"], reverse=True)
        return {"images": images, "count": len(images)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing images: {str(e)}")

