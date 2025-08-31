from typing import List
import logging

from app.palette_extract import kmeans_palette
from app.palette_provider import fetch_ai_palette
from app.preview_renderer import render_preview
from app.models import VibeType
from app.exceptions import PreviewGenerationError
from app.config import settings

logger = logging.getLogger(__name__)

class PreviewService:
    """Service for preview image generation."""
    
    def generate_preview(self, file_bytes: bytes, vibe: VibeType) -> bytes:
        """
        Generate a preview image from uploaded file and vibe.
        
        Args:
            file_bytes: The image file bytes
            vibe: The vibe type for palette generation
            
        Returns:
            PNG image bytes
            
        Raises:
            PreviewGenerationError: If preview generation fails
        """
        try:
            from PIL import Image
            from io import BytesIO
            
            # 1. Load image
            image = Image.open(BytesIO(file_bytes))
            
            # 2. Extract seed palette
            seed_palette = kmeans_palette(image, k=settings.DEFAULT_KMEANS_K)
            logger.info(f"Extracted seed palette for preview: {seed_palette}")
            
            # 3. Generate AI palette
            ai_palette = fetch_ai_palette(seed_palette, vibe.value)
            logger.info(f"Generated AI palette for preview: {ai_palette}")
            
            # 4. Render preview using AI colors or fallback to seeds
            preview_bytes = render_preview(
                file_bytes, 
                seed_palette[0], 
                ai_palette or seed_palette
            )
            
            logger.info(f"Preview generated successfully, size: {len(preview_bytes)} bytes")
            return preview_bytes
            
        except Exception as e:
            logger.error(f"Error in preview generation: {e}")
            raise PreviewGenerationError(f"Failed to generate preview: {str(e)}")

# Global service instance
preview_service = PreviewService()

