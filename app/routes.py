from fastapi import APIRouter, File, Form, UploadFile, Request, Depends
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates

from app.models import VibeType, HealthResponse
from app.services.palette_service import palette_service
from app.services.preview_service import preview_service
from app.validators import validate_upload_file, validate_vibe, validate_image_file
from app.exceptions import create_http_exception
from app.config import settings
from app.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)

@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Return the main HTML page."""
    templates = Jinja2Templates(directory="app/templates")
    return templates.TemplateResponse("index.html", {"request": request})

@router.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return HealthResponse(ok=True)

@router.post("/analyze", response_model=dict)
async def analyze_colors(file: UploadFile = File(...), vibe: str = Form(...)):
    """Analyze colors and return JSON response."""
    try:
        # Validate inputs
        file_bytes = await validate_upload_file(file)
        validate_image_file(file_bytes)
        validated_vibe = validate_vibe(vibe)
        
        # Process with service
        result = palette_service.analyze_colors(file_bytes, validated_vibe)
        return result.model_dump()
        
    except Exception as e:
        logger.error(f"Error in analyze endpoint: {e}")
        if hasattr(e, 'status_code'):
            raise create_http_exception(e)
        raise create_http_exception(Exception("Internal server error"))

@router.post("/preview")
async def preview_colors(file: UploadFile = File(...), vibe: str = Form(...)):
    """Generate preview image and return PNG."""
    try:
        # Validate inputs
        file_bytes = await validate_upload_file(file)
        validate_image_file(file_bytes)
        validated_vibe = validate_vibe(vibe)
        
        # Process with service
        preview_bytes = preview_service.generate_preview(file_bytes, validated_vibe)
        return Response(content=preview_bytes, media_type="image/png")
        
    except Exception as e:
        logger.error(f"Error in preview endpoint: {e}")
        if hasattr(e, 'status_code'):
            raise create_http_exception(e)
        raise create_http_exception(Exception("Internal server error"))
