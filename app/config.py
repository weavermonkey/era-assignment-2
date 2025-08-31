import os
from typing import Dict, List

class Settings:
    """Application configuration settings."""
    
    # Environment
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = ENVIRONMENT == "development"
    
    # Server
    PORT: int = int(os.getenv("PORT", "8000"))
    HOST: str = "0.0.0.0"
    
    # File upload limits
    MAX_FILE_SIZE: int = 3 * 1024 * 1024  # 3MB
    ALLOWED_IMAGE_TYPES: List[str] = ["image/png", "image/jpeg", "image/jpg"]
    
    # Color extraction
    DEFAULT_KMEANS_K: int = 5
    IMAGE_RESIZE_SIZE: tuple = (200, 200)
    
    # AI API settings
    COLORMIND_API_URL: str = "http://colormind.io/api/"
    AI_API_TIMEOUT: int = 10
    
    # Preview settings
    PREVIEW_WIDTH: int = 1280
    PREVIEW_HEIGHT: int = 720
    PREVIEW_QUALITY: int = 95
    
    # Vibe color palettes
    VIBE_PALETTES: Dict[str, List[str]] = {
        "genz": [
            "#ff6b9d", "#45b7d1", "#96ceb4", "#feca57", "#ff9ff3",
            "#54a0ff", "#5f27cd", "#00d2d3", "#ff9f43", "#10ac84"
        ],
        "steampunk": [
            "#8b4513", "#daa520", "#2f1b14", "#cd853f", "#f4e4bc",
            "#654321", "#b8860b", "#8b7355", "#daa520", "#f5deb3"
        ],
        "faux": [
            "#d4a7a4", "#a8c4a2", "#c5b8a8", "#b8a8c5", "#e6d7c3",
            "#c8a2c8", "#a8d8ea", "#aa96da", "#fcb1a6", "#ffd3a5"
        ]
    }
    
    # Font paths for different environments
    FONT_PATHS: List[str] = [
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/default/Type1/n019003l.pfb",
    ]

# Global settings instance
settings = Settings()

