# Docker Deployment

Deploy Agniview AI using Docker for easy scaling and deployment.

## 📦 Docker File for Backend

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libsm6 libxext6 libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY backend/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY backend/ .

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/status')"

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🎨 Docker File for Frontend

Create `frontend/Dockerfile`:

```dockerfile
FROM node:18-alpine as builder

WORKDIR /app

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ .
RUN npm run build

# Production stage
FROM nginx:alpine

COPY --from=builder /app/dist /usr/share/nginx/html
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 3000

CMD ["nginx", "-g", "daemon off;"]
```

Create `frontend/nginx.conf`:

```nginx
server {
    listen 3000;
    location / {
        root /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://backend:8000/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 🐳 Docker Compose

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  backend:
    build:
      context: .
      dockerfile: backend/Dockerfile
    ports:
      - "8000:8000"
    environment:
      - HOST=0.0.0.0
      - PORT=8000
      - DEBUG=False
      - MODEL_NAME=yolov8n.pt
    volumes:
      - ./backend:/app
    networks:
      - agniview-network
    restart: unless-stopped

  frontend:
    build:
      context: .
      dockerfile: frontend/Dockerfile
    ports:
      - "3000:3000"
    depends_on:
      - backend
    networks:
      - agniview-network
    restart: unless-stopped

networks:
  agniview-network:
    driver: bridge
```

## 🚀 How to Use

### Build and Run

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Push to Docker Hub

```bash
# Build for specific image
docker build -f backend/Dockerfile -t yourusername/agniview-ai-backend:1.0 .
docker build -f frontend/Dockerfile -t yourusername/agniview-ai-frontend:1.0 .

# Push to registry
docker push yourusername/agniview-ai-backend:1.0
docker push yourusername/agniview-ai-frontend:1.0
```

## ☁️ Cloud Deployment

### AWS ECS

```bash
# Create cluster
ecs-cli up

# Deploy
ecs-cli compose up
```

### Google Cloud Run

```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/agniview-backend
gcloud run deploy agniview-backend --image gcr.io/PROJECT_ID/agniview-backend
```

### Heroku

```bash
heroku create agniview-ai
git push heroku main
heroku open
```

---

**Production-ready deployment complete!**
