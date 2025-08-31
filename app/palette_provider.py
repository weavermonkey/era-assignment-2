from typing import Literal
import requests
import logging
import json
import random

Vibe = Literal["genz", "steampunk", "faux"]

def hex_to_rgb(hex_color: str) -> list[int]:
    """Convert hex color to RGB list."""
    hex_color = hex_color.lstrip('#')
    return [int(hex_color[i:i+2], 16) for i in (0, 2, 4)]

def get_vibe_colors(vibe: Vibe) -> list[str]:
    """Get vibe-specific color palettes."""
    from app.config import settings
    return settings.VIBE_PALETTES.get(vibe, settings.VIBE_PALETTES["genz"])

def fetch_ai_palette(seed_palette: list[str], vibe: Vibe) -> list[str]:
    """Generate vibe-specific palette based on seed colors and vibe."""
    try:
        # Get vibe-specific colors
        vibe_colors = get_vibe_colors(vibe)
        
        # Try to use Colormind API first
        try:
            # Convert seed colors to RGB format for API
            seed_rgb = [hex_to_rgb(color) for color in seed_palette[:2]]  # Use first 2 colors as seeds
            
            # Prepare request payload
            payload = {
                "model": "default",
                "input": seed_rgb + ["N", "N", "N"]  # Fill remaining slots with "N"
            }
            
            logging.info(f"Calling Colormind API with vibe: {vibe}, seeds: {seed_rgb}")
            
            # Make API call with timeout
            from app.config import settings
            response = requests.post(
                settings.COLORMIND_API_URL,
                json=payload,
                timeout=settings.AI_API_TIMEOUT
            )
            response.raise_for_status()
            
            # Parse response
            data = response.json()
            result_colors = data.get("result", [])
            
            if result_colors and len(result_colors) == 5:
                # Convert RGB back to hex
                hex_colors = []
                for rgb in result_colors:
                    r, g, b = rgb
                    hex_color = f"#{r:02x}{g:02x}{b:02x}"
                    hex_colors.append(hex_color)
                
                logging.info(f"AI palette generated: {hex_colors}")
                return hex_colors
                
        except Exception as e:
            logging.warning(f"Colormind API failed, using vibe-specific fallback: {e}")
        
        # Fallback: Use vibe-specific colors with some randomization
        logging.info(f"Using vibe-specific palette for: {vibe}")
        
        # Mix vibe colors with some seed colors for variety
        mixed_palette = []
        vibe_colors_copy = vibe_colors.copy()
        random.shuffle(vibe_colors_copy)
        
        # Take 3 vibe colors and 2 seed colors
        mixed_palette.extend(vibe_colors_copy[:3])
        mixed_palette.extend(seed_palette[:2])
        
        # Shuffle the final palette
        random.shuffle(mixed_palette)
        
        logging.info(f"Vibe-specific palette generated: {mixed_palette}")
        return mixed_palette
        
    except Exception as e:
        logging.error(f"Error generating palette: {e}")
        return []
