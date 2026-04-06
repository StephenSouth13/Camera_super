#D:\Python\Camera_super\encode_faces.py
import face_recognition
import pickle
import os

# Đường dẫn đến ảnh của bạn (Hãy để 1 cái ảnh long.jpg vào thư mục này)
image_path = "data/images/long.jpg" 

def encode_user():
    image = face_recognition.load_image_file(image_path)
    encoding = face_recognition.face_encodings(image)[0]
    
    # Lưu vào file để main.py dùng luôn, không cần load lại ảnh
    with open("encodings.pickle", "wb") as f:
        pickle.dump({"encodings": [encoding], "names": ["Long"]}, f)
    print("Đã mã hóa thành công khuôn mặt của Long!")

if __name__ == "__main__":
    if os.path.exists(image_path):
        encode_user()
    else:
        print(f"Bạn chưa để ảnh vào {image_path}")