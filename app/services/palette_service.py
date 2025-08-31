from PIL import Image
from io import BytesIO
from typing import List
import logging

from app.palette_extract import kmeans_palette
from app.palette_provider import fetch_ai_palette
from app.wcag import best_text_for
from app.models import VibeType, TextChoice, MetaInfo, AnalyzeResponse
from app.exceptions import PaletteGenerationError
from app.config import settings

logger = logging.getLogger(__name__)

class PaletteService:
    """Service for palette generation and analysis."""
    
    def analyze_colors(self, file_bytes: bytes, vibe: VibeType) -> AnalyzeResponse:
        """
        Analyze colors from an image and generate palettes.
        
        Args:
            file_bytes: The image file bytes
            vibe: The vibe type for palette generation
            
        Returns:
            AnalyzeResponse with palettes and text choices
            
        Raises:
            PaletteGenerationError: If analysis fails
        """
        try:
            # 1. Load and validate image
            image = Image.open(BytesIO(file_bytes))
            
            # 2. Extract seed palette
            seed_palette = kmeans_palette(image, k=settings.DEFAULT_KMEANS_K)
            logger.info(f"Extracted seed palette: {seed_palette}")
            
            # 3. Generate AI palette
            ai_palette = fetch_ai_palette(seed_palette, vibe.value)
            logger.info(f"Generated AI palette: {ai_palette}")
            
            # 4. Compute text suggestions
            text_choices = self._generate_text_choices(seed_palette)
            
            # 5. Create metadata
            meta = MetaInfo(
                vibe=vibe.value,
                provider="colormind",
                source="kmeans_extraction",
                error="ai_unavailable" if not ai_palette else None
            )
            
            return AnalyzeResponse(
                seed_palette=seed_palette,
                ai_palette=ai_palette or [],
                text_choices=text_choices,
                meta=meta
            )
            
        except Exception as e:
            logger.error(f"Error in palette analysis: {e}")
            raise PaletteGenerationError(f"Failed to analyze colors: {str(e)}")
    
    def _generate_text_choices(self, seed_palette: List[str]) -> List[TextChoice]:
        """
        Generate text color suggestions for background colors.
        
        Args:
            seed_palette: List of background colors
            
        Returns:
            List of text choices with contrast ratios
        """
        text_choices = []
        
        # Use first 2 colors for text suggestions
        for bg_color in seed_palette[:2]:
            text_color, contrast = best_text_for(bg_color)
            text_choices.append(TextChoice(
                bg=bg_color,
                text=text_color,
                contrast=round(contrast, 1)
            ))
        
        return text_choices

# Global service instance
palette_service = PaletteService()

