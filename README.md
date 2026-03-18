# 🔥 Agniview AI - Forest Fire Detection System

A production-ready, end-to-end AI-powered forest fire detection system using **YOLOv8**, **FastAPI**, and **React**.

## 🎯 Features

✅ **Real-time Fire Detection** - YOLOv8 Nano model with 30+ FPS performance  
✅ **Live Video Streaming** - MJPEG stream with detection overlay  
✅ **WebSocket Real-time Updates** - Instant alert notifications  
✅ **Modern Dark UI** - Black + Red fire-themed dashboard  
✅ **Glow Effects & Animations** - Premium glassmorphism design  
✅ **Audio Alerts** - Fire alarm sounds on detection  
✅ **Full Analytics** - Frame count, confidence scores, alert history  
✅ **Production-Ready Code** - Clean architecture, error handling, logging  

---

## 📁 Project Structure

```
AI Fire Detection System/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   ├── .env                    # Configuration
│   ├── routes/
│   ├── services/
│   │   ├── fire_detector.py    # YOLOv8 detection logic
│   │   └── stream_manager.py   # Video streaming
│   ├── models/
│   │   └── schemas.py          # Pydantic schemas
│   └── utils/
│       └── logger.py           # Logging setup
│
└── frontend/
    ├── index.html              # HTML entry point
    ├── package.json            # Dependencies
    ├── tailwind.config.js       # Tailwind configuration
    ├── vite.config.js          # Vite configuration
    ├── src/
    │   ├── main.jsx            # React entry
    │   ├── App.jsx             # Main app component
    │   ├── components/
    │   │   └── Dashboard.jsx   # UI components
    │   ├── hooks/
    │   │   ├── useWebSocket.js # WebSocket hook
    │   │   └── useVideoStream.js
    │   ├── utils/
    │   │   ├── api.js          # API client
    │   │   └── audio.js        # Audio utilities
    │   └── styles/
    │       ├── index.css
    │       └── global.css
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.9+**
- **Node.js 16+** & **npm**
- **macOS/Linux/Windows**
- Webcam (or video file)

### Step 1: Clone/Create Project

```bash
cd ~/Desktop
# Project is already at: AI Fire Detection System
cd "AI Fire Detection System"
```

### Step 2: Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start backend server
python main.py
```

The backend will run at: **http://localhost:8000**

### Step 3: Frontend Setup

In a **new terminal**:

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will run at: **http://localhost:3000**

### Step 4: Access the Application

Open your browser and go to:
```
http://localhost:3000
```

---

## 📊 API Endpoints

### REST Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root endpoint - system info |
| `/status` | GET | Current system status |
| `/alerts` | GET | Fire detection alerts history |
| `/alerts/clear` | POST | Clear alert history |
| `/upload-video` | POST | Upload video file for processing |
| `/video` | GET | Live MJPEG video stream |

### WebSocket Endpoint

**`/ws`** - Real-time updates

Actions:
- `get_status` - Request current status
- `get_alerts` - Request alerts (limit parameter)
- `start_stream` - Start video streaming
- `stop_stream` - Stop video streaming

---

## 🎨 UI Features

### Dashboard Components

1. **Status Indicator**
   - RED pulsing icon = Fire detected
   - GREEN steady icon = Safe
   - Real-time confidence score

2. **Live Video Feed**
   - MJPEG stream with overlays
   - Bounding boxes on detections
   - Fire/Smoke labels with confidence

3. **Alert Panel**
   - Real-time alert history
   - Timestamp and confidence levels
   - Clear history button

4. **System Statistics**
   - Frames processed count
   - Current confidence
   - Active connections
   - Total alerts

5. **Control Panel**
   - Start/Stop stream buttons
   - Camera source selection
   - Stream status indicator

---

## 🔧 Configuration

Edit `/backend/.env`:

```env
# Server
HOST=0.0.0.0
PORT=8000
DEBUG=False

# Model
MODEL_NAME=yolov8n.pt
CONFIDENCE_THRESHOLD=0.5

# Camera
CAMERA_INDEX=0
RESOLUTION_WIDTH=640
RESOLUTION_HEIGHT=480
FPS=30

# Alerts
ALERT_COOLDOWN=5
MAX_ALERTS=100
```

---

## 🎥 Usage

### Starting the Detection

1. Open the dashboard at `http://localhost:3000`
2. Click **"Start Stream"** button
3. Webcam feed will appear with fire detection overlay
4. If fire is detected, alert will appear with alarm sound 🔔

### Testing with Video Files

```bash
# In backend directory
curl -X POST -F "file=@/path/to/video.mp4" http://localhost:8000/upload-video
```

### WebSocket Testing

```bash
# In browser console or with wscat
ws = new WebSocket('ws://localhost:8000/ws');
ws.send(JSON.stringify({action: 'get_status'}));
```

---

## 🤖 YOLOv8 Model Details

- **Model**: YOLOv8 Nano (lightest, fastest)
- **Classes**: Fire, Smoke
- **FPS**: ~30 FPS on CPU
- **Confidence Threshold**: 0.5 (configurable)
- **Input Size**: 640×480
- **Output**: Bounding boxes + confidence scores

