from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class ImageSource(str, Enum):
    ai_generate = "ai_generate"
    stock = "stock"
    upload = "upload"


class AspectRatio(str, Enum):
    vertical = "9:16"
    horizontal = "16:9"


class SceneRequest(BaseModel):
    text: str
    image_source: ImageSource
    image_prompt: Optional[str] = None
    image_style: str = "realistic"
    image_url: Optional[str] = None
    image_file_id: Optional[str] = None
    duration: int = 5


class VideoRequest(BaseModel):
    title: str
    scenes: List[SceneRequest]
    voice_provider: str = "elevenlabs"
    voice_id: str = ""
    aspect_ratio: AspectRatio = AspectRatio.vertical
    subtitle_style: str = "default"


class ImageGenerateRequest(BaseModel):
    prompt: str
    style: str = "realistic"
    aspect_ratio: AspectRatio = AspectRatio.vertical


class StockSearchRequest(BaseModel):
    query: str
    provider: str = "unsplash"
    limit: int = 10
