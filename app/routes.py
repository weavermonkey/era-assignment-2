from fastapi import APIRouter, File, Form, UploadFile, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from PIL import Image
from io import BytesIO
import logging
import os

from app.palette_extract import kmeans_palette
from app.palette_provider import fetch_ai_palette, Vibe
from app.wcag import best_text_for
from app.preview_renderer import render_preview

router = APIRouter()

# Configure logging
logging.basicConfig(level=logging.INFO)

@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Return the main HTML page."""
    return HTMLResponse(content="""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Slide Color Assistant</title>
    <link rel="stylesheet" href="/static/styles.css">
</head>
<body>
    <main class="container">
        <h1>Slide Color Assistant</h1>
        
        <form class="upload-form">
            <input type="file" id="file" accept="image/png,image/jpeg" required>
            
            <section class="vibe-toggle">
                <h2>Choose Your Vibe</h2>
                <input type="hidden" id="vibe" name="vibe" value="genz"/>
                <div class="vibe-cards">
                    <article class="vibe-card selected" data-vibe="genz">
                        <h3>Gen-Z</h3>
                        <p>Bold and vibrant with high contrast</p>
                        <div class="swatches">
                            <div class="swatch" style="background: #ff6b9d;"></div>
                            <div class="swatch" style="background: #45b7d1;"></div>
                            <div class="swatch" style="background: #96ceb4;"></div>
                            <div class="swatch" style="background: #feca57;"></div>
                        </div>
                    </article>
                    <article class="vibe-card" data-vibe="steampunk">
                        <h3>Steampunk</h3>
                        <p>Rich browns and brass with vintage feel</p>
                        <div class="swatches">
                            <div class="swatch" style="background: #8b4513;"></div>
                            <div class="swatch" style="background: #daa520;"></div>
                            <div class="swatch" style="background: #2f1b14;"></div>
                            <div class="swatch" style="background: #cd853f;"></div>
                        </div>
                    </article>
                    <article class="vibe-card" data-vibe="faux">
                        <h3>Faux</h3>
                        <p>Muted pastels with sophisticated tone</p>
                        <div class="swatches">
                            <div class="swatch" style="background: #d4a7a4;"></div>
                            <div class="swatch" style="background: #a8c4a2;"></div>
                            <div class="swatch" style="background: #c5b8a8;"></div>
                            <div class="swatch" style="background: #b8a8c5;"></div>
                        </div>
                    </article>
                </div>
            </section>
            
            <div class="actions">
                <button type="button" onclick="analyze()" class="btn-primary">Analyze (JSON)</button>
                <button type="button" onclick="preview()" class="btn-secondary">Render Preview (PNG)</button>
            </div>
        </form>
        
        <section class="results">
            <pre id="json" class="json-output"></pre>
            <img id="img" class="preview-image" style="display:none;">
        </section>
    </main>
    
    <script>
        // Card selection logic
        document.querySelectorAll('.vibe-card').forEach(card => {
            card.addEventListener('click', () => {
                document.querySelectorAll('.vibe-card').forEach(c => c.classList.remove('selected'));
                card.classList.add('selected');
                document.getElementById('vibe').value = card.dataset.vibe;
            });
        });
        
        async function analyze() {
            const file = document.getElementById('file').files[0];
            const vibe = document.getElementById('vibe').value;
            if (!file) { alert('Please select a file'); return; }
            
            const formData = new FormData();
            formData.append('file', file);
            formData.append('vibe', vibe);
            
            try {
                const response = await fetch('/analyze', { method: 'POST', body: formData });
                const data = await response.json();
                document.getElementById('json').textContent = JSON.stringify(data, null, 2);
            } catch (error) {
                document.getElementById('json').textContent = 'Error: ' + error.message;
            }
        }
        
        async function preview() {
            const file = document.getElementById('file').files[0];
            const vibe = document.getElementById('vibe').value;
            if (!file) { alert('Please select a file'); return; }
            
            const formData = new FormData();
            formData.append('file', file);
            formData.append('vibe', vibe);
            
            try {
                const response = await fetch('/preview', { method: 'POST', body: formData });
                const blob = await response.blob();
                const url = URL.createObjectURL(blob);
                const img = document.getElementById('img');
                img.src = url;
                img.style.display = 'block';
            } catch (error) {
                alert('Preview error: ' + error.message);
            }
        }
    </script>
</body>
</html>
    """)

@router.get("/health")
async def health():
    """Health check endpoint."""
    return {"ok": True}

@router.post("/analyze")
async def analyze_colors(file: UploadFile = File(...), vibe: str = Form(...)):
    """Analyze colors and return JSON response."""
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Invalid file type. PNG and JPEG only.")
    
    # Validate file size (3MB limit)
    file_bytes = await file.read()
    if len(file_bytes) > 3 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Maximum 3MB allowed.")
    
    # Validate vibe
    if vibe not in ["genz", "steampunk", "faux"]:
        raise HTTPException(status_code=400, detail="Invalid vibe. Must be genz, steampunk, or faux.")
    
    try:
        # 1. Validate and read file
        image = Image.open(BytesIO(file_bytes))
        
        # 2. Extract seed palette
        seed_palette = kmeans_palette(image, k=5)
        
        # 3. EXTERNAL AI CALL HAPPENS HERE
        ai_palette = fetch_ai_palette(seed_palette, vibe)
        
        # 4. Compute text suggestions
        text_choices = []
        for bg_color in seed_palette[:2]:  # Use first 2 colors for text suggestions
            text_color, contrast = best_text_for(bg_color)
            text_choices.append({
                "bg": bg_color,
                "text": text_color,
                "contrast": round(contrast, 1)
            })
        
        # 5. Return JSON response
        meta = {
            "vibe": vibe,
            "provider": "colormind",
            "source": "kmeans_extraction"
        }
        
        if not ai_palette:
            meta["error"] = "ai_unavailable"
        
        return {
            "seed_palette": seed_palette,
            "ai_palette": ai_palette,
            "text_choices": text_choices,
            "meta": meta
        }
        
    except Exception as e:
        logging.error(f"Error in analyze endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/preview")
async def preview_colors(file: UploadFile = File(...), vibe: str = Form(...)):
    """Generate preview image and return PNG."""
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Invalid file type. PNG and JPEG only.")
    
    # Validate file size (3MB limit)
    file_bytes = await file.read()
    if len(file_bytes) > 3 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Maximum 3MB allowed.")
    
    # Validate vibe
    if vibe not in ["genz", "steampunk", "faux"]:
        raise HTTPException(status_code=400, detail="Invalid vibe. Must be genz, steampunk, or faux.")
    
    try:
        # 1. Validate and read file
        image = Image.open(BytesIO(file_bytes))
        
        # 2. Extract seed palette
        seed_palette = kmeans_palette(image, k=5)
        
        # 3. EXTERNAL AI CALL HAPPENS HERE
        ai_palette = fetch_ai_palette(seed_palette, vibe)
        
        # 4. Render preview using AI colors or fallback to seeds
        preview_bytes = render_preview(file_bytes, seed_palette[0], ai_palette or seed_palette)
        
        # 5. Return PNG
        return Response(content=preview_bytes, media_type="image/png")
        
    except Exception as e:
        logging.error(f"Error in preview endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
