"""
Fire Detection Service using YOLOv8
Detects fire and smoke in video frames
"""

import cv2
import numpy as np
import os
import re
import requests
from pathlib import Path
from typing import Tuple, Dict, List
import logging
import torch

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None

logger = logging.getLogger(__name__)


class FireDetector:
    """YOLOv8 based Fire and Smoke Detection"""
    
    def __init__(
        self,
        model_name: str = "yolov8n.pt",
        confidence_threshold: float = 0.5,
        fire_confidence_threshold: float = 0.5,
        smoke_confidence_threshold: float = 0.4,
        classes_of_interest: List[str] = None,
        allow_mock_detector: bool = False,
        enable_color_fallback: bool = True
    ):
        """
        Initialize Fire Detector
        
        Args:
            model_name: YOLOv8 model to use (default: nano for speed)
        """
        self.model = None
        self.model_name = model_name
        self.confidence_threshold = confidence_threshold
        self.fire_confidence_threshold = fire_confidence_threshold
        self.smoke_confidence_threshold = smoke_confidence_threshold
        self.allow_mock_detector = allow_mock_detector
        self.enable_color_fallback = enable_color_fallback
        self.classes_of_interest = classes_of_interest or ["fire", "smoke", "flame"]
        self.classes_of_interest = [name.lower() for name in self.classes_of_interest]
        self.use_mock = False
        self.has_fire_classes = False

        resolved_model_name = self._resolve_model_source(model_name)
        self.model_name = resolved_model_name
        
        try:
            if YOLO is None:
                if self.allow_mock_detector:
                    logger.warning("YOLO not installed, using mock detector")
                    self.use_mock = True
                else:
                    logger.error("YOLO not installed and mock detector disabled")
            else:
                # Try to load model - PyTorch 2.6+ may require weights_only=False
                try:
                    self.model = YOLO(resolved_model_name)
                    self.use_mock = False
                    self._auto_configure_classes()
                    logger.info(f"✅ YOLOv8 model loaded successfully: {resolved_model_name}")
                except Exception as model_error:
                    # If model loading fails due to weights_only issues, try alternate approach
                    logger.warning(f"First attempt failed: {str(model_error)}")
                    try:
                        # PyTorch 2.6+ may require explicit safe globals for older checkpoints.
                        from ultralytics.nn.tasks import DetectionModel
                        torch.serialization.add_safe_globals([DetectionModel])
                        os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")
                        self.model = YOLO(resolved_model_name)
                        self.use_mock = False
                        self._auto_configure_classes()
                        logger.info(f"✅ YOLOv8 model loaded with safe globals: {resolved_model_name}")
                    except:
                        if self.allow_mock_detector:
                            logger.warning("Could not load YOLOv8 model, using mock detector")
                            self.use_mock = True
                        else:
                            logger.error("Could not load YOLOv8 model and mock detector disabled")
        except Exception as e:
            if self.allow_mock_detector:
                logger.warning(f"Error initializing Fire Detector: {str(e)}, using mock detector")
                self.use_mock = True
            else:
                logger.error(f"Error initializing Fire Detector: {str(e)}")

    def _auto_configure_classes(self) -> None:
        """Auto-detect fire-related classes from the loaded model labels."""
        if self.model is None or not hasattr(self.model, "names"):
            return

        model_classes = [str(name).lower() for name in self.model.names.values()]
        allowed_tokens = {"fire", "smoke", "flame", "wildfire"}
        blocked_labels = {
            "fire hydrant",
            "fire extinguisher",
            "fire alarm",
            "fire truck",
        }

        def is_fire_class(label: str) -> bool:
            if label in blocked_labels:
                return False
            tokens = (
                label.replace("-", " ")
                .replace("_", " ")
                .split()
            )
            return any(token in allowed_tokens for token in tokens)

        detected = [name for name in model_classes if is_fire_class(name)]

        if detected:
            self.classes_of_interest = detected
            self.has_fire_classes = True
            logger.info(f"Using model-specific fire classes: {self.classes_of_interest}")
        else:
            self.has_fire_classes = False
            logger.warning("Loaded model has no fire/smoke/flame classes. Use a custom trained checkpoint.")

    def _resolve_model_source(self, model_name: str) -> str:
        """Resolve local model path or download remote model URL to backend/models/."""
        model_name = str(model_name or "").strip()
        if not model_name:
            return "yolov8n.pt"

        if not (model_name.startswith("http://") or model_name.startswith("https://")):
            return model_name

        target_dir = Path(__file__).resolve().parent.parent / "models"
        target_dir.mkdir(parents=True, exist_ok=True)

        drive_match = re.search(r"[?&]id=([a-zA-Z0-9_-]+)", model_name)
        if "drive.google.com" in model_name and drive_match:
            file_id = drive_match.group(1)
            url = f"https://drive.google.com/uc?export=download&id={file_id}"
        else:
            url = model_name

        file_name = Path(url.split("?")[0]).name
        if not file_name.endswith(".pt"):
            file_name = "external_fire_model.pt"

        local_path = target_dir / file_name
        if local_path.exists() and local_path.stat().st_size > 1024 * 1024:
            return str(local_path)

        try:
            logger.info(f"Downloading model from URL: {model_name}")
            response = requests.get(url, timeout=120, stream=True)
            response.raise_for_status()
            with open(local_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            if local_path.stat().st_size < 1024 * 1024:
                raise RuntimeError("Downloaded file appears invalid or too small")

            logger.info(f"Model downloaded to: {local_path}")
            return str(local_path)
        except Exception as e:
            logger.error(f"Failed to download remote model '{model_name}': {e}")
            return "yolov8n.pt"
    
    def detect_fire(self, frame: np.ndarray) -> Tuple[bool, float, List[Dict]]:
        """
        Detect fire/smoke in a frame
        
        Args:
            frame: Input BGR image frame
            
        Returns:
            Tuple of (fire_detected, confidence, detections)
            where detections is list of {"class": str, "confidence": float, "bbox": [x1,y1,x2,y2]}
        """
        if frame is None or frame.size == 0:
            return False, 0.0, []
        
        try:
            if self.model is None and not self.use_mock:
                return False, 0.0, []

            if self.use_mock:
                return self._mock_detection(frame)

            if not self.has_fire_classes and self.enable_color_fallback:
                return self._color_based_fallback(frame)
            
            # Run YOLOv8 inference
            results = self.model.predict(source=frame, conf=self.confidence_threshold, verbose=False)
            
            if results and len(results) > 0:
                result = results[0]
                detections = []
                fire_detected = False
                max_confidence = 0.0
                
                # Process detections
                if hasattr(result, 'boxes') and result.boxes is not None:
                    for box in result.boxes:
                        conf = float(box.conf[0])
                        cls = int(box.cls[0])
                        
                        # Get class name
                        class_name = self.model.names.get(cls, "unknown")
                        
                        class_l = class_name.lower()

                        # Check if it's fire or smoke
                        if class_l in self.classes_of_interest:
                            class_threshold = (
                                self.smoke_confidence_threshold
                                if "smoke" in class_l
                                else self.fire_confidence_threshold
                            )
                            if conf < class_threshold:
                                continue

                            x1, y1, x2, y2 = map(int, box.xyxy[0])
                            detections.append({
                                "class": class_name,
                                "confidence": conf,
                                "bbox": [x1, y1, x2, y2]
                            })
                            
                            fire_detected = True
                            max_confidence = max(max_confidence, conf)
                
                return fire_detected, max_confidence, detections
            
            return False, 0.0, []
        
        except Exception as e:
            logger.error(f"Error in fire detection: {str(e)}")
            return False, 0.0, []
    
    def _mock_detection(self, frame: np.ndarray) -> Tuple[bool, float, List[Dict]]:
        """
        Mock detection for demo/testing purposes
        Simulates fire detection based on frame content
        """
        # Simulate detection with some randomness
        import random
        
        # 20% chance of fire detection
        fire_detected = random.random() < 0.2
        confidence = random.uniform(0.6, 0.95) if fire_detected else random.uniform(0.0, 0.3)
        
        detections = []
        if fire_detected:
            h, w = frame.shape[:2]
            # Random bounding box
            x1, y1 = random.randint(0, w-100), random.randint(0, h-100)
            x2, y2 = x1 + random.randint(50, 150), y1 + random.randint(50, 150)
            
            classes = ["fire", "smoke"]
            detected_class = random.choice(classes)
            
            detections.append({
                "class": detected_class,
                "confidence": confidence,
                "bbox": [x1, y1, x2, y2]
            })
        
        return fire_detected, confidence, detections

    def _color_based_fallback(self, frame: np.ndarray) -> Tuple[bool, float, List[Dict]]:
        """Fallback detector using stricter fire cues plus smoke-region prediction."""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Fire candidates: red/orange + bright yellow/white core regions.
        fire_red_1 = cv2.inRange(hsv, np.array([0, 140, 160], dtype=np.uint8), np.array([20, 255, 255], dtype=np.uint8))
        fire_red_2 = cv2.inRange(hsv, np.array([160, 140, 160], dtype=np.uint8), np.array([180, 255, 255], dtype=np.uint8))
        fire_core = cv2.inRange(hsv, np.array([10, 80, 200], dtype=np.uint8), np.array([45, 255, 255], dtype=np.uint8))
        fire_mask = fire_red_1 | fire_red_2 | fire_core

        # Smoke candidates: low saturation gray regions with mid brightness.
        smoke_mask = cv2.inRange(hsv, np.array([0, 0, 60], dtype=np.uint8), np.array([180, 70, 220], dtype=np.uint8))

        kernel_fire = np.ones((5, 5), np.uint8)
        kernel_smoke = np.ones((7, 7), np.uint8)
        fire_mask = cv2.morphologyEx(fire_mask, cv2.MORPH_OPEN, kernel_fire)
        fire_mask = cv2.morphologyEx(fire_mask, cv2.MORPH_DILATE, kernel_fire)
        smoke_mask = cv2.morphologyEx(smoke_mask, cv2.MORPH_OPEN, kernel_smoke)
        smoke_mask = cv2.morphologyEx(smoke_mask, cv2.MORPH_DILATE, kernel_smoke)

        detections: List[Dict] = []
        frame_area = float(frame.shape[0] * frame.shape[1])

        # FIRE DETECTIONS (stricter checks to avoid plain red-object false positives)
        fire_contours, _ = cv2.findContours(fire_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in fire_contours:
            area = cv2.contourArea(cnt)
            if area < 1400:
                continue

            x, y, w, h = cv2.boundingRect(cnt)
            roi_hsv = hsv[y:y + h, x:x + w]
            roi_gray = gray[y:y + h, x:x + w]
            if roi_hsv.size == 0 or roi_gray.size == 0:
                continue

            sat_mean = float(np.mean(roi_hsv[:, :, 1]))
            val_mean = float(np.mean(roi_hsv[:, :, 2]))
            val_std = float(np.std(roi_hsv[:, :, 2]))

            edges = cv2.Canny(roi_gray, 80, 180)
            edge_density = float(np.mean(edges > 0))

            # Reject solid red blocks/posters that lack texture/brightness dynamics.
            if sat_mean < 145 or val_mean < 155 or val_std < 24 or edge_density < 0.015:
                continue

            area_score = min(1.0, area / max(frame_area * 0.05, 1.0))
            texture_score = min(1.0, (val_std / 55.0) + (edge_density * 5.0))
            confidence = min(0.98, 0.45 + 0.30 * area_score + 0.25 * texture_score)

            detections.append(
                {
                    "class": "fire",
                    "confidence": float(confidence),
                    "bbox": [int(x), int(y), int(x + w), int(y + h)],
                }
            )

        # SMOKE DETECTIONS (large gray plumes with moderate texture)
        smoke_contours, _ = cv2.findContours(smoke_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in smoke_contours:
            area = cv2.contourArea(cnt)
            if area < 2200:
                continue

            x, y, w, h = cv2.boundingRect(cnt)
            roi_hsv = hsv[y:y + h, x:x + w]
            roi_gray = gray[y:y + h, x:x + w]
            if roi_hsv.size == 0 or roi_gray.size == 0:
                continue

            sat_mean = float(np.mean(roi_hsv[:, :, 1]))
            val_mean = float(np.mean(roi_hsv[:, :, 2]))
            gray_std = float(np.std(roi_gray))

            # Smoke tends to be less saturated with soft gradients.
            if sat_mean > 85 or val_mean < 65 or val_mean > 225 or gray_std < 14:
                continue

            area_score = min(1.0, area / max(frame_area * 0.12, 1.0))
            texture_score = min(1.0, gray_std / 45.0)
            confidence = min(0.94, 0.40 + 0.35 * area_score + 0.25 * texture_score)

            detections.append(
                {
                    "class": "smoke",
                    "confidence": float(confidence),
                    "bbox": [int(x), int(y), int(x + w), int(y + h)],
                }
            )

        if not detections:
            return False, 0.0, []

        max_conf = max(item["confidence"] for item in detections)
        fire_detected = max_conf >= self.confidence_threshold
        return fire_detected, float(max_conf), detections
    
    def draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes on frame
        
        Args:
            frame: Input frame
            detections: List of detections
            
        Returns:
            Frame with drawn detections
        """
        frame_copy = frame.copy()
        
        for detection in detections:
            x1, y1, x2, y2 = detection["bbox"]
            confidence = detection["confidence"]
            class_name = detection["class"]
            
            # Color based on class
            if class_name.lower() == "fire":
                color = (0, 0, 255)  # Red for fire
            else:
                color = (0, 165, 255)  # Orange for smoke
            
            # Draw bounding box
            cv2.rectangle(frame_copy, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{class_name}: {confidence:.2f}"
            cv2.putText(
                frame_copy,
                label,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                2
            )
        
        return frame_copy
    
    def get_model_info(self) -> Dict:
        """Get model information"""
        return {
            "model_name": self.model_name,
            "use_mock": self.use_mock,
            "allow_mock_detector": self.allow_mock_detector,
            "enable_color_fallback": self.enable_color_fallback,
            "has_fire_classes": self.has_fire_classes,
            "confidence_threshold": self.confidence_threshold,
            "fire_confidence_threshold": self.fire_confidence_threshold,
            "smoke_confidence_threshold": self.smoke_confidence_threshold,
            "classes_of_interest": self.classes_of_interest
        }
    
    def process_image_file(self, image_path: str) -> Tuple[bool, float, List[Dict], np.ndarray]:
        """
        Process a single image file for fire detection
        
        Args:
            image_path: Path to image file
            
        Returns:
            Tuple of (fire_detected, confidence, detections, annotated_frame)
        """
        try:
            # Read image
            frame = cv2.imread(image_path)
            if frame is None:
                logger.error(f"Failed to read image: {image_path}")
                return False, 0.0, [], None
            
            # Run detection
            fire_detected, confidence, detections = self.detect_fire(frame)
            
            # Draw detections on image
            annotated = self.draw_detections(frame, detections)
            
            return fire_detected, confidence, detections, annotated
        
        except Exception as e:
            logger.error(f"Error processing image file: {str(e)}")
            return False, 0.0, [], None
    
    def process_image_array(self, image_array: np.ndarray) -> Tuple[bool, float, List[Dict], np.ndarray]:
        """
        Process a numpy array image for fire detection
        
        Args:
            image_array: Numpy array of image (BGR)
            
        Returns:
            Tuple of (fire_detected, confidence, detections, annotated_frame)
        """
        try:
            if image_array is None or image_array.size == 0:
                return False, 0.0, [], None
            
            # Run detection
            fire_detected, confidence, detections = self.detect_fire(image_array)
            
            # Draw detections on image
            annotated = self.draw_detections(image_array, detections)
            
            return fire_detected, confidence, detections, annotated
        
        except Exception as e:
            logger.error(f"Error processing image array: {str(e)}")
            return False, 0.0, [], None
    
    def process_base64_image(self, base64_str: str) -> Tuple[bool, float, List[Dict], str]:
        """
        Process a base64 encoded image for fire detection
        
        Args:
            base64_str: Base64 encoded image string
            
        Returns:
            Tuple of (fire_detected, confidence, detections, annotated_base64)
        """
        try:
            import base64
            
            # Decode base64
            if ',' in base64_str:
                base64_str = base64_str.split(',')[1]
            
            image_data = base64.b64decode(base64_str)
            nparr = np.frombuffer(image_data, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                logger.error("Failed to decode base64 image")
                return False, 0.0, [], None
            
            # Run detection
            fire_detected, confidence, detections = self.detect_fire(frame)
            
            # Draw detections on image
            annotated = self.draw_detections(frame, detections)
            
            # Encode annotated image back to base64
            _, buffer = cv2.imencode('.jpg', annotated)
            annotated_base64 = base64.b64encode(buffer).decode('utf-8')
            
            return fire_detected, confidence, detections, annotated_base64
        
        except Exception as e:
            logger.error(f"Error processing base64 image: {str(e)}")
            return False, 0.0, [], None
