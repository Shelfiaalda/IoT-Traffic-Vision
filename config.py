# config.py

# Model
MODEL_PATH = "yolov8n.pt"

# Kelas kendaraan (COCO)
VEHICLE_CLASSES = {
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck"
}

# Warna
COLORS = {
    "car": (0, 255, 0),
    "motorcycle": (0, 165, 255),
    "bus": (255, 0, 0),
    "truck": (0, 0, 255)
}

# Garis virtual
LINE_Y = 300
TOLERANCE = 10