from PIL import Image, ImageDraw, ImageFont
import io
import logging
import colorsys
import os

def get_best_font(size: int) -> ImageFont.FreeTypeFont:
    """Get the best available font for Amazon Linux EC2."""
    font_paths = [
        # Amazon Linux 2023 paths
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
        # Amazon Linux 2 paths
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        # Generic Linux paths
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        # Liberation fonts (common on RHEL/CentOS/Amazon Linux)
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
        # Fallback - basic fonts that should exist
        "/usr/share/fonts/default/Type1/n019003l.pfb",
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                logging.info(f"Using font: {font_path} at size {size}")
                return ImageFont.truetype(font_path, size)
            except Exception as e:
                logging.warning(f"Failed to load font {font_path}: {e}")
                continue
    
    # Ultimate fallback
    logging.warning("No TrueType fonts found, using PIL default")
    return ImageFont.load_default()

def render_preview(base_img_bytes: bytes, bg_hex: str, accents: list[str]) -> bytes:
    """Render PNG preview optimized for Amazon Linux EC2. Return PNG bytes."""
    try:
        # Create 1280x720 canvas
        width, height = 1280, 720
        img = Image.new('RGB', (width, height), bg_hex)
        draw = ImageDraw.Draw(img)
        
        # Get fonts optimized for EC2
        title_font = get_best_font(64)      # Slightly smaller for compatibility
        subtitle_font = get_best_font(26)
        body_font = get_best_font(18)
        
        # Calculate text color based on background
        from app.wcag import best_text_for
        text_color, contrast = best_text_for(bg_hex)
        
        # Create a lighter/darker version of background for subtle elements
        bg_rgb = tuple(int(bg_hex[i:i+2], 16) for i in (1, 3, 5))
        try:
            bg_hsv = colorsys.rgb_to_hsv(bg_rgb[0]/255, bg_rgb[1]/255, bg_rgb[2]/255)
            overlay_lightness = min(1.0, bg_hsv[2] + 0.1) if bg_hsv[2] < 0.5 else max(0.0, bg_hsv[2] - 0.1)
            overlay_rgb = colorsys.hsv_to_rgb(bg_hsv[0], bg_hsv[1] * 0.5, overlay_lightness)
            overlay_color = tuple(int(c * 255) for c in overlay_rgb)
        except:
            # Fallback if colorsys has issues
            overlay_color = tuple(min(255, max(0, c + 30)) for c in bg_rgb)
        
        # Add subtle top gradient bar
        gradient_height = 8
        for y in range(gradient_height):
            alpha = (gradient_height - y) / gradient_height * 0.3
            color = tuple(int(bg_rgb[i] * (1-alpha) + overlay_color[i] * alpha) for i in range(3))
            draw.rectangle([0, y, width, y+1], fill=color)
        
        # Main title
        title = "Quarterly Update"
        
        # Calculate title positioning - handle font measurement more safely
        try:
            title_bbox = draw.textbbox((0, 0), title, font=title_font)
            title_width = title_bbox[2] - title_bbox[0]
            title_height = title_bbox[3] - title_bbox[1]
        except:
            # Fallback text measurement
            title_width = len(title) * 32  # Rough estimate
            title_height = 64
        
        title_x = (width - title_width) // 2
        title_y = 80
        
        # Add subtle shadow for title
        shadow_offset = 2
        shadow_color = tuple(max(0, c-40) for c in (bg_rgb if text_color == "#ffffff" else (200, 200, 200)))
        draw.text((title_x + shadow_offset, title_y + shadow_offset), title, fill=shadow_color, font=title_font)
        draw.text((title_x, title_y), title, fill=text_color, font=title_font)
        
        # Subtitle
        subtitle = "Performance Metrics"
        try:
            subtitle_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
            subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
        except:
            subtitle_width = len(subtitle) * 14
        
        subtitle_x = (width - subtitle_width) // 2
        subtitle_y = title_y + title_height + 25
        draw.text((subtitle_x, subtitle_y), subtitle, fill=text_color, font=subtitle_font)
        
        # Create color palette strip (main feature)
        if len(accents) >= 3:
            strip_y = height // 2 - 50
            strip_height = 100
            strip_width = width - 200
            strip_x = (width - strip_width) // 2
            
            # Background for the strip
            strip_bg = tuple(int(c * 0.95) for c in overlay_color)
            draw.rectangle([strip_x-5, strip_y-5, strip_x + strip_width+5, strip_y + strip_height+5], 
                          fill=strip_bg, outline=text_color, width=1)
            
            # Draw color swatches
            swatch_width = strip_width // min(len(accents), 5)
            for i, color in enumerate(accents[:5]):
                swatch_x = strip_x + (i * swatch_width)
                
                # Main color swatch
                draw.rectangle([swatch_x+2, strip_y+2, swatch_x + swatch_width-4, strip_y + strip_height-2], 
                              fill=color, outline="#000000", width=1)
                
                # Add color hex label below
                hex_label = color.upper()
                try:
                    label_bbox = draw.textbbox((0, 0), hex_label, font=body_font)
                    label_width = label_bbox[2] - label_bbox[0]
                except:
                    label_width = len(hex_label) * 10
                
                label_x = swatch_x + (swatch_width - label_width) // 2
                label_y = strip_y + strip_height + 15
                draw.text((label_x, label_y), hex_label, fill=text_color, font=body_font)
        
        # Key metrics section with boxes
        metrics_y = strip_y + strip_height + 70
        metrics = [
            "Growth +8.5%",
            "Revenue $2.3M", 
            "Users +12.4K"
        ]
        
        # Create metric boxes
        if len(accents) >= 2:
            box_width = min(200, (width - 300) // 3)
            box_height = 70
            total_boxes_width = len(metrics) * box_width + (len(metrics) - 1) * 30
            start_x = (width - total_boxes_width) // 2
            
            for i, metric in enumerate(metrics):
                box_x = start_x + (i * (box_width + 30))
                accent_color = accents[i % len(accents)]
                
                # Metric box with accent color
                draw.rectangle([box_x, metrics_y, box_x + box_width, metrics_y + box_height], 
                              fill=accent_color, outline=text_color, width=2)
                
                # Metric text - ensure good contrast
                metric_color, _ = best_text_for(accent_color)
                
                # Center the metric text
                try:
                    metric_bbox = draw.textbbox((0, 0), metric, font=body_font)
                    metric_width = metric_bbox[2] - metric_bbox[0]
                except:
                    metric_width = len(metric) * 10
                
                text_x = box_x + (box_width - metric_width) // 2
                text_y = metrics_y + (box_height - 18) // 2
                draw.text((text_x, text_y), metric, fill=metric_color, font=body_font)
        
        # Add corner accents if we have colors
        if len(accents) >= 2:
            corner_size = 30
            # Top right
            draw.rectangle([width-corner_size-15, 15, width-15, 15+corner_size], fill=accents[0])
            # Bottom left
            draw.rectangle([15, height-corner_size-15, 15+corner_size, height-15], 
                          fill=accents[1 % len(accents)])
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG', quality=95)
        img_byte_arr.seek(0)
        
        logging.info(f"EC2-optimized preview rendered: bg={bg_hex}, accents={len(accents)}")
        return img_byte_arr.getvalue()
        
    except Exception as e:
        logging.error(f"Error in EC2 preview renderer: {e}")
        # Simple error image that will definitely work
        error_img = Image.new('RGB', (1280, 720), '#cc0000')
        draw = ImageDraw.Draw(error_img)
        
        error_font = get_best_font(32)
        error_text = "Preview Error - Check Logs"
        
        try:
            error_bbox = draw.textbbox((0, 0), error_text, font=error_font)
            error_width = error_bbox[2] - error_bbox[0]
        except:
            error_width = len(error_text) * 16
        
        error_x = (1280 - error_width) // 2
        draw.text((error_x, 340), error_text, fill='white', font=error_font)
        
        img_byte_arr = io.BytesIO()
        error_img.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()