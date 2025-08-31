from fastapi import HTTPException
from typing import Optional

class SlideColorAssistantException(Exception):
    """Base exception for the application."""
    pass

class FileValidationError(SlideColorAssistantException):
    """Raised when file validation fails."""
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)

class PaletteGenerationError(SlideColorAssistantException):
    """Raised when palette generation fails."""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)

class PreviewGenerationError(SlideColorAssistantException):
    """Raised when preview generation fails."""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)

def create_http_exception(exception: SlideColorAssistantException) -> HTTPException:
    """Convert custom exceptions to FastAPI HTTPExceptions."""
    return HTTPException(
        status_code=exception.status_code,
        detail=exception.message
    )

