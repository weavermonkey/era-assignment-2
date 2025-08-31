from fastapi import UploadFile
from app.exceptions import FileValidationError
from app.config import settings
from app.models import VibeType
import logging

logger = logging.getLogger(__name__)

async def validate_upload_file(file: UploadFile) -> bytes:
    """
    Validate uploaded file and return its bytes.
    
    Args:
        file: The uploaded file
        
    Returns:
        File bytes if validation passes
        
    Raises:
        FileValidationError: If validation fails
    """
    # Validate file type
    if not file.content_type or not file.content_type.startswith('image/'):
        raise FileValidationError("Invalid file type. PNG and JPEG only.")
    
    # Validate file size
    file_bytes = b""
    try:
        file_bytes = await file.read()
        if len(file_bytes) > settings.MAX_FILE_SIZE:
            raise FileValidationError("File too large. Maximum 3MB allowed.")
    except Exception as e:
        logger.error(f"Error reading file: {e}")
        if "File too large" in str(e):
            raise FileValidationError("File too large. Maximum 3MB allowed.")
        raise FileValidationError("Error reading uploaded file.")
    
    logger.info(f"File validated successfully: {file.filename}, size: {len(file_bytes)} bytes")
    return file_bytes

def validate_vibe(vibe: str) -> VibeType:
    """
    Validate vibe parameter.
    
    Args:
        vibe: The vibe string to validate
        
    Returns:
        Validated VibeType enum
        
    Raises:
        FileValidationError: If vibe is invalid
    """
    try:
        return VibeType(vibe)
    except ValueError:
        valid_vibes = [v.value for v in VibeType]
        raise FileValidationError(f"Invalid vibe. Must be one of: {', '.join(valid_vibes)}")

def validate_image_file(file_bytes: bytes) -> bool:
    """
    Validate that file bytes represent a valid image.
    
    Args:
        file_bytes: The file bytes to validate
        
    Returns:
        True if valid image
        
    Raises:
        FileValidationError: If not a valid image
    """
    try:
        from PIL import Image
        from io import BytesIO
        
        image = Image.open(BytesIO(file_bytes))
        image.verify()  # Verify the image is valid
        return True
    except Exception as e:
        logger.error(f"Image validation failed: {e}")
        raise FileValidationError("Invalid image file.")

