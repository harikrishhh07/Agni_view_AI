"""
Main FastAPI application for Agniview AI - Forest Fire Detection System
"""

import os
import cv2
import asyncio
import base64
import json
from statistics import mean
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, WebSocket, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import numpy as np
from dotenv import load_dotenv

from services.fire_detector import FireDetector
from services.stream_manager import StreamManager
from models.schemas import FireAlert, SystemStatus
from utils.logger import setup_logger

# Initialize logger
logger = setup_logger(__name__)

# Load environment variables from backend/.env
load_dotenv()


def env_bool(name: str, default: bool = False) -> bool:
    """Read boolean environment variables safely."""
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}

# Initialize FastAPI app
app = FastAPI(
    title="Agniview AI - Fire Detection System",
    description="Real-time forest fire detection using YOLOv8",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global services
fire_detector = FireDetector(
    model_name=os.getenv("MODEL_URL") or os.getenv("MODEL_NAME", "yolov8n.pt"),
    confidence_threshold=float(os.getenv("CONFIDENCE_THRESHOLD", "0.5")),
    fire_confidence_threshold=float(os.getenv("FIRE_CONFIDENCE_THRESHOLD", "0.55")),
    smoke_confidence_threshold=float(os.getenv("SMOKE_CONFIDENCE_THRESHOLD", "0.45")),
    allow_mock_detector=env_bool("ALLOW_MOCK_DETECTOR", False),
    enable_color_fallback=env_bool("ENABLE_COLOR_FALLBACK", True)
)
stream_manager = StreamManager(
    alert_cooldown=float(os.getenv("ALERT_COOLDOWN", "5")),
    min_consecutive_frames=int(os.getenv("ALERT_MIN_CONSECUTIVE_FRAMES", "3")),
    release_frames=int(os.getenv("ALERT_RELEASE_FRAMES", "5")),
    confidence_smoothing_alpha=float(os.getenv("CONFIDENCE_SMOOTHING_ALPHA", "0.35"))
)
active_connections: dict = {}
fire_alerts: list = []

# Constants
MAX_ALERTS = int(os.getenv("MAX_ALERTS", "100"))


@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    logger.info("Agniview AI - Fire Detection System starting...")
    logger.info(f"YOLOv8 Model loaded: {fire_detector.model is not None}")
    logger.info("WebSocket connections ready")


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on shutdown"""
    logger.info("Shutting down Agniview AI...")
    stream_manager.stop_stream()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Agniview AI - Forest Fire Detection System",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "status": "/status",
            "alerts": "/alerts",
            "alerts-report": "/alerts/report",
            "video": "/video",
            "ws": "/ws",
            "upload-video": "/upload-video",
            "upload-image": "/upload-image",
            "detect-image": "/detect-image",
            "model-info": "/model-info"
        }
    }


@app.get("/status")
async def get_status():
    """Get current system status"""
    frame_count, fire_detected, confidence = stream_manager.get_stats()
    detection_rate = stream_manager.get_detection_rate()
    
    return SystemStatus(
        status="active",
        fire_detected=fire_detected,
        confidence=float(confidence),
        detection_rate=float(detection_rate),
        stream_error=stream_manager.get_last_error(),
        frames_processed=frame_count,
        timestamp=datetime.now().isoformat(),
        active_connections=len(active_connections),
        total_alerts=len(fire_alerts)
    ).dict()


@app.get("/alerts")
async def get_alerts(limit: int = 50):
    """Get fire detection alerts"""
    return {
        "total_alerts": len(fire_alerts),
        "recent_alerts": fire_alerts[-limit:],
        "timestamp": datetime.now().isoformat()
    }


@app.post("/alerts/clear")
async def clear_alerts():
    """Clear alert history"""
    global fire_alerts
    fire_alerts = []
    return {"message": "Alerts cleared", "timestamp": datetime.now().isoformat()}


@app.get("/alerts/report")
async def get_alert_report():
    """Return timing-focused analytics for fire alert history."""
    if len(fire_alerts) == 0:
        return {
            "generated_at": datetime.now().isoformat(),
            "total_alerts": 0,
            "monitoring_duration_seconds": 0.0,
            "average_confidence": 0.0,
            "max_confidence": 0.0,
            "min_confidence": 0.0,
            "average_interval_seconds": 0.0,
            "alerts_per_minute": 0.0,
            "timeline": [],
        }

    def parse_ts(value: str) -> datetime:
        cleaned = value.replace("Z", "+00:00")
        return datetime.fromisoformat(cleaned)

    sorted_alerts = sorted(
        fire_alerts,
        key=lambda item: item.get("timestamp", "")
    )

    parsed_timestamps = [parse_ts(item["timestamp"]) for item in sorted_alerts if item.get("timestamp")]
    confidences = [float(item.get("confidence", 0.0)) for item in sorted_alerts]

    first_ts = parsed_timestamps[0]
    last_ts = parsed_timestamps[-1]
    duration_seconds = max((last_ts - first_ts).total_seconds(), 0.0)

    intervals = []
    for idx in range(1, len(parsed_timestamps)):
        intervals.append((parsed_timestamps[idx] - parsed_timestamps[idx - 1]).total_seconds())

    average_interval = mean(intervals) if intervals else 0.0
    alerts_per_minute = (
        len(sorted_alerts) / (duration_seconds / 60.0)
        if duration_seconds > 0
        else float(len(sorted_alerts))
    )

    timeline = []
    for idx, alert in enumerate(sorted_alerts):
        since_previous = None
        if idx > 0:
            since_previous = (
                parsed_timestamps[idx] - parsed_timestamps[idx - 1]
            ).total_seconds()

        timeline.append({
            "index": idx + 1,
            "timestamp": alert.get("timestamp"),
            "confidence": float(alert.get("confidence", 0.0)),
            "detections_count": int(alert.get("detections_count", 0)),
            "time_since_previous_seconds": since_previous,
        })

    return {
        "generated_at": datetime.now().isoformat(),
        "total_alerts": len(sorted_alerts),
        "first_alert_time": first_ts.isoformat(),
        "last_alert_time": last_ts.isoformat(),
        "monitoring_duration_seconds": duration_seconds,
        "average_confidence": mean(confidences),
        "max_confidence": max(confidences),
        "min_confidence": min(confidences),
        "average_interval_seconds": average_interval,
        "alerts_per_minute": alerts_per_minute,
        "timeline": timeline,
    }


@app.post("/upload-video")
async def upload_video(file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    """Upload a video file for fire detection"""
    try:
        # Save uploaded file
        temp_path = f"/tmp/{file.filename}"
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        logger.info(f"Video uploaded: {file.filename}")
        
        # Process video in background
        if background_tasks:
            background_tasks.add_task(stream_manager.process_video_file, temp_path)
        
        return {
            "message": "Video uploaded and processing started",
            "filename": file.filename,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error uploading video: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/video")
async def get_video():
    """Video stream endpoint - returns MJPEG stream"""
    return StreamingResponse(
        stream_manager.generate_video_stream(fire_detector),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.get("/model-info")
async def get_model_info():
    """Get fire detection model information"""
    info = fire_detector.get_model_info()
    info["ready_for_fire_detection"] = bool(
        info.get("use_mock") is False and info.get("has_fire_classes") is True
    )
    info["message"] = (
        "Model ready for fire/smoke detection"
        if info["ready_for_fire_detection"]
        else "Model is not fire-trained. Train and set MODEL_NAME to custom weights."
    )
    return info


@app.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):
    """Upload a single image for fire detection"""
    try:
        # Save uploaded file
        temp_path = f"/tmp/{file.filename}"
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        logger.info(f"Image uploaded: {file.filename}")
        
        # Process image
        fire_detected, confidence, detections, annotated = fire_detector.process_image_file(temp_path)
        
        # Encode annotated image to base64
        import base64
        if annotated is not None:
            _, buffer = cv2.imencode('.jpg', annotated)
            annotated_base64 = base64.b64encode(buffer).decode('utf-8')
        else:
            annotated_base64 = None
        
        result = {
            "fire_detected": fire_detected,
            "confidence": float(confidence),
            "detections": detections,
            "annotated_image": annotated_base64,
            "timestamp": datetime.now().isoformat(),
            "filename": file.filename
        }
        
        # Broadcast alert if fire detected
        if fire_detected:
            alert = {
                "type": "fire_detection",
                "confidence": float(confidence),
                "detections_count": len(detections),
                "timestamp": datetime.now().isoformat(),
                "source": "image_upload",
                "filename": file.filename
            }
            await broadcast_alert(alert)
        
        # Clean up temp file
        import os
        try:
            os.remove(temp_path)
        except:
            pass
        
        return result
    
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/detect-image")
async def detect_image(data: dict):
    """
    Process base64 encoded image for fire detection
    Expected JSON: {"image": "base64_string", "source": "webcam|upload"}
    """
    try:
        base64_image = data.get("image")
        source = data.get("source", "webcam")
        
        if not base64_image:
            raise HTTPException(status_code=400, detail="No image data provided")
        
        logger.info(f"Processing image from: {source}")
        
        # Process base64 image
        fire_detected, confidence, detections, annotated_base64 = fire_detector.process_base64_image(base64_image)
        
        result = {
            "fire_detected": fire_detected,
            "confidence": float(confidence),
            "detections": detections,
            "annotated_image": annotated_base64,
            "timestamp": datetime.now().isoformat(),
            "source": source
        }
        
        # Broadcast alert if fire detected
        if fire_detected:
            alert = {
                "type": "fire_detection",
                "confidence": float(confidence),
                "detections_count": len(detections),
                "timestamp": datetime.now().isoformat(),
                "source": source
            }
            await broadcast_alert(alert)
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing base64 image: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    client_id = id(websocket)
    await websocket.accept()
    active_connections[client_id] = websocket
    
    logger.info(f"WebSocket client connected: {client_id}")
    
    try:
        # Send initial status
        await websocket.send_json({
            "type": "connected",
            "client_id": client_id,
            "message": "Connected to Agniview AI"
        })
        
        while True:
            # Receive client messages
            data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
            message = json.loads(data)
            
            if message.get("action") == "get_status":
                frame_count, fire_detected, confidence = stream_manager.get_stats()
                detection_rate = stream_manager.get_detection_rate()
                await websocket.send_json({
                    "type": "status",
                    "status": "active",
                    "fire_detected": fire_detected,
                    "confidence": float(confidence),
                    "detection_rate": float(detection_rate),
                    "stream_error": stream_manager.get_last_error(),
                    "frames_processed": frame_count,
                    "active_connections": len(active_connections),
                    "total_alerts": len(fire_alerts),
                    "timestamp": datetime.now().isoformat()
                })
            
            elif message.get("action") == "get_alerts":
                limit = message.get("limit", 20)
                await websocket.send_json({
                    "type": "alerts",
                    "data": fire_alerts[-limit:],
                    "total": len(fire_alerts)
                })
            
            elif message.get("action") == "start_stream":
                camera_source = message.get("camera_source", "webcam")
                source_map = {
                    "webcam": 0,
                    "webcam0": 0,
                    "webcam1": 1,
                    "webcam2": 2,
                }
                camera_index = source_map.get(str(camera_source).lower(), 0)
                ok = stream_manager.start_webcam(camera_index=camera_index)

                if ok:
                    await websocket.send_json({
                        "type": "stream_started",
                        "message": f"Video stream started (camera {stream_manager.current_camera_index})"
                    })
                else:
                    await websocket.send_json({
                        "type": "stream_error",
                        "message": stream_manager.get_last_error() or "Failed to start webcam stream"
                    })
            
            elif message.get("action") == "stop_stream":
                stream_manager.stop_stream()
                await websocket.send_json({
                    "type": "stream_stopped",
                    "message": "Video stream stopped"
                })
    
    except asyncio.TimeoutError:
        logger.warning(f"WebSocket timeout for client: {client_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
    finally:
        if client_id in active_connections:
            del active_connections[client_id]
        logger.info(f"WebSocket client disconnected: {client_id}")


async def broadcast_alert(alert: dict):
    """Broadcast fire alert to all connected WebSocket clients"""
    global fire_alerts
    
    # Add to alerts history
    fire_alerts.append(alert)
    if len(fire_alerts) > MAX_ALERTS:
        fire_alerts = fire_alerts[-MAX_ALERTS:]
    
    # Broadcast to all clients
    disconnected = []
    for client_id, connection in active_connections.items():
        try:
            await connection.send_json({
                "type": "fire_alert",
                "data": alert
            })
        except Exception as e:
            logger.error(f"Error sending alert to {client_id}: {str(e)}")
            disconnected.append(client_id)
    
    # Clean up disconnected clients
    for client_id in disconnected:
        if client_id in active_connections:
            del active_connections[client_id]


@app.post("/fire-detection")
async def fire_detection_callback(alert: dict):
    """Internal endpoint for fire detection callbacks"""
    await broadcast_alert(alert)
    return {"received": True}


# Set the broadcast_alert function for the stream manager
stream_manager.set_alert_callback(broadcast_alert)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
