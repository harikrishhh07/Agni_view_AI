# Setup Instructions - Agniview AI

A complete guide to setting up and running the Forest Fire Detection System.

## 📋 Prerequisites

Before starting, ensure you have:

- **Python 3.9 or higher**
  ```bash
  python --version  # Should be 3.9+
  ```

- **Node.js 16+ and npm**
  ```bash
  node --version    # Should be 16+
  npm --version     # Should be 8+
  ```

- **Git** (optional, for cloning)

## 🤖 Backend Setup

### 1. Navigate to Backend Directory

```bash
cd backend
ls -la  # Verify files are present
```

### 2. Create Python Virtual Environment

```bash
# Create venv
python3 -m venv venv

# Activate it
source venv/bin/activate
# On Windows: venv\Scripts\activate
# On Fish shell: source venv/bin/activate.fish

# Verify activation (should see (venv) in terminal)
which python
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt

# Verify installation
pip list | grep -E "fastapi|ultralytics|opencv"
```

### 4. Configure Environment

Check `.env` file already has correct settings:

```env
HOST=0.0.0.0
PORT=8000
DEBUG=False
LOG_LEVEL=INFO
MODEL_NAME=yolov8n.pt
CONFIDENCE_THRESHOLD=0.5
```

### 5. Start Backend Server

```bash
python main.py
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Press CTRL+C to quit
Agniview AI - Fire Detection System starting...
YOLOv8 Model loaded: True
WebSocket connections ready
```

✅ **If you see this, backend is running!**

---

## 🎨 Frontend Setup

### 1. Open New Terminal Window

Keep the backend running in the first terminal.

```bash
cd frontend
```

### 2. Install Node Dependencies

```bash
npm install
# or
npm ci  # For production-like installs
```

This will install:
- React 18
- Vite (build tool)
- Tailwind CSS
- Framer Motion
- Axios
- Lucide Icons

**Expected:** Takes 2-3 minutes, creates `node_modules/` folder

### 3. Verify Installation

```bash
npm list react react-dom
npm list -g
```

### 4. Start Development Server

```bash
npm run dev
```

**Expected Output:**
```
  VITE v5.0.0  ready in XXX ms

  ➜  Local:   http://localhost:3000/
  ➜  press h to show help
```

✅ **Frontend is running!**

---

## 🌐 Access the Application

### Open in Browser

1. **Frontend Dashboard**: http://localhost:3000
2. **Backend API**: http://localhost:8000
3. **API Docs**: http://localhost:8000/docs (Swagger UI)

### First Time Setup

When you first load http://localhost:3000:

1. You'll see the Agniview AI dashboard
2. Status should show "Safe" (green ✅)
3. Click **"Start Stream"** button
4. Check camera permission popup
5. Live video will appear

---

## 🎥 Test Fire Detection

### Option 1: Webcam Test

```bash
# Backend is running, frontend is running
# Click "Start Stream" in dashboard
# Move a red/orange object to trigger detection
# Or hold up phone with red light
```

### Option 2: Upload Test Video

```bash
curl -X POST -F "file=@test_video.mp4" http://localhost:8000/upload-video
```

### Option 3: Mock Detection (Auto Test)

Backend includes mock detection if YOLOv8 isn't fully loaded:
- Simulates 20% fire detection chance
- Great for testing UI without real fire

---

## 🔍 Verify Everything Works

### Backend Health Check

```bash
# In a new terminal
curl http://localhost:8000/
```

Expected response:
```json
{
  "name": "Agniview AI - Forest Fire Detection System",
  "version": "1.0.0",
  "status": "running"
}
```

### Get Status

```bash
curl http://localhost:8000/status
```

### Access Swagger Docs

Go to: http://localhost:8000/docs

---

## 🆘 Common Issues & Solutions

### Issue: `ModuleNotFoundError: No module named 'ultralytics'`

```bash
# Make sure venv is activated
source venv/bin/activate

# Reinstall
pip install ultralytics opencv-python
```

### Issue: Port 8000 Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill it (replace PID)
kill -9 <PID>

# Or change port in .env
PORT=8001
```

### Issue: Webcam Not Working

```bash
# Test camera access
python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"

# If False, give camera permission:
# macOS: System Settings > Privacy > Camera
# Linux: sudo usermod -a -G video $USER
# Windows: Settings > Privacy & Security > Camera
```

### Issue: Node modules too large

```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Issue: WebSocket Connection Failed

1. ✅ Backend running? Check http://localhost:8000
2. ✅ Frontend at correct URL? http://localhost:3000
3. ✅ No firewall blocking? Try disabling temporarily
4. ✅ Browser console? Open DevTools (F12) to see errors

---

## 📈 Performance Tips

### For Faster Processing

```env
# In backend/.env
MODEL_NAME=yolov8n.pt      # Already using nano (fastest)
CONFIDENCE_THRESHOLD=0.6    # Fewer false positives = faster
RESOLUTION_WIDTH=480        # Reduce from 640
RESOLUTION_HEIGHT=360
FPS=15                      # Reduce from 30
```

---

## 🧪 Development Mode

### Enable Debug Logging

Edit `backend/.env`:
```env
DEBUG=True
LOG_LEVEL=DEBUG
```

### Hot Reload Frontend

Frontend already has hot reload (Vite):
- Save changes to `src/` files
- Browser auto-refreshes
- No manual restart needed

### Backend Development

Install nodemon for auto-restart:
```bash
pip install nodemon
nodemon -e py --exec python main.py
```

---

## 📦 Project Dependencies

### Backend
- fastapi (web framework)
- uvicorn (ASGI server)
- ultralytics (YOLOv8)
- opencv-python (image processing)
- python-multipart (file upload)
- websockets (real-time updates)

### Frontend
- react (UI library)
- vite (build tool)
- tailwindcss (styling)
- framer-motion (animations)
- axios (HTTP client)
- lucide-react (icons)

---

## 🚀 Next Steps

After setup is complete:

1. **Test the system** - Upload a video or use webcam
2. **Explore the code** - Read through main.py and App.jsx
3. **Customize** - Change colors, threshold, alerts
4. **Deploy** - Docker, cloud platforms
5. **Integrate** - Add database, notifications, etc.

---

## 📚 Additional Commands

### Backend

```bash
# Deactivate venv
deactivate

# Update dependencies
pip install --upgrade -r requirements.txt

# Check model info
python -c "from ultralytics import YOLO; m = YOLO('yolov8n.pt'); print(m.info())"
```

### Frontend

```bash
# Build for production
npm run build

# Preview production build
npm run preview

# Clean install
npm ci

# Update dependencies
npm update
```

---

## 🎯 Success Checklist

- [ ] Backend running at http://localhost:8000
- [ ] Frontend running at http://localhost:3000
- [ ] Dashboard loads without errors
- [ ] Status indicator visible
- [ ] Can start/stop stream
- [ ] Webcam works (if available)
- [ ] No console errors (F12)
- [ ] API docs work (http://localhost:8000/docs)

---

## 📞 Getting Help

**Check logs:**
```bash
# Backend logs (terminal)
# Frontend logs (browser DevTools > Console)
```

**Read code comments:**
- `backend/main.py` - All endpoints documented
- `frontend/src/App.jsx` - All features explained

**Test endpoints:**
```bash
curl -v http://localhost:8000/status
curl -v http://localhost:8000/alerts
```

---

## 🎉 You're Ready!

Once you see both the backend and frontend running, you have a fully functional Fire Detection System!

**Start detecting fires! 🔥**
