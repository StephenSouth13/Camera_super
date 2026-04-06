import face_recognition
import cv2
import numpy as np
import pickle

# 1. Nạp dữ liệu đã mã hóa
with open("encodings.pickle", "rb") as f:
    data = pickle.load(f)

# 2. Link RTSP (Thay đúng IP của bạn)
# Lưu ý: admin/admin123 là acc mặc định khi bật stream trên HASS
# Thay link RTSP vào đây
video_capture = cv2.VideoCapture("rtsp://admin:admin123@192.168.110.135:554/live")

print("Hệ thống Camera Super đang quét... Nhấn 'q' để thoát.")

while True:
    ret, frame = video_capture.read()
    if not ret:
        print("Đang chờ tín hiệu từ Camera...")
        continue
    
    # Tăng tốc xử lý bằng cách giảm kích thước ảnh
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    # Tìm vị trí và mã hóa khuôn mặt trong frame hiện tại
    face_locations = face_recognition.face_locations(rgb_small_frame)
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
        # So sánh với dữ liệu mẫu
        matches = face_recognition.compare_faces(data["encodings"], face_encoding, tolerance=0.45)
        name = "Unknown"

        if True in matches:
            first_match_index = matches.index(True)
            name = data["names"][first_match_index]
            
            # Vẽ khung và tên lên màn hình (nhân 4 để về kích thước cũ)
            cv2.rectangle(frame, (left*4, top*4), (right*4, bottom*4), (0, 255, 0), 2)
            cv2.putText(frame, f"{name} - OK", (left*4, top*4 - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            
            print(f">>> NHẬN DIỆN: {name}")

    # Hiển thị kết quả
    cv2.imshow('He thong Cham cong AI', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Giải phóng bộ nhớ
video_capture.release()
cv2.destroyAllWindows()