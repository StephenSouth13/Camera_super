import face_recognition
import cv2
import numpy as np
import pickle

# 1. Load dữ liệu khuôn mặt đã mã hóa
with open("encodings.pickle", "rb") as f:
    data = pickle.load(f)

# 2. Kết nối tới luồng từ Home Assistant
# Link này HASS sẽ cấp cho bạn sau khi setup xong bước 1
video_capture = cv2.VideoCapture("rtsp://admin:password@192.168.1.x:554/live")

while True:
    ret, frame = video_capture.read()
    
    # Resize khung hình xuống 1/4 để xử lý nhanh hơn (Quan trọng với cam 2K)
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    # Tìm khuôn mặt trong frame hiện tại
    face_locations = face_recognition.face_locations(rgb_small_frame)
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

    for face_encoding in face_encodings:
        # So sánh với dữ liệu nhân viên
        matches = face_recognition.compare_faces(data["encodings"], face_encoding)
        name = "Unknown"

        if True in matches:
            first_match_index = matches.index(True)
            name = data["names"][first_match_index]
            # Gọi hàm ghi vào file CSV hoặc Database ở đây
            print(f"Đã nhận diện: {name} - Đang ghi nhận chấm công...")

    # Hiển thị lên màn hình (để debug)
    cv2.imshow('Video', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break