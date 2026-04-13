# main.py - Dengan update FPS ke UI

import cv2
import threading
import queue
import time
from detection import detect
from counter_kendaraan import VehicleCounter
from utils import draw_ui, update_ui_fps
import os

class VehicleCounterSystem:
    def __init__(self, video_source="videos/jalan.mp4"):
        self.video_source = video_source
        self.cap = None
        self.frame_queue = queue.Queue(maxsize=5)
        self.result_queue = queue.Queue(maxsize=5)
        self.running = True
        self.counter = VehicleCounter()
        self.fps_display = 0
        self.frame_count = 0
        self.last_detections = []
        
    def capture_frames(self):
        """Thread 1: Membaca video"""
        print("[THREAD] Capture: Started")
        self.cap = cv2.VideoCapture(self.video_source)
        
        if not self.cap.isOpened():
            print(f"[ERROR] Cannot open video: {self.video_source}")
            self.running = False
            return
        
        original_fps = self.cap.get(cv2.CAP_PROP_FPS)
        print(f"[INFO] Original FPS: {original_fps:.2f}")
        
        target_width = 640
        target_height = 480
        
        while self.running:
            ret, frame = self.cap.read()
            
            if not ret:
                print("[INFO] Video finished")
                self.running = False
                break
            
            frame = cv2.resize(frame, (target_width, target_height))
            
            if self.frame_queue.full():
                try:
                    self.frame_queue.get_nowait()
                except queue.Empty:
                    pass
            
            self.frame_queue.put(frame)
            time.sleep(0.001)
        
        self.cap.release()
        print("[THREAD] Capture: Stopped")
    
    def process_frames(self):
        """Thread 2: Deteksi dan counting"""
        print("[THREAD] Processing: Started")
        
        detection_interval = 1
        frame_counter = 0
        
        while self.running:
            try:
                frame = self.frame_queue.get(timeout=0.5)
                frame_counter += 1
                
                if frame_counter % detection_interval == 0:
                    detections = detect(frame)
                    self.counter.update(detections)
                    self.last_detections = detections
                    
                    if frame_counter % 90 == 0:
                        avg_conf = self.get_avg_confidence()
                        print(f"\n[STATUS] Frame {frame_counter}:")
                        print(f"   Total: {self.counter.total}")
                        print(f"   Detail: {self.counter.counts}")
                        print(f"   Avg Confidence: {avg_conf:.1f}%\n")
                
                if self.result_queue.full():
                    try:
                        self.result_queue.get_nowait()
                    except queue.Empty:
                        pass
                
                self.result_queue.put((frame.copy(), self.last_detections.copy(), self.counter))
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"[ERROR] Processing: {e}")
        
        print("[THREAD] Processing: Stopped")
    
    def get_avg_confidence(self):
        """Hitung rata-rata confidence dari history"""
        if hasattr(self.counter, 'confidence_history') and self.counter.confidence_history:
            confs = [h['confidence'] for h in self.counter.confidence_history]
            return (sum(confs) / len(confs)) * 100
        return 0
    
    def display_frames(self):
        """Thread 3: Display UI"""
        print("[THREAD] Display: Started")
        fps_counter = 0
        fps_timer = time.time()
        
        while self.running:
            try:
                frame, detections, counter = self.result_queue.get(timeout=0.5)
                
                fps_counter += 1
                if time.time() - fps_timer >= 1.0:
                    self.fps_display = fps_counter
                    fps_counter = 0
                    fps_timer = time.time()
                
                # Update FPS ke UI
                update_ui_fps(self.fps_display)
                
                # Draw UI
                frame = draw_ui(frame, detections, counter)
                
                cv2.imshow("Vehicle Counter System", frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("[INFO] User quit")
                    self.running = False
                    break
                elif key == ord('r'):
                    print("[INFO] Reset counter")
                    self.counter.reset()
                    self.last_detections = []
                elif key == ord('s'):
                    cv2.imwrite(f"screenshot_{int(time.time())}.jpg", frame)
                    print("[INFO] Screenshot saved")
                elif key == ord('c'):
                    self.counter.print_confidence_stats()
                    
            except queue.Empty:
                continue
            except Exception as e:
                print(f"[ERROR] Display: {e}")
        
        cv2.destroyAllWindows()
        print("[THREAD] Display: Stopped")
    
    def start(self):
        """Start all threads"""
        print("="*60)
        print("VEHICLE COUNTER SYSTEM - WITH CONFIDENCE SCORE")
        print("="*60)
        print("CONTROLS:")
        print("   [Q] - Quit")
        print("   [R] - Reset counter")
        print("   [S] - Screenshot")
        print("   [C] - Show confidence statistics")
        print("="*60)
        
        capture_thread = threading.Thread(target=self.capture_frames, name="Capture")
        process_thread = threading.Thread(target=self.process_frames, name="Process")
        display_thread = threading.Thread(target=self.display_frames, name="Display")
        
        capture_thread.start()
        process_thread.start()
        display_thread.start()
        
        capture_thread.join()
        process_thread.join()
        display_thread.join()
        
        print("\n" + "="*60)
        print("PROGRAM FINISHED")
        print("="*60)
        print(f"TOTAL VEHICLES: {self.counter.total}")
        print("-"*60)
        for vehicle, count in self.counter.counts.items():
            if count > 0:
                print(f"   {vehicle.upper()}: {count}")
        
        self.counter.print_confidence_stats()

def main():
    video_path = "videos/jalan.mp4"
    if not os.path.exists(video_path):
        print(f"[ERROR] Video not found: {video_path}")
        print("[INFO] Please make sure the video file exists.")
        return
    
    system = VehicleCounterSystem(video_path)
    
    try:
        system.start()
    except KeyboardInterrupt:
        print("\n[WARNING] Program interrupted by user")
    finally:
        print("[INFO] Program terminated")

if __name__ == "__main__":
    main()