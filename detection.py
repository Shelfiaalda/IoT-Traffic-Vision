# detection.py - OPTIMASI untuk kecepatan

from ultralytics import YOLO
from config import MODEL_PATH
import torch

print("[INFO] Loading YOLO model...")
model = YOLO(MODEL_PATH)

if torch.cuda.is_available():
    model.to('cuda')
    print("[INFO] Model loaded on GPU")
    # OPTIMASI: Gunakan half precision untuk kecepatan lebih
    if hasattr(model.model, 'half'):
        try:
            model.model.half()
            print("[INFO] Using half precision (FP16) for faster inference")
        except:
            pass
else:
    model.to('cpu')
    print("[INFO] Model loaded on CPU")
    # OPTIMASI: Set thread untuk CPU
    torch.set_num_threads(4)

def detect(frame):
    """
    Jalankan YOLO + tracking dengan optimasi kecepatan
    """
    # OPTIMASI: Gunakan parameter untuk kecepatan
    results = model.track(frame, 
                         persist=True, 
                         verbose=False,
                         conf=0.3,
                         iou=0.5,
                         max_det=50,
                         device='cuda' if torch.cuda.is_available() else 'cpu')

    detections = []

    if results and results[0].boxes is not None:
        boxes = results[0].boxes

        for i in range(len(boxes)):
            x1, y1, x2, y2 = map(int, boxes.xyxy[i])
            cls = int(boxes.cls[i])
            conf = float(boxes.conf[i])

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