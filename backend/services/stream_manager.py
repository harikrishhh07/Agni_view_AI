"""
Stream Manager Service
Handles video streaming from webcam or video files
"""

import cv2
import asyncio
import logging
import numpy as np
import platform
from typing import Optional, Callable
from datetime import datetime
from threading import Thread, Lock
import time

logger = logging.getLogger(__name__)


class StreamManager:
    """Manages video streams and fire detection processing"""
    
    def __init__(
        self,
        alert_cooldown: float = 5.0,
        min_consecutive_frames: int = 3,
        release_frames: int = 5,
        confidence_smoothing_alpha: float = 0.35
    ):
        self.cap = None
        self.is_streaming = False
        self.frame_count = 0
        self.fire_detected = False
        self.confidence = 0.0
        self.current_detections = []
        self.lock = Lock()
        self.alert_callback: Optional[Callable] = None
        self.last_alert_time = 0
        self.alert_cooldown = alert_cooldown
        self.processing_thread = None
        self.min_consecutive_frames = max(1, min_consecutive_frames)
        self.release_frames = max(1, release_frames)
        self.confidence_smoothing_alpha = min(max(confidence_smoothing_alpha, 0.05), 0.95)
        self.consecutive_fire_frames = 0
        self.consecutive_safe_frames = 0
        self.smoothed_confidence = 0.0
        self.fire_frame_count = 0
        self.current_camera_index = 0
        self.last_error = ""
    
    def start_webcam(self, camera_index: int = 0):
        """Start webcam stream"""
        if self.is_streaming:
            logger.warning("Stream already running")
            return True

        if self.cap:
            self.cap.release()
            self.cap = None

        fallback_indices = [camera_index, 0, 1, 2]
        tried = set()
        opened_index = None

        # macOS camera access is generally more reliable with AVFoundation.
        if platform.system().lower() == "darwin":
            backends = [cv2.CAP_AVFOUNDATION, cv2.CAP_ANY]
        else:
            backends = [cv2.CAP_ANY]

        for idx in fallback_indices:
            if idx in tried:
                continue
            tried.add(idx)

            for backend in backends:
                candidate = cv2.VideoCapture(idx, backend)
                if candidate.isOpened():
                    self.cap = candidate
                    opened_index = idx
                    break
                candidate.release()

            if self.cap is not None:
                break

        if self.cap is None or opened_index is None:
            self.last_error = (
                "Cannot open webcam. Check camera permission and ensure no other app is using it."
            )
            logger.error(self.last_error)
            return False
        
        # Set camera properties for better quality
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        self.is_streaming = True
        self.frame_count = 0
        self.current_camera_index = opened_index
        self.consecutive_fire_frames = 0
        self.consecutive_safe_frames = 0
        self.smoothed_confidence = 0.0
        self.fire_detected = False
        self.confidence = 0.0
        self.fire_frame_count = 0
        self.last_error = ""
        logger.info(f"Webcam stream started (camera index {opened_index})")
        return True
    
    def stop_stream(self):
        """Stop video stream"""
        self.is_streaming = False
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        logger.info("Stream stopped")
    
    def set_alert_callback(self, callback: Callable):
        """Set callback for fire alerts"""
        self.alert_callback = callback
    
    def get_stats(self):
        """Get current stream statistics"""
        with self.lock:
            return self.frame_count, self.fire_detected, self.confidence

    def get_detection_rate(self) -> float:
        """Return percentage of processed frames marked as fire."""
        with self.lock:
            if self.frame_count <= 0:
                return 0.0
            return self.fire_frame_count / self.frame_count

    def get_last_error(self) -> str:
        """Get last stream error to expose in APIs/UI."""
        return self.last_error
    
    async def trigger_alert(self, fire_data: dict):
        """Trigger fire alert"""
        if self.alert_callback:
            try:
                await self.alert_callback(fire_data)
            except Exception as e:
                logger.error(f"Error triggering alert: {str(e)}")

    def _trigger_alert_callback(self, fire_data: dict):
        """Trigger async alert callback from sync stream loop."""
        if not self.alert_callback:
            return

        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self.alert_callback(fire_data))
        except RuntimeError:
            try:
                asyncio.run(self.alert_callback(fire_data))
            except Exception as e:
                logger.error(f"Error triggering alert callback: {str(e)}")
    
    def generate_video_stream(self, fire_detector):
        """
        Generate MJPEG stream with fire detection
        
        Args:
            fire_detector: FireDetector instance
            
        Yields:
            MJPEG encoded frames
        """
        if not self.is_streaming:
            if not self.start_webcam(self.current_camera_index):
                return
        
        while self.is_streaming and self.cap:
            ret, frame = self.cap.read()
            
            if not ret:
                self.last_error = "Failed to read frame from webcam"
                logger.warning(self.last_error)
                break
            
            # Resize frame for faster processing
            frame = cv2.resize(frame, (640, 480))
            
            # Run fire detection
            raw_fire_detected, confidence, detections = fire_detector.detect_fire(frame)

            # Smooth confidence to avoid alert jitter from noisy frame-level predictions.
            self.smoothed_confidence = (
                self.confidence_smoothing_alpha * float(confidence)
                + (1.0 - self.confidence_smoothing_alpha) * self.smoothed_confidence
            )

            if raw_fire_detected:
                self.consecutive_fire_frames += 1
                self.consecutive_safe_frames = 0
            else:
                self.consecutive_safe_frames += 1
                self.consecutive_fire_frames = 0

            stable_fire = self.consecutive_fire_frames >= self.min_consecutive_frames
            if stable_fire:
                fire_detected = True
            elif self.consecutive_safe_frames >= self.release_frames:
                fire_detected = False
            else:
                fire_detected = self.fire_detected
            
            # Update statistics
            with self.lock:
                self.frame_count += 1
                self.fire_detected = fire_detected
                self.confidence = self.smoothed_confidence
                self.current_detections = detections
                if fire_detected:
                    self.fire_frame_count += 1
            
            # Handle alerts
            if fire_detected:
                current_time = time.time()
                is_new_event = self.consecutive_fire_frames == self.min_consecutive_frames
                is_cooldown_elapsed = current_time - self.last_alert_time > self.alert_cooldown

                if is_new_event or is_cooldown_elapsed:
                    alert_data = {
                        "timestamp": datetime.now().isoformat(),
                        "fire_detected": True,
                        "confidence": float(self.smoothed_confidence),
                        "detections_count": len(detections),
                        "frame_number": self.frame_count,
                        "consecutive_fire_frames": self.consecutive_fire_frames
                    }
                    
                    self._trigger_alert_callback(alert_data)
                    
                    self.last_alert_time = current_time
                    logger.warning(f"FIRE DETECTED! Confidence: {self.smoothed_confidence:.2f}")
            
            # Draw detections on frame
            frame_with_detections = fire_detector.draw_detections(frame, detections)
            
            # Add status overlay
            status_text = "🔴 FIRE ALERT!" if fire_detected else "✅ Safe"
            status_color = (0, 0, 255) if fire_detected else (0, 255, 0)
            cv2.putText(
                frame_with_detections,
                status_text,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                status_color,
                2
            )
            
            conf_text = f"Confidence: {self.smoothed_confidence:.2f}"
            cv2.putText(
                frame_with_detections,
                conf_text,
                (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                1
            )
            
            frame_count_text = f"Frame: {self.frame_count}"
            cv2.putText(
                frame_with_detections,
                frame_count_text,
                (10, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                1
            )
            
            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame_with_detections, [cv2.IMWRITE_JPEG_QUALITY, 80])
            
            if not ret:
                continue
            
            frame_bytes = buffer.tobytes()
            
            # Yield MJPEG boundary and frame
            yield (
                b'--frame\r\n'
                b'Content-Type: image/jpeg\r\n'
                b'Content-Length: ' + str(len(frame_bytes)).encode() + b'\r\n\r\n'
                + frame_bytes + b'\r\n'
            )
    
    def process_video_file(self, video_path: str):
        """
        Process a video file for fire detection
        
        Args:
            video_path: Path to video file
        """
        logger.info(f"Processing video file: {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            logger.error(f"Cannot open video file: {video_path}")
            return
        
        try:
            from services.fire_detector import FireDetector
            detector = FireDetector()
            
            frame_num = 0
            
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                frame = cv2.resize(frame, (640, 480))
                fire_detected, confidence, detections = detector.detect_fire(frame)
                
                frame_num += 1
                
                if fire_detected:
                    logger.warning(f"Fire detected in video at frame {frame_num}, confidence: {confidence:.2f}")
            
            logger.info(f"Video processing completed. Total frames: {frame_num}")
        
        finally:
            cap.release()
