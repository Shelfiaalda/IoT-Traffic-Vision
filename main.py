# main.py - Versi Final dengan Threading

import cv2
import threading
import queue
import time
from detection import detect
from counter_kendaraan import VehicleCounter
from utils import draw_ui
import os

class VehicleCounterSystem:
    def __init__(self, video_source="videos/jalan.mp4"):
        self.video_source = video_source
        self.cap = None
        self.frame_queue = queue.Queue(maxsize=10)
        self.result_queue = queue.Queue(maxsize=10)
        self.running = True
        self.counter = VehicleCounter()
        self.fps_display = 0
        self.frame_count = 0
        self.last_detections = []
        
    def capture_frames(self):
        """Thread 1: Membaca video"""
        print("📹 Thread Capture: Started")
        self.cap = cv2.VideoCapture(self.video_source)
        
        if not self.cap.isOpened():
            print(f"❌ Error: Cannot open video {self.video_source}")
            self.running = False
            return
        
        # Ambil FPS asli video
        original_fps = self.cap.get(cv2.CAP_PROP_FPS)
        print(f"📊 Original FPS: {original_fps:.2f}")
        
        target_width = 640
        target_height = 480
        
        while self.running:
            ret, frame = self.cap.read()
            
            if not ret:
                print("📹 Video selesai")
                self.running = False
                break
            
            # Resize frame
            frame = cv2.resize(frame, (target_width, target_height))
            
            # Kirim ke queue (skip jika penuh)
            if self.frame_queue.full():
                try:
                    self.frame_queue.get_nowait()
                except queue.Empty:
                    pass
            
            self.frame_queue.put(frame)
            
            # Kontrol kecepatan capture
            time.sleep(0.001)  # Biar tidak terlalu cepat
        
        self.cap.release()
        print("📹 Thread Capture: Stopped")
    
    def process_frames(self):
        """Thread 2: Deteksi dan counting"""
        print("🤖 Thread Processing: Started")
        detection_interval = 3  # Proses tiap 3 frame
        frame_counter = 0
        
        while self.running:
            try:
                # Ambil frame dari queue dengan timeout
                frame = self.frame_queue.get(timeout=0.5)
                frame_counter += 1
                
                # Proses deteksi sesuai interval
                if frame_counter % detection_interval == 0:
                    detections = detect(frame)
                    self.counter.update(detections)
                    self.last_detections = detections
                    
                    # Print status realtime
                    if self.counter.total > 0 and frame_counter % 30 == 0:
                        print(f"📊 Status: Total={self.counter.total}, Car={self.counter.counts['car']}, Bus={self.counter.counts['bus']}")
                
                # Kirim hasil ke display queue
                if self.result_queue.full():
                    try:
                        self.result_queue.get_nowait()
                    except queue.Empty:
                        pass
                
                self.result_queue.put((frame.copy(), self.last_detections.copy(), self.counter))
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Processing error: {e}")
        
        print("🤖 Thread Processing: Stopped")
    
    def display_frames(self):
        """Thread 3: Display UI"""
        print("🖥️ Thread Display: Started")
        fps_counter = 0
        fps_timer = time.time()
        
        while self.running:
            try:
                # Ambil hasil dari queue
                frame, detections, counter = self.result_queue.get(timeout=0.5)
                
                # Hitung FPS
                fps_counter += 1
                if time.time() - fps_timer >= 1.0:
                    self.fps_display = fps_counter
                    fps_counter = 0
                    fps_timer = time.time()
                
                # Draw UI
                frame = draw_ui(frame, detections, counter)
                
                # Tampilkan FPS
                cv2.putText(frame, f"FPS: {self.fps_display}", (10, 180),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                
                # Tampilkan frame
                cv2.imshow("Vehicle Counter System", frame)
                
                # Kontrol keyboard
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("🛑 User quit")
                    self.running = False
                    break
                elif key == ord('r'):
                    print("🔄 Reset counter")
                    self.counter.reset()
                    self.last_detections = []
                elif key == ord('s'):
                    # Screenshot
                    cv2.imwrite(f"screenshot_{int(time.time())}.jpg", frame)
                    print("📸 Screenshot saved")
                    
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Display error: {e}")
        
        cv2.destroyAllWindows()
        print("🖥️ Thread Display: Stopped")
    
    def start(self):
        """Start all threads"""
        print("="*50)
        print("🚦 VEHICLE COUNTER SYSTEM - THREADED VERSION")
        print("="*50)
        print("🎮 Controls:")
        print("   'q' - Quit")
        print("   'r' - Reset counter")
        print("   's' - Screenshot")
        print("="*50)
        
        # Buat threads
        capture_thread = threading.Thread(target=self.capture_frames, name="Capture")
        process_thread = threading.Thread(target=self.process_frames, name="Process")
        display_thread = threading.Thread(target=self.display_frames, name="Display")
        
        # Start threads
        capture_thread.start()
        process_thread.start()
        display_thread.start()
        
        # Wait untuk semua thread selesai
        capture_thread.join()
        process_thread.join()
        display_thread.join()
        
        # Print final result
        print("\n" + "="*50)
        print("📊 FINAL RESULT")
        print("="*50)
        print(f"🚗 TOTAL VEHICLES: {self.counter.total}")
        print("-"*50)
        for vehicle, count in self.counter.counts.items():
            if count > 0:
                print(f"   {vehicle.upper()}: {count}")
        print("="*50)

def main():
    # Cek file video
    video_path = "videos/jalan.mp4"
    if not os.path.exists(video_path):
        print(f"❌ Video not found: {video_path}")
        print("📁 Please make sure the video file exists.")
        return
    
    # Run system
    system = VehicleCounterSystem(video_path)
    
    try:
        system.start()
    except KeyboardInterrupt:
        print("\n⚠️ Program interrupted by user")
    finally:
        print("👋 Program terminated")

if __name__ == "__main__":
    main()