"""
Pydantic schemas for API responses
"""

from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime


class Detection(BaseModel):
    """Fire/Smoke detection result"""
    class_name: str
    confidence: float
    bbox: List[int]  # [x1, y1, x2, y2]


class FireAlert(BaseModel):
    """Fire alert event"""
    timestamp: str
    fire_detected: bool
    confidence: float
    detections_count: int
    frame_number: int
    severity: Optional[str] = "high"


class SystemStatus(BaseModel):
    """System status response"""
    status: str
    fire_detected: bool
    confidence: float
    detection_rate: float = 0.0
    stream_error: str = ""
    frames_processed: int
    timestamp: str
    active_connections: int
    total_alerts: int


class VideoUploadResponse(BaseModel):
    """Video upload response"""
    message: str
    filename: str
    timestamp: str


class StreamConfig(BaseModel):
    """Stream configuration"""
    camera_index: int = 0
    resolution: tuple = (640, 480)
    fps: int = 30


class AlertResponse(BaseModel):
    """Alert response"""
    total_alerts: int
    recent_alerts: List[Dict]
    timestamp: str
