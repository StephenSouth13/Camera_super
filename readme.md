# Camera Super · Chấm công bằng nhận diện khuôn mặt qua camera IP

Dự án thử nghiệm IoT của **Quách Thành Long**: đọc luồng RTSP từ camera Xiaomi Mi 360° Home Security Camera 2K, phát hiện khuôn mặt bằng MediaPipe, so khớp với ảnh mẫu đã mã hoá và ghi lượt điểm danh vào bảng `attendance` trên Supabase. Home Assistant (kèm tích hợp `xiaomi_miot`) được dùng để kết nối và quản lý camera Xiaomi trong mạng nội bộ.

Đây là bản prototype học tập, chạy trên máy cá nhân. Chưa phải hệ thống chấm công hoàn chỉnh.

---

## Luồng hoạt động

```
Camera Xiaomi 2K (quản lý qua Home Assistant + xiaomi_miot) ──► luồng RTSP trong LAN
        │
        ▼
main.py: OpenCV đọc frame → MediaPipe phát hiện khuôn mặt
        │
        ▼
Cắt khuôn mặt, resize 128×128, so khoảng cách với encodings.pickle
        │
        ├── khớp (khoảng cách < 18) → vẽ khung xanh, ghi Supabase "attendance"
        └── không khớp → "Unknown", khung đỏ
```

---

## Cấu trúc repo

