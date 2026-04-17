# Telegram Real-time Data Extraction Engine (Hybrid: Genlogin + Telethon)

## 📖 Giới thiệu Dự án (Project Overview)
Đây là phiên bản **Hybrid (Cao cấp)** của công cụ crawl dữ liệu Telegram. Hệ thống kết hợp giữa **Genlogin** (giả lập hành vi người dùng thực qua Antidetect Browser) và **Telethon** (giao thức MTProto API hiệu năng cao) để mang lại khả năng thu thập dữ liệu an toàn nhất, tránh bị Telegram quét Bot.

Hệ thống cho phép:
*   Mở trình duyệt Genlogin sạch, có vân tay trình duyệt riêng biệt.
*   Tự động truy cập Group qua giao diện Web để duy trì hiện diện người dùng.
*   Crawl dữ liệu realtime (Username, Tin nhắn) và lưu vào file CSV.

## 🛠 Công nghệ sử dụng (Technologies Used)
*   **Genlogin API**: Quản lý và khởi chạy Profile ẩn danh.
*   **DrissionPage**: Điều khiển trình duyệt Genlogin kết nối qua cổng Debugger.
*   **Telethon**: Tương tác trực tiếp với MTProto API để lấy dữ liệu realtime.
*   **python-dotenv**: Quản lý cấu hình API và Genlogin.

## 📂 Cấu trúc thư mục (Project Structure)
```text
/
├── .env                  # File cấu hình (Genlogin User/Pass, Telegram API ID/Hash)
├── main.py               # Script xử lý chính (Hybrid Logic)
├── log_viewer.py         # Công cụ đọc log chuyên sâu (Xem lỗi, xem realtime)
├── app.log               # File lưu trữ toàn bộ lịch sử chạy tool và lỗi (Tự tạo)
├── requirements.txt      # Danh sách thư viện
├── scraped_users.csv     # Dữ liệu đầu ra realtime
└── README.md             # Tài liệu này
```

## 🛠 Chẩn đoán & Sửa lỗi (Debugging)
Hệ thống đã được tích hợp cơ chế Logging chuyên nghiệp. Nếu gặp lỗi, bạn có thể sử dụng công cụ sau để kiểm tra:

1.  **Xem trực tiếp qua file**: Mở file `app.log` để xem chi tiết các thông báo lỗi.
2.  **Sử dụng Log Viewer**: Chạy script `log_viewer.py` để có giao diện trực quan hơn:
    ```bash
    python log_viewer.py
    ```
    *   **Option 1**: Xem lại toàn bộ lịch sử.
    *   **Option 2**: Lọc nhanh các lỗi (`ERROR`, `CRITICAL`).
    *   **Option 3**: Theo dõi log theo thời gian thực khi tool đang chạy.

## ⚙️ Luồng xử lý (Hybrid Workflow)
1.  **Xác thực Genlogin**: Đăng nhập API Genlogin để lấy Access Token.
2.  **Mở Profile**: Khởi chạy Profile Genlogin chỉ định và lấy địa chỉ cổng Debug.
3.  **UI Automation**: Dùng DrissionPage điều khiển trình duyệt truy cập Group Telegram để mô phỏng người dùng thật.
4.  **Real-time Crawling**: Telethon chạy song song, lắng nghe mọi tin nhắn mới và lưu Username/Thông tin vào CSV.

## 🚀 Hướng dẫn Cài đặt & Sử dụng

### 1. Yêu cầu hệ thống
*   **Python 3.8+**.
*   Phần mềm **Genlogin** đang mở trên máy.
*   **API_ID** & **API_HASH** từ [my.telegram.org](https://my.telegram.org/auth).

### 2. Cài đặt
```bash
pip install -r requirements.txt
```

### 3. Cấu hình .env
```ini
# Genlogin
GENLOGIN_USERNAME=your_email@gmail.com
GENLOGIN_PASSWORD=your_password
GENLOGIN_PROFILE_ID=3221288

# Telegram
TELEGRAM_API_ID=123456
TELEGRAM_API_HASH=your_api_hash_here
TELEGRAM_GROUP_USERNAME=beyondercryptochat
```

### 4. Khởi chạy
```bash
python main.py
```

## ⚠️ Lưu ý bảo mật
Sự kết hợp với Genlogin giúp bảo vệ tài khoản của bạn bằng cách tạo ra các tương tác trên giao diện người dùng thực tế, giúp tài khoản của bạn có độ tin cậy (Trust) cao hơn trong mắt Telegram so với các tool chỉ chạy API thuần túy.

---
*Phát triển bởi [Gemini CLI Engine] - Giải pháp dữ liệu Telegram an toàn.*