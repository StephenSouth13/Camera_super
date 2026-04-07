import cv2
import numpy as np
import pickle
from datetime import datetime
import mediapipe as mp

# =========================
# Mediapipe init
# =========================
mp_face = mp.solutions.face_detection
detector = mp_face.FaceDetection(
    model_selection=1,
    min_detection_confidence=0.5
)

# =========================
# LOAD DATA
# =========================
try:
    with open("encodings.pickle", "rb") as f:
        data = pickle.load(f)
    print("✅ Đã nạp dữ liệu nhận diện.")
except:
    print("❌ LỖI: Hãy chạy python encode_faces.py trước!")
    exit()

# =========================
# CAMERA
# =========================
rtsp_url = "rtsp://admin:admin123@192.168.110.135:554/live"
cap = cv2.VideoCapture(rtsp_url)

marked = set()

print("🚀 Hệ thống Camera Super đang hoạt động... (ESC để thoát)")

while True:
    ret, frame = cap.read()
    if not ret:
        print("⏳ Đang chờ camera...")
        continue

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = detector.process(rgb)

    if results.detections:
        for det in results.detections:
            bbox = det.location_data.relative_bounding_box
            h, w, _ = frame.shape
            x, y, ww, hh = int(bbox.xmin * w), int(bbox.ymin * h), int(bbox.width * w), int(bbox.height * h)

            if ww <= 0 or hh <= 0:
                continue

            face_crop = cv2.resize(frame[max(0,y):y+hh, max(0,x):x+ww], (128, 128)).flatten() / 255.0

            distances = np.linalg.norm(np.array(data["encodings"]) - face_crop, axis=1)
            min_dist = np.min(distances)

            name = data["names"][np.argmin(distances)] if min_dist < 18 else "Unknown"

            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)

            cv2.rectangle(frame, (x, y), (x+ww, y+hh), color, 2)
            cv2.putText(frame, f"{name} ({int(min_dist)})", (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            if name != "Unknown" and name not in marked:
                time_now = datetime.now().strftime("%H:%M:%S")
                with open("attendance.txt", "a", encoding="utf-8") as f:
                    f.write(f"{name} - {time_now}\n")
                print(f"✅ {name} check-in lúc {time_now}")
                marked.add(name)

    cv2.imshow("Cham cong AI - Camera Super", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()