| Đường dẫn | Vai trò |
|---|---|
| [`encode_faces.py`](https://github.com/StephenSouth13/Camera_super/blob/main/encode_faces.py) | Đọc ảnh trong `dataset/<tên>/`, resize 128×128, chuẩn hoá điểm ảnh về 0–1 và lưu vector cùng tên vào `encodings.pickle` |
| [`main.py`](https://github.com/StephenSouth13/Camera_super/blob/main/main.py) | Chương trình chính: đọc RTSP, phát hiện và so khớp khuôn mặt, hiển thị cửa sổ theo dõi, ghi điểm danh lên Supabase |
| [`encodings.pickle`](https://github.com/StephenSouth13/Camera_super/blob/main/encodings.pickle) | Dữ liệu mẫu do `encode_faces.py` sinh ra |
| [`dataset/`](https://github.com/StephenSouth13/Camera_super/tree/main/dataset) | Ảnh mẫu, mỗi người một thư mục con (`dataset/<tên>/*.jpg`); có sẵn `attendance.csv` rỗng |
| [`hass_config/`](https://github.com/StephenSouth13/Camera_super/tree/main/hass_config) | Thư mục cấu hình Home Assistant (bản 2026.4.1) dùng khi thử nghiệm, có cài sẵn custom component `xiaomi_miot` |
| [`hass-xiaomi-miot-master/`](https://github.com/StephenSouth13/Camera_super/tree/main/hass-xiaomi-miot-master) | Mã nguồn tích hợp [Xiaomi Miot Auto](https://github.com/al-one/hass-xiaomi-miot) (bên thứ ba, giấy phép riêng) cho Home Assistant |
| [`Xiaomi-cloud-tokens-extractor-master/`](https://github.com/StephenSouth13/Camera_super/tree/main/Xiaomi-cloud-tokens-extractor-master) và `token_extractor.exe` | Công cụ bên thứ ba [Xiaomi Cloud Tokens Extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor), dùng khi thêm camera vào Home Assistant |
| [`p/`](https://github.com/StephenSouth13/Camera_super/tree/main/p) | Ảnh chụp màn hình quá trình cài đặt |
| [`LICENSE`](https://github.com/StephenSouth13/Camera_super/blob/main/LICENSE) | Giấy phép MIT cho phần mã của dự án |

---

## Cách nhận diện hoạt động

**Mã hoá khuôn mặt (`encode_faces.py`).** Mỗi ảnh mẫu được resize về 128×128 rồi trải phẳng thành vector điểm ảnh chuẩn hoá. Không dùng mô hình embedding.

**Nhận diện (`main.py`).**

1. Nạp `encodings.pickle`. Nếu chưa có file, chương trình báo cần chạy `encode_faces.py` trước rồi thoát.
2. Mở luồng RTSP bằng `cv2.VideoCapture`. Khi mất kết nối, chờ 2 giây rồi mở lại.
3. Phát hiện khuôn mặt bằng `mediapipe` Face Detection (`model_selection=1`, `min_detection_confidence=0.5`).
4. Cắt vùng mặt, resize 128×128, tính khoảng cách Euclid tới mọi vector mẫu. Khoảng cách nhỏ nhất dưới **18** thì gán tên tương ứng, còn lại là `Unknown`.
5. Mỗi người chỉ được ghi một lần trong mỗi giờ: danh sách đã điểm danh được xoá khi sang giờ mới.
6. Bấm **ESC** để thoát.

Bản ghi gửi lên Supabase (bảng `attendance`):

| Cột | Giá trị |
|---|---|
| `user_id` | Tên thư mục trong `dataset/` |
| `status` | `checked_in` |
| `check_in_time` | Thời điểm ISO 8601 trên máy chạy |
| `method` | `AI_CAMERA_XIAOMI_2K` |

> **Giới hạn.** So khớp trên điểm ảnh thô rất nhạy với ánh sáng, góc mặt và khoảng cách tới camera. Ngưỡng 18 được chỉnh tay cho bộ ảnh hiện có. Muốn dùng thật nên thay bằng embedding khuôn mặt (ví dụ thư viện `face_recognition` hoặc model ArcFace), cần nhiều ảnh mẫu cho mỗi người và cơ chế chống giả mạo bằng ảnh chụp.

---

## Cài đặt và chạy

Yêu cầu: Python 3.9–3.12, camera có luồng RTSP trong cùng mạng LAN, một project Supabase có bảng `attendance` với các cột ở trên.

```bash
pip install opencv-python numpy mediapipe==0.10.14 supabase
```

`main.py` dùng API cũ `mediapipe.python.solutions`. Các bản MediaPipe mới có thể đã bỏ module này, nên README ghim bản 0.10.14.

**1. Chuẩn bị ảnh mẫu**

```
dataset/
└── <ten_nguoi>/
    ├── 1.jpg
    └── 2.jpg
```

Nên dùng ảnh chụp chính diện, chỉ có một khuôn mặt, ánh sáng gần giống nơi đặt camera.

**2. Mã hoá**

```bash
python encode_faces.py
```

**3. Cấu hình kết nối.** Phần đầu `main.py` khai báo URL Supabase, API key và địa chỉ RTSP. Hãy điền giá trị của bạn ngay trên máy chạy. Không commit mật khẩu camera, key hay token lên repo; tốt nhất đọc chúng từ biến môi trường hoặc file cấu hình cục bộ đã được `.gitignore`.

**4. Chạy**

```bash
python main.py
```

Cửa sổ *Cham cong AI - Camera Super* hiện khung nhận diện và khoảng cách so khớp. Terminal in thông báo mỗi lần điểm danh thành công.

---

## Đưa camera Xiaomi vào Home Assistant

Trong dự án này, camera được thêm vào Home Assistant qua tích hợp `xiaomi_miot` (thư mục `hass_config/custom_components/xiaomi_miot`). `main.py` đọc luồng RTSP trực tiếp theo địa chỉ IP của camera trong LAN. Hướng dẫn cài đặt và cấu hình chi tiết nằm ở README gốc của [hass-xiaomi-miot](https://github.com/al-one/hass-xiaomi-miot) và [Xiaomi Cloud Tokens Extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor).

---

## Giấy phép

- Mã của dự án (`encode_faces.py`, `main.py`): MIT, xem [`LICENSE`](https://github.com/StephenSouth13/Camera_super/blob/main/LICENSE).
- `hass-xiaomi-miot-master/` và `Xiaomi-cloud-tokens-extractor-master/` giữ nguyên giấy phép gốc của tác giả trong từng thư mục.
