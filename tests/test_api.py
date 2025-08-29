import pytest
from fastapi.testclient import TestClient
from PIL import Image
import io
import os

from app.main import app

client = TestClient(app)

@pytest.fixture
def sample_image():
    """Create a sample PNG image for testing."""
    img = Image.new('RGB', (100, 100), color='red')
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    return img_byte_arr

def test_health_endpoint():
    """GET /health returns 200 and {"ok": true}"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"ok": True}

def test_analyze_endpoint(sample_image):
    """POST /analyze with sample PNG fixture returns expected structure"""
    files = {"file": ("test.png", sample_image, "image/png")}
    data = {"vibe": "genz"}
    
    response = client.post("/analyze", files=files, data=data)
    assert response.status_code == 200
    
    result = response.json()
    
    # Check seed palette
    assert "seed_palette" in result
    assert len(result["seed_palette"]) == 5
    assert all(color.startswith("#") for color in result["seed_palette"])
    
    # Check AI palette (may be empty if API fails)
    assert "ai_palette" in result
    assert len(result["ai_palette"]) in [0, 5]
    if result["ai_palette"]:
        assert all(color.startswith("#") for color in result["ai_palette"])
    
    # Check text choices
    assert "text_choices" in result
    assert len(result["text_choices"]) > 0
    assert result["text_choices"][0]["text"] in ["#000000", "#ffffff"]
    
    # Check meta
    assert "meta" in result
    assert result["meta"]["vibe"] == "genz"
    assert result["meta"]["provider"] == "colormind"
    assert result["meta"]["source"] == "kmeans_extraction"

def test_preview_endpoint(sample_image):
    """POST /preview with sample PNG fixture returns PNG image"""
    files = {"file": ("test.png", sample_image, "image/png")}
    data = {"vibe": "steampunk"}
    
    response = client.post("/preview", files=files, data=data)
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    
    # Check response body size (more realistic minimum)
    assert len(response.content) > 5 * 1024  # > 5KB
    
    # Verify it's valid PNG data
    assert response.content.startswith(b'\x89PNG\r\n\x1a\n')

def test_file_validation():
    """Test file size limits and type restrictions"""
    # Test invalid file type
    files = {"file": ("test.txt", b"not an image", "text/plain")}
    data = {"vibe": "genz"}
    
    response = client.post("/analyze", files=files, data=data)
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]
    
    # Test large file (create a large fake image)
    large_image = b"fake image data" * (4 * 1024 * 1024)  # 4MB
    files = {"file": ("large.png", large_image, "image/png")}
    
    response = client.post("/analyze", files=files, data=data)
    assert response.status_code == 400
    assert "File too large" in response.json()["detail"]
    
    # Test invalid vibe
    small_image = Image.new('RGB', (10, 10), color='blue')
    img_byte_arr = io.BytesIO()
    small_image.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    
    files = {"file": ("test.png", img_byte_arr, "image/png")}
    data = {"vibe": "invalid_vibe"}
    
    response = client.post("/analyze", files=files, data=data)
    assert response.status_code == 400
    assert "Invalid vibe" in response.json()["detail"]

def test_different_vibes(sample_image):
    """Test that different vibes work correctly"""
    vibes = ["genz", "steampunk", "faux"]
    
    for vibe in vibes:
        files = {"file": ("test.png", sample_image, "image/png")}
        data = {"vibe": vibe}
        
        response = client.post("/analyze", files=files, data=data)
        assert response.status_code == 200
        
        result = response.json()
        assert result["meta"]["vibe"] == vibe
