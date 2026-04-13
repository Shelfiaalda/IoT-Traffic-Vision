# utils.py - Label kendaraan tidak akan menimpa panel hitam

import cv2
from config import LINE_Y, COLORS, VEHICLE_CLASSES

# Posisi panel (digunakan untuk pengecekan tabrakan)
PANEL_X = 8
PANEL_Y = 8
PANEL_W = 280
PANEL_H = 210

def is_overlapping_panel(x, y, w, h):
    """Cek apakah area (x,y,w,h) overlap dengan panel"""
    panel_right = PANEL_X + PANEL_W
    panel_bottom = PANEL_Y + PANEL_H
    obj_right = x + w
    obj_bottom = y + h
    
    # Cek overlap
    if x > panel_right or obj_right < PANEL_X:
        return False
    if y > panel_bottom or obj_bottom < PANEL_Y:
        return False
    return True

def draw_ui(frame, detections, counter):
    height, width = frame.shape[:2]
    
    # Gambar garis virtual
    cv2.line(frame, (0, LINE_Y), (width, LINE_Y), (0, 255, 255), 2)
    cv2.putText(frame, "COUNT LINE", (10, LINE_Y - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    
    for det in detections:
        x1, y1, x2, y2 = det['bbox']
        class_id = det['class']
        confidence = det['confidence']
        
        if class_id in VEHICLE_CLASSES:
            vehicle_type = VEHICLE_CLASSES[class_id]
            color = COLORS.get(vehicle_type, (255, 255, 255))
            
            # Tentukan warna berdasarkan confidence
            if confidence >= 0.75:
                conf_color = (0, 255, 0)      # Hijau
            elif confidence >= 0.50:
                conf_color = (0, 255, 255)    # Kuning
            else:
                conf_color = (0, 0, 255)      # Merah
            
            # Gambar box
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Label
            label = f"{vehicle_type.upper()} {confidence*100:.1f}%"
            if det['id'] != -1:
                label = f"ID:{det['id']} {label}"
            
            # Hitung ukuran teks
            (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
            
            # Posisi label (default di atas bounding box)
            label_x = x1
            label_y = y1 - 8
            
            # CEK APAKAH LABEL AKAN MENIMPA PANEL
            if is_overlapping_panel(label_x, label_y - text_h, text_w, text_h + 4):
                # Jika overlap, coba tempatkan di kanan bounding box
                label_x = x2 + 5
                label_y = y1 + 15
                
                # Jika masih overlap atau melebihi batas kanan layar, tempatkan di bawah
                if label_x + text_w > width - 10:
                    label_x = x1
                    label_y = y2 + 20
            
            # Gambar background label
            cv2.rectangle(frame, (label_x, label_y - text_h - 4), 
                         (label_x + text_w + 5, label_y + 4), conf_color, -1)
            cv2.putText(frame, label, (label_x + 2, label_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
            
            # Confidence bar (tetap di bawah bounding box)
            bar_width = int((x2 - x1) * confidence)
            cv2.rectangle(frame, (x1, y2+2), (x1+bar_width, y2+8), conf_color, -1)
            cv2.rectangle(frame, (x1, y2+2), (x2, y2+8), (100, 100, 100), 1)
    
    # ========== PANEL UTAMA ==========
    # Background panel semi-transparan
    overlay = frame.copy()
    cv2.rectangle(overlay, (PANEL_X, PANEL_Y), (PANEL_X + PANEL_W, PANEL_Y + PANEL_H), (0, 0, 0), -1)
    frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
    
    # Border panel (garis tepi)
    cv2.rectangle(frame, (PANEL_X, PANEL_Y), (PANEL_X + PANEL_W, PANEL_Y + PANEL_H), (150, 150, 150), 1)
    
    # ----- Header -----
    y_pos = PANEL_Y + 28
    cv2.putText(frame, "VEHICLE COUNTER", (PANEL_X + 12, y_pos),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
    
    # Garis pemisah header
    y_pos += 8
    cv2.line(frame, (PANEL_X + 8, y_pos), (PANEL_X + PANEL_W - 8, y_pos), (100, 100, 100), 1)
    
    # ----- TOTAL -----
    y_pos += 25
    cv2.putText(frame, f"TOTAL: {counter.total}", (PANEL_X + 15, y_pos),
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # ----- Detail per jenis kendaraan -----
    y_pos += 30
    for vehicle, count in counter.counts.items():
        color = COLORS.get(vehicle, (255, 255, 255))
        text = f"{vehicle.upper()}: {count}"
        cv2.putText(frame, text, (PANEL_X + 18, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 1)
        y_pos += 24
    
    # Garis pemisah sebelum threshold
    y_pos += 5
    cv2.line(frame, (PANEL_X + 8, y_pos), (PANEL_X + PANEL_W - 8, y_pos), (100, 100, 100), 1)
    
    # ----- Confidence Threshold -----
    y_pos += 22
    cv2.putText(frame, "Confidence Threshold: 50%", (PANEL_X + 15, y_pos),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    
    # ----- Avg Confidence (rata-rata) -----
    y_pos += 22
    avg_conf = 0
    if hasattr(counter, 'confidence_history') and counter.confidence_history:
        confs = [h['confidence'] for h in counter.confidence_history]
        avg_conf = (sum(confs) / len(confs)) * 100
    
    cv2.putText(frame, f"Avg Confidence: {avg_conf:.1f}%", (PANEL_X + 15, y_pos),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    
    # ----- FPS -----
    y_pos += 22
    fps_text = "FPS: --"
    if hasattr(draw_ui, 'fps'):
        fps_text = f"FPS: {draw_ui.fps}"
    cv2.putText(frame, fps_text, (PANEL_X + 15, y_pos),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    
    # ========== CONTROLS DI BAWAH ==========
    cv2.putText(frame, "[Q] Quit  [R] Reset  [C] Stats  [S] Screenshot", 
                (10, height - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 180, 180), 1)
    
    return frame

# Fungsi helper untuk update FPS (dipanggil dari main)
def update_ui_fps(fps):
    draw_ui.fps = fps