# API Integration Guide

## Complete API Reference for Agniview AI

All endpoints are available at: `http://localhost:8000`

---

## REST Endpoints

### 1. Get System Info

**GET** `/`

Returns basic system information.

```bash
curl http://localhost:8000/
```

**Response:**
```json
{
  "name": "Agniview AI - Forest Fire Detection System",
  "version": "1.0.0",
  "status": "running",
  "endpoints": {
    "status": "/status",
    "alerts": "/alerts",
    "video": "/video",
    "ws": "/ws",
    "upload": "/upload-video"
  }
}
```

---

### 2. Get System Status

**GET** `/status`

Real-time system status including fire detection state.

```bash
curl http://localhost:8000/status
```

**Response:**
```json
{
  "status": "active",
  "fire_detected": false,
  "confidence": 0.0,
  "frames_processed": 1250,
  "timestamp": "2024-03-17T15:30:45.123456",
  "active_connections": 1,
  "total_alerts": 3
}
```

---

### 3. Get Alerts

**GET** `/alerts`

Retrieve fire detection alerts history.

**Parameters:**
- `limit` (int, optional): Max alerts to return (default: 50)

```bash
curl "http://localhost:8000/alerts?limit=10"
```

**Response:**
```json
{
  "total_alerts": 3,
  "recent_alerts": [
    {
      "timestamp": "2024-03-17T15:28:12.456789",
      "fire_detected": true,
      "confidence": 0.85,
      "detections_count": 2,
      "frame_number": 450,
      "severity": "high"
    }
  ],
  "timestamp": "2024-03-17T15:30:45.123456"
}
```

---

### 4. Clear Alerts

**POST** `/alerts/clear`

Clear alert history.

```bash
curl -X POST http://localhost:8000/alerts/clear
```

**Response:**
```json
{
  "message": "Alerts cleared",
  "timestamp": "2024-03-17T15:30:45.123456"
}
```

---

### 4.1 Get Alert Timing Report

**GET** `/alerts/report`

Returns alert analytics with timing information (duration, average interval, alerts per minute).

```bash
curl "http://localhost:8000/alerts/report"
```

**Response:**
```json
{
  "generated_at": "2026-03-17T21:41:42.893621",
  "total_alerts": 12,
  "first_alert_time": "2026-03-17T21:10:01.102938",
  "last_alert_time": "2026-03-17T21:12:42.551200",
  "monitoring_duration_seconds": 161.45,
  "average_confidence": 0.73,
  "max_confidence": 0.91,
  "min_confidence": 0.54,
  "average_interval_seconds": 13.7,
  "alerts_per_minute": 4.46,
  "timeline": [
    {
      "index": 1,
      "timestamp": "2026-03-17T21:10:01.102938",
      "confidence": 0.62,
      "detections_count": 1,
      "time_since_previous_seconds": null
    }
  ]
}
```

---

### 5. Upload Video File

**POST** `/upload-video`

Process a video file for fire detection.

```bash
curl -X POST -F "file=@video.mp4" http://localhost:8000/upload-video
```

**Response:**
```json
{
  "message": "Video uploaded and processing started",
  "filename": "video.mp4",
  "timestamp": "2024-03-17T15:30:45.123456"
}
```

---

### 6. Video Stream (MJPEG)

**GET** `/video`

Get live MJPEG video stream with detection overlays.

```bash
# Display stream in VLC or ffplay
ffplay http://localhost:8000/video

# Or save to file
ffmpeg -i http://localhost:8000/video output.mp4
```

---

## WebSocket Endpoint

### Connection

**WS** `/ws`

Establish WebSocket connection for real-time updates.

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = () => {
  console.log('Connected');
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log('Message:', message);
};
```

---

### WebSocket Actions

#### Get Status

```javascript
ws.send(JSON.stringify({
  action: "get_status"
}));

// Response:
// {
//   "type": "status",
//   "fire_detected": false,
//   "confidence": 0.0,
//   "frames_processed": 1250,
//   "timestamp": "2024-03-17T15:30:45.123456"
// }
```

#### Get Alerts

```javascript
ws.send(JSON.stringify({
  action: "get_alerts",
  limit: 10
}));

// Response:
// {
//   "type": "alerts",
//   "data": [...],
//   "total": 3
// }
```

#### Start Stream

```javascript
ws.send(JSON.stringify({
  action: "start_stream"
}));

// Response:
// {
//   "type": "stream_started",
//   "message": "Video stream started"
// }
```

#### Stop Stream

```javascript
ws.send(JSON.stringify({
  action: "stop_stream"
}));

// Response:
// {
//   "type": "stream_stopped",
//   "message": "Video stream stopped"
// }
```

---

## Fire Alert Message

When fire is detected, you receive:

```json
{
  "type": "fire_alert",
  "data": {
    "timestamp": "2024-03-17T15:30:45.123456",
    "fire_detected": true,
    "confidence": 0.87,
    "detections_count": 2,
    "frame_number": 450
  }
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message description"
}
```

**Common Errors:**

- `400 Bad Request` - Invalid parameters
- `404 Not Found` - Endpoint doesn't exist
- `500 Internal Server Error` - Server error

---

## Example: Python Client

```python
import requests
import json
from websockets.sync.client import connect

# REST API
BASE_URL = "http://localhost:8000"

# Get status
response = requests.get(f"{BASE_URL}/status")
print(response.json())

# Get alerts
response = requests.get(f"{BASE_URL}/alerts", params={"limit": 5})
print(response.json())

# Clear alerts
response = requests.post(f"{BASE_URL}/alerts/clear")
print(response.json())

# Upload video
files = {"file": open("video.mp4", "rb")}
response = requests.post(f"{BASE_URL}/upload-video", files=files)
print(response.json())

# WebSocket
with connect("ws://localhost:8000/ws") as websocket:
    # Request status
    websocket.send(json.dumps({"action": "get_status"}))
    
    # Receive response
    message = json.loads(websocket.recv())
    print(message)
```

---

## Example: JavaScript Client

```javascript
// REST API
const BASE_URL = 'http://localhost:8000';

// Fetch status
fetch(`${BASE_URL}/status`)
  .then(r => r.json())
  .then(data => console.log(data));

// Upload video
const formData = new FormData();
formData.append('file', document.getElementById('fileInput').files[0]);

fetch(`${BASE_URL}/upload-video`, {
  method: 'POST',
  body: formData
})
  .then(r => r.json())
  .then(data => console.log(data));

// WebSocket
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = () => {
  ws.send(JSON.stringify({ action: 'get_status' }));
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log(message);
};
```

---

## Rate Limiting

Currently no rate limiting. In production, consider adding:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/status")
@limiter.limit("100/minute")
async def get_status(request: Request):
    ...
```

---

## Authentication

Add JWT authentication for production:

```python
from fastapi.security import HTTPBearer
from fastapi import Depends

security = HTTPBearer()

@app.post("/alerts/clear")
async def clear_alerts(credentials: HTTPAuthCredentials = Depends(security)):
    # Verify token
    verify_token(credentials.credentials)
    ...
```

---

**Complete API documentation available at:** `http://localhost:8000/docs`
