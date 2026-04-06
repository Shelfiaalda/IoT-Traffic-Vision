# utils.py

import cv2
from config import LINE_Y, COLORS, VEHICLE_CLASSES

def draw_ui(frame, detections, counter):
    """Gambar UI dengan optimasi"""
    
    # Buat overlay untuk transparansi
    overlay = frame.copy()
    
    # Background panel (transparan)
    cv2.rectangle(overlay, (5, 5), (220, 180), (0, 0, 0), -1)
    frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)
    
    # Garis virtual dengan animasi
    line_color = (0, 255, 255)
    cv2.line(frame, (0, LINE_Y), (frame.shape[1], LINE_Y), line_color, 3)
    
    # Efek garis putus-putus
    for i in range(0, frame.shape[1], 30):
        cv2.line(frame, (i, LINE_Y), (i+15, LINE_Y), (255, 255, 255), 2)
    
    cv2.putText(frame, "► COUNT LINE ◄", (frame.shape[1]//2 - 80, LINE_Y - 8),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    # Title
    cv2.putText(frame, "VEHICLE COUNTER SYSTEM", (frame.shape[1]//2 - 120, 25),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    
    # Counter panel
    y_offset = 55
    cv2.putText(frame, f"TOTAL: {counter.total}", (15, y_offset),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    # Vehicle counts with icons
    y_offset += 25
    for vehicle, count in counter.counts.items():
        color = COLORS.get(vehicle, (255, 255, 255))
        
        # Icon sederhana
        icon = "🚗" if vehicle == "car" else "🏍️" if vehicle == "motorcycle" else "🚌" if vehicle == "bus" else "🚚"
        
        cv2.putText(frame, f"{icon} {vehicle}: {count}", (15, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        y_offset += 22
    
    # Draw bounding boxes untuk detections
    for det in detections:
        x1, y1, x2, y2 = det['bbox']
        class_id = det['class']
        
        if class_id in VEHICLE_CLASSES:
            vehicle_type = VEHICLE_CLASSES[class_id]
            color = COLORS.get(vehicle_type, (255, 255, 255))
            
            # Gambar box dengan style
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Efek corner
            cv2.rectangle(frame, (x1, y1), (x1+10, y1+3), color, -1)
            cv2.rectangle(frame, (x2-10, y1), (x2, y1+3), color, -1)
            cv2.rectangle(frame, (x1, y2-3), (x1+10, y2), color, -1)
            cv2.rectangle(frame, (x2-10, y2-3), (x2, y2), color, -1)
            
            # Label background
            label = f"{vehicle_type} {det['confidence']:.2f}"
            if det['id'] != -1:
                label = f"ID:{det['id']} {label}"
            
            (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
            cv2.rectangle(frame, (x1, y1-20), (x1+text_w+5, y1), color, -1)
            cv2.putText(frame, label, (x1+2, y1-5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    
    # Controls panel (bottom)
    controls_y = frame.shape[0] - 30
    cv2.rectangle(overlay, (5, controls_y-25), (300, controls_y+5), (0, 0, 0), -1)
    frame = cv2.addWeighted(overlay, 0.5, frame, 0.5, 0)
    
    cv2.putText(frame, "[Q] Quit  [R] Reset  [S] Screenshot", (10, controls_y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    return frame