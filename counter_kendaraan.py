# counter_kendaraan.py

from config import LINE_Y, VEHICLE_CLASSES

class VehicleCounter:
    def __init__(self):
        self.tracked = {}
        self.total = 0
        self.counts = {v: 0 for v in VEHICLE_CLASSES.values()}

    def update(self, detections):
        """
        Update tracking dan hitung kendaraan
        """
        # Konversi detections ke format yang diharapkan
        for det in detections:
            track_id = det['id']
            class_id = det['class']

            if track_id == -1:  # Skip jika tidak ada ID tracking
                continue

            if class_id not in VEHICLE_CLASSES:
                continue

            vehicle_type = VEHICLE_CLASSES[class_id]

            x1, y1, x2, y2 = det['bbox']
            center_y = (y1 + y2) // 2

            # Jika object baru
            if track_id not in self.tracked:
                self.tracked[track_id] = {
                    "last_y": center_y,
                    "crossed": False,
                    "type": vehicle_type
                }
                continue

            prev_y = self.tracked[track_id]["last_y"]

            # Cek crossing
            if not self.tracked[track_id]["crossed"]:
                if prev_y < LINE_Y and center_y >= LINE_Y:
                    self._count(vehicle_type)
                    self.tracked[track_id]["crossed"] = True

                elif prev_y > LINE_Y and center_y <= LINE_Y:
                    self._count(vehicle_type)
                    self.tracked[track_id]["crossed"] = True

            # Update posisi
            self.tracked[track_id]["last_y"] = center_y

    def _count(self, vehicle_type):
        self.total += 1
        self.counts[vehicle_type] += 1
        print(f"🚗 {vehicle_type} counted! Total: {self.total}")

    def reset(self):
        self.tracked.clear()
        self.total = 0
        for k in self.counts:
            self.counts[k] = 0