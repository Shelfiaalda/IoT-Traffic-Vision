from config import LINE_Y, VEHICLE_CLASSES

class VehicleCounter:
    def __init__(self):
        self.tracked = {}
        self.total = 0
        self.counts = {v: 0 for v in VEHICLE_CLASSES.values()}
        
        # Untuk menyimpan confidence score
        self.confidence_history = []

    def update(self, detections):
        """
        Update tracking dan hitung kendaraan
        """
        for det in detections:
            track_id = det['id']
            class_id = det['class']
            confidence = det['confidence']

            if track_id == -1:
                continue

            if class_id not in VEHICLE_CLASSES:
                continue

            vehicle_type = VEHICLE_CLASSES[class_id]

            x1, y1, x2, y2 = det['bbox']
            center_y = (y1 + y2) // 2

            if track_id not in self.tracked:
                self.tracked[track_id] = {
                    "last_y": center_y,
                    "crossed": False,
                    "type": vehicle_type,
                    "confidence": confidence
                }
                continue

            prev_y = self.tracked[track_id]["last_y"]

            if not self.tracked[track_id]["crossed"]:
                if prev_y < LINE_Y and center_y >= LINE_Y:
                    self._count(vehicle_type, confidence)
                    self.tracked[track_id]["crossed"] = True
                    
                    self.confidence_history.append({
                        "vehicle": vehicle_type,
                        "confidence": confidence,
                        "track_id": track_id
                    })

                elif prev_y > LINE_Y and center_y <= LINE_Y:
                    self._count(vehicle_type, confidence)
                    self.tracked[track_id]["crossed"] = True
                    
                    self.confidence_history.append({
                        "vehicle": vehicle_type,
                        "confidence": confidence,
                        "track_id": track_id
                    })

            self.tracked[track_id]["last_y"] = center_y

    def _count(self, vehicle_type, confidence):
        """Menambah hitungan dengan menampilkan confidence score (tanpa icon)"""
        self.total += 1
        self.counts[vehicle_type] += 1
        
        # Konversi confidence ke persentase
        confidence_percent = confidence * 100
        
        # Output ke console TANPA ICON
        print(f"[COUNTED] {vehicle_type.upper()} | Confidence: {confidence_percent:.1f}% | Total: {self.total}")
        
        # Bar visual confidence
        bar_length = int(confidence * 20)
        bar = "=" * bar_length + "-" * (20 - bar_length)
        print(f"           Confidence: [{bar}] {confidence_percent:.1f}%")

    def reset(self):
        self.tracked.clear()
        self.total = 0
        self.counts = {v: 0 for v in VEHICLE_CLASSES.values()}
        self.confidence_history.clear()
    
    def print_confidence_stats(self):
        """Tampilkan statistik confidence score"""
        if not self.confidence_history:
            print("\n[WARNING] Tidak ada data confidence")
            return
        
        print("\n" + "="*60)
        print("STATISTIK CONFIDENCE SCORE")
        print("="*60)
        
        # Hitung statistik
        confidences = [h['confidence'] for h in self.confidence_history]
        avg_conf = sum(confidences) / len(confidences)
        min_conf = min(confidences)
        max_conf = max(confidences)
        
        # Kategori confidence
        high = len([c for c in confidences if c >= 0.75])
        medium = len([c for c in confidences if 0.5 <= c < 0.75])
        low = len([c for c in confidences if c < 0.5])
        
        print(f"Total Kendaraan Terhitung: {self.total}")
        print(f"Rata-rata Confidence: {avg_conf*100:.1f}%")
        print(f"Confidence Terendah: {min_conf*100:.1f}%")
        print(f"Confidence Tertinggi: {max_conf*100:.1f}%")
        print("-"*60)
        print("DISTRIBUSI CONFIDENCE:")
        print(f"   High (>75%):   {high} kendaraan ({high/self.total*100:.1f}%)")
        print(f"   Medium (50-75%): {medium} kendaraan ({medium/self.total*100:.1f}%)")
        print(f"   Low (<50%):    {low} kendaraan ({low/self.total*100:.1f}%)")
        print("="*60)
        
        # Tampilkan detail per kendaraan
        print("\nDETAIL PER KENDARAAN:")
        print("-"*60)
        for i, h in enumerate(self.confidence_history, 1):
            conf_percent = h['confidence'] * 100
            status = "HIGH" if h['confidence'] >= 0.75 else "MEDIUM" if h['confidence'] >= 0.50 else "LOW"
            
            print(f"   {i}. {h['vehicle'].upper():12} | Confidence: {conf_percent:5.1f}% | Status: {status} | Track ID: {h['track_id']}")
        
        if len(self.confidence_history) > 10:
            print(f"   ... dan {len(self.confidence_history)} kendaraan lainnya")