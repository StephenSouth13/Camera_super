# Save file này tên là: main.py
import cv2
import numpy as np
import pickle
from datetime import datetime
from mediapipe.python.solutions.face_detection import FaceDetection
from supabase import create_client, Client

# 1. CONFIG
SUPABASE_URL = "https://rtevujbhjtimsetcpauv.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJ0ZXZ1amJoanRpbXNldGNwYXV2Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzE1OTM3NzEsImV4cCI6MjA4NzE2OTc3MX0.lNUnsTzb45Rq23bIFOOInkUyBzrV0scWaHNabg74Q54"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
detector = FaceDetection(model_selection=1, min_detection_confidence=0.5)

try:
    with open("encodings.pickle", "rb") as f:
        data = pickle.load(f)
    print("✅ Đã nạp dữ liệu nhận diện.")
except:
    print("❌ LỖI: Chạy encode_faces.py trước!")
    exit()

rtsp_url = "rtsp://admin:admin123@192.168.110.135:554/live"
cap = cv2.VideoCapture(rtsp_url)
marked = set()
last_reset_hour = datetime.now().hour

print("🚀 Camera Super đang quét... (ESC để thoát)")

while True:
    ret, frame = cap.read()
    if not ret:
        print("⏳ Thử kết nối lại camera...")
        cap.release()
        cv2.waitKey(2000)
        cap = cv2.VideoCapture(rtsp_url)
        continue

    # Reset danh sách mỗi tiếng
    if datetime.now().hour != last_reset_hour:
        marked.clear()
        last_reset_hour = datetime.now().hour
        print("🧹 Đã reset danh sách marked.")

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = detector.process(rgb)

    if results.detections:
        for det in results.detections:
            bbox = det.location_data.relative_bounding_box
            h, w, _ = frame.shape
            x, y, ww, hh = int(bbox.xmin * w), int(bbox.ymin * h), int(bbox.width * w), int(bbox.height * h)
            
            face_crop_img = frame[max(0,y):min(h,y+hh), max(0,x):min(w,x+ww)]
            if face_crop_img.size == 0: continue
            
            face_crop = cv2.resize(face_crop_img, (128, 128)).flatten() / 255.0
            distances = np.linalg.norm(np.array(data["encodings"]) - face_crop, axis=1)
            min_dist = np.min(distances)
            name = data["names"][np.argmin(distances)] if min_dist < 18 else "Unknown"

            # Vẽ UI
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x+ww, y+hh), color, 2)
            cv2.putText(frame, f"{name} ({int(min_dist)})", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            # Check-in
            if name != "Unknown" and name not in marked:
                try:
                    supabase.table("attendance").insert({
                        "user_id": name, "status": "checked_in",
                        "check_in_time": datetime.now().isoformat(),
                        "method": "AI_CAMERA_XIAOMI_2K"
                    }).execute()
                    print(f"✅ Đã điểm danh: {name}")
                    marked.add(name)
                except Exception as e:
                    print(f"❌ Lỗi Supabase: {e}")

    cv2.imshow("Cham cong AI - Camera Super (Long_Hate_Dev)", frame)
    if cv2.waitKey(1) & 0xFF == 27: break

cap.release()
cv2.destroyAllWindows()