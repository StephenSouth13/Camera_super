import cv2
import numpy as np
import pickle
import os

# Cấu hình
DATASET_PATH = "dataset"
IMG_SIZE = (128, 128)

encodings = []
names = []

print("🚀 Đang bắt đầu mã hóa dữ liệu...")

if not os.path.exists(DATASET_PATH):
    os.makedirs(DATASET_PATH)
    print(f"❌ Thư mục {DATASET_PATH} trống. Hãy bỏ ảnh vào dataset/Long/1.jpg")
    exit()

for person_name in os.listdir(DATASET_PATH):
    person_path = os.path.join(DATASET_PATH, person_name)
    if not os.path.isdir(person_path): continue

    for img_name in os.listdir(person_path):
        img_path = os.path.join(person_path, img_name)
        img = cv2.imread(img_path)
        if img is None: continue

        # Tiền xử lý ảnh: Resize và chuẩn hóa
        img = cv2.resize(img, IMG_SIZE)
        encoding = img.flatten() / 255.0

        encodings.append(encoding)
        names.append(person_name)
        print(f"✅ Đã học mặt: {person_name} ({img_name})")

if len(encodings) > 0:
    data = {"encodings": encodings, "names": names}
    with open("encodings.pickle", "wb") as f:
        pickle.dump(data, f)
    print("\n💾 Đã lưu file encodings.pickle thành công!")
else:
    print("❌ Không tìm thấy ảnh nào để mã hóa!")