def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def luminance(r: int, g: int, b: int) -> float:
    """Calculate relative luminance of RGB color."""
    # Convert to sRGB
    def to_srgb(c):
        c = c / 255.0
        if c <= 0.03928:
            return c / 12.92
        else:
            return ((c + 0.055) / 1.055) ** 2.4
    
    r_srgb = to_srgb(r)
    g_srgb = to_srgb(g)
    b_srgb = to_srgb(b)
    
    # Calculate luminance
    return 0.2126 * r_srgb + 0.7152 * g_srgb + 0.0722 * b_srgb

def contrast_ratio(l1: float, l2: float) -> float:
    """Calculate contrast ratio between two luminances."""
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)

def best_text_for(bg_hex: str) -> tuple[str, float]:
    """Return best text color ("#000000" or "#ffffff") and contrast ratio for given background."""
    bg_r, bg_g, bg_b = hex_to_rgb(bg_hex)
    bg_luminance = luminance(bg_r, bg_g, bg_b)
    
    # Test black text
    black_luminance = luminance(0, 0, 0)
    black_contrast = contrast_ratio(bg_luminance, black_luminance)
    
    # Test white text
    white_luminance = luminance(255, 255, 255)
    white_contrast = contrast_ratio(bg_luminance, white_luminance)
    
    # Choose the better contrast
    if black_contrast >= white_contrast:
        return "#000000", black_contrast
    else:
        return "#ffffff", white_contrast