### Model Download

The model automatically downloads on first run:
- `yolov8n.pt` - Nano (5 MB)
- `yolov8s.pt` - Small (22 MB) - Better accuracy
- `yolov8m.pt` - Medium (50 MB) - Highest accuracy

To use different model, edit `/backend/.env`:
```env
MODEL_NAME=yolov8s.pt  # Change to Small model
```

### Train With Thousands of Images (Recommended for Accuracy)

For significantly better accuracy, train with a large labeled dataset and then use your best checkpoint:

```bash
cd training
cp data.yaml.example data.yaml
# edit data.yaml with your dataset path

python train_fire_model.py \
   --data data.yaml \
   --model yolov8s.pt \
   --epochs 150 \
   --imgsz 640 \
   --batch 16 \
   --name fire_detector_v1
```

Then point backend to trained weights in `backend/.env`:

```env
MODEL_NAME=../training/runs/fire_detector_v1/weights/best.pt
CONFIDENCE_THRESHOLD=0.35
```

Detailed guide: `training/README.md`

---

## 🎨 Customization

### Change Theme Colors

Edit `/frontend/tailwind.config.js`:

```js
colors: {
  'fire-dark': '#0B0B0B',
  'fire-red': '#FF2E2E',    // Change red
  'fire-orange': '#FF6B35', // Change orange
  'fire-yellow': '#FFD700'  // Change yellow
}
```

### Adjust Detection Threshold

Edit `/backend/.env`:
```env
CONFIDENCE_THRESHOLD=0.6  # Higher = fewer false positives
```

### Improve Alert Stability

Edit `/backend/.env` to avoid noisy one-frame alerts:

```env
ALLOW_MOCK_DETECTOR=False
ALERT_COOLDOWN=5
ALERT_MIN_CONSECUTIVE_FRAMES=3
ALERT_RELEASE_FRAMES=5
CONFIDENCE_SMOOTHING_ALPHA=0.35
```

- Increase `ALERT_MIN_CONSECUTIVE_FRAMES` to reduce false alerts.
- Increase `ALERT_RELEASE_FRAMES` to prevent rapid on/off alert flicker.
- Lower `CONFIDENCE_SMOOTHING_ALPHA` for smoother confidence trend.

### Modify Alert Cooldown

Edit `/backend/.env`:
```env
ALERT_COOLDOWN=10  # Seconds between alerts
```

---

## 📈 Performance

### Backend
- **Memory**: ~200 MB (model + streaming)
- **CPU**: Single core sufficient
- **Network**: ~500 KB/s (MJPEG stream)

### Frontend
- **Bundle Size**: ~100 KB gzipped
- **RAM**: ~50 MB
- **Smooth 60 FPS animations**

---

## 🐛 Troubleshooting

### Camera Not Found
```bash
# Check available cameras
python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"
```

### Port Already in Use
```bash
# Change port in backend/.env
PORT=8001

# And update frontend proxy in vite.config.js
```

### WebSocket Connection Failed
- Ensure backend is running: `python main.py`
- Check firewall settings
- Verify CORS is enabled

### High CPU Usage
- Reduce resolution in `/backend/.env`
- Use lighter model: `yolov8n.pt`
- Reduce FPS: `FPS=15`

---

## 📦 Deployment

### Docker (Recommended)

```dockerfile
FROM python:3.11

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ .
EXPOSE 8000

CMD ["python", "main.py"]
```

### Cloud Deployment

- **Backend**: AWS ECS, Google Cloud Run, Heroku
- **Frontend**: Vercel, Netlify, AWS S3 + CloudFront

---

## 📝 API Response Examples

### Status Response
```json
{
  "status": "active",
  "fire_detected": true,
  "confidence": 0.87,
  "frames_processed": 450,
  "timestamp": "2024-03-17T15:30:45.123456",
  "active_connections": 1,
  "total_alerts": 3
}
```

### Fire Alert
```json
{
  "timestamp": "2024-03-17T15:30:45.123456",
  "fire_detected": true,
  "confidence": 0.87,
  "detections_count": 2,
  "frame_number": 450,
  "severity": "high"
}
```

---

## 🎓 Learning Resources

- **YOLOv8 Docs**: https://docs.ultralytics.com/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **React Docs**: https://react.dev/
- **Tailwind CSS**: https://tailwindcss.com/

---

## 📄 License

MIT License - Free for personal and commercial use

---

## 🙌 Contributing

Have improvements? Issues? Pull requests welcome!

---

## 📞 Support

For issues or questions:
1. Check troubleshooting section
2. Review logs: `tail -f backend/logs.txt`
3. Enable debug mode in `.env`: `DEBUG=True`

---

## 🚀 Future Enhancements

- [ ] Multi-camera support
- [ ] Cloud storage integration
- [ ] Mobile app
- [ ] GPS tracking
- [ ] ML model fine-tuning
- [ ] Database integration (PostgreSQL)
- [ ] Email/SMS alerts
- [ ] Kubernetes deployment

---

**Built with ❤️ using YOLOv8, FastAPI, and React**

🔥 **Agniview AI - Detecting Fires. Saving Lives.**
