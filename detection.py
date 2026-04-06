# detection.py

from ultralytics import YOLO
from config import MODEL_PATH
import torch

print("📦 Loading YOLO model...")
model = YOLO(MODEL_PATH)

# Optimasi untuk performa
if torch.cuda.is_available():
    model.to('cuda')
    print("✅ Model loaded on GPU!")
else:
    model.to('cpu')
    print("✅ Model loaded on CPU")

def detect(frame):
    """
    Jalankan YOLO + tracking
    """
    # Parameter optimasi
    results = model.track(frame, 
                         persist=True, 
                         verbose=False,
                         conf=0.3,      # Confidence threshold
                         iou=0.5,       # IOU threshold
                         max_det=50)    # Max detections per frame

    detections = []

    if results and results[0].boxes is not None:
        boxes = results[0].boxes

        for i in range(len(boxes)):
            x1, y1, x2, y2 = map(int, boxes.xyxy[i])
            cls = int(boxes.cls[i])
            conf = float(boxes.conf[i])

            # tracking ID (kalau ada)
            if boxes.id is not None:
                track_id = int(boxes.id[i])
            else:
                track_id = -1

            detections.append({
                "id": track_id,
                "class": cls,
                "confidence": conf,
                "bbox": (x1, y1, x2, y2)
            })

    return detections