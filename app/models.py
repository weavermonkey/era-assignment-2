from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from enum import Enum

class VibeType(str, Enum):
    GENZ = "genz"
    STEAMPUNK = "steampunk"
    FAUX = "faux"

class AnalyzeRequest(BaseModel):
    vibe: VibeType = Field(..., description="The vibe type for palette generation")

class TextChoice(BaseModel):
    bg: str = Field(..., description="Background color in hex format")
    text: str = Field(..., description="Text color in hex format")
    contrast: float = Field(..., description="Contrast ratio")

class MetaInfo(BaseModel):
    vibe: str = Field(..., description="The vibe used for generation")
    provider: str = Field(..., description="AI provider used")
    source: str = Field(..., description="Source of color extraction")
    error: Optional[str] = Field(None, description="Error message if AI unavailable")

class AnalyzeResponse(BaseModel):
    seed_palette: List[str] = Field(..., description="Extracted colors from image")
    ai_palette: List[str] = Field(..., description="AI-generated palette")
    text_choices: List[TextChoice] = Field(..., description="Text color suggestions")
    meta: MetaInfo = Field(..., description="Metadata about the analysis")

class HealthResponse(BaseModel):
    ok: bool = Field(..., description="Health status")

