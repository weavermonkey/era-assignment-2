from PIL import Image
import numpy as np
from sklearn.cluster import KMeans
import logging

def kmeans_palette(im: Image.Image, k: int = 5) -> list[str]:
    """Extract k dominant colors using KMeans clustering, return as hex strings."""
    from app.config import settings
    # Resize image to reduce processing time
    im_thumb = im.resize(settings.IMAGE_RESIZE_SIZE, Image.Resampling.LANCZOS)
    
    # Convert to RGB array
    img_array = np.array(im_thumb)
    pixels = img_array.reshape(-1, 3)
    
    # Apply KMeans clustering
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(pixels)
    
    # Get cluster centers (dominant colors)
    colors = kmeans.cluster_centers_.astype(int)
    
    # Convert to hex strings
    hex_colors = []
    for color in colors:
        r, g, b = color
        hex_color = f"#{r:02x}{g:02x}{b:02x}"
        hex_colors.append(hex_color)
    
    logging.info(f"Extracted {len(hex_colors)} colors: {hex_colors}")
    return hex_colors
