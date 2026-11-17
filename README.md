# 🌸 SNH48 OSINT & Fan Hub Portal - 48Portal

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Architecture](https://img.shields.io/badge/architecture-Polyglot_Microservices-orange)
![Tech Stack](https://img.shields.io/badge/stack-React_%7C_FastAPI_%7C_Supabase_%7C_MongoDB-success)

Một hệ thống **Dữ liệu Lớn (Big Data)** và **Tình báo Nguồn mở (OSINT)** cấp độ doanh nghiệp dành riêng cho Fandom hệ thống SNH48 Group (SNH48, GNZ48, CKG48, CGT48). 

Dự án không chỉ là một bách khoa toàn thư (Wiki) mà còn là một cỗ máy tự động thu thập, phân tích và quản trị dữ liệu khổng lồ từ ứng dụng Pocket48 theo thời gian thực.

## 🚀 Tính năng cốt lõi (Features)

### 1. Thu thập Tốc độ cao (Data Ingestion)
- **Real-time Live Ripper:** Tự động bắt luồng `.m3u8` và dùng FFmpeg thu video ngay khi idol phát sóng. Khắc phục triệt để tình trạng idol "xóa live sau khi tắt".
- **Massive Chat & Gift Logging:** Hứng hàng vạn tin nhắn chat, sự kiện túi phòng và dữ liệu tặng quà (Đùi gà) mỗi ngày với tốc độ cao bằng **MongoDB**.
- **Auto-Triage & RLS Auth:** Hệ thống (Celery) tự check lại VOD sau 30 phút. Tự động gán nhãn `admin_only` cho các live bị xóa và khóa bằng **Supabase Row Level Security (RLS)**.

### 2. Tình báo Fandom (OSINT & Analytics)
- **Footprint Tracker (Dấu chân):** Quét event hệ thống để theo dõi lịch sử "la cà" chéo túi phòng của các thành viên.
- **Cross-room Mention Radar:** Sử dụng Từ điển Biệt danh (Alias Dictionary) để phát cảnh báo khi idol nhà bạn được nhắc đến ở phòng khác.
- **Concurrent Viewers (CCV) Analytics:** Đếm lượng người xem theo từng phút, định danh user và vẽ biểu đồ tương tác thời gian thực.
- **Health Context Tracker:** Quét từ khóa trong chat để tự động cảnh báo tình trạng sức khỏe của thành viên.

### 3. Trải nghiệm Cao cấp (Premium UX & AI)
- **Danmaku Player VIP:** Trình phát video VOD đồng bộ timestamp với log chat. Hỗ trợ hiển thị bản dịch tiếng Việt tự động (bằng AI) chạy dưới dạng đạn mạc (tùy chọn bật/tắt cho VIP).
- **Auto-Highlight:** Thuật toán phát hiện "đỉnh chat/đỉnh donate" để tự cắt clip 30s VOD tự động.
- **Discord Bot Alert:** Bắn thông báo mật 24/7 về server Discord khi có biến (live bị xóa, có footprint mới).

## 🛠 Tech Stack (Công nghệ)

Hệ thống được thiết kế theo kiến trúc **Polyglot Persistence** (Đa cơ sở dữ liệu) để tối ưu hóa hiệu năng:

*   **Frontend:** React, TypeScript, Tailwind CSS, Vite, Zustand.
*   **Backend & API:** Python FastAPI (REST & WebSockets).
*   **Crawler & Background Jobs:** Python (aiohttp), Celery, Redis.
*   **Databases:** 
    *   **MongoDB:** NoSQL Database siêu tốc hứng luồng log sự kiện, chat, footprint.
    *   **Supabase (PostgreSQL):** Quản lý User (Google OAuth), Phân quyền VIP (RLS), Quản lý quan hệ Wiki Idol và Storage lưu VOD mp4.
*   **AI & Media Process:** FFmpeg (Video encoding), Whisper (Speech-to-text), Helsinki-NLP (Machine Translation).
*   **Infrastructure:** Docker & Docker Compose.

## ⚙️ Cài đặt & Khởi chạy (Getting Started)

### Yêu cầu hệ thống (Prerequisites)
- [Docker & Docker Compose](https://docs.docker.com/get-docker/)
- [Node.js](https://nodejs.org/) (v18+)
- [Python](https://www.python.org/) (3.10+)
- CLI của [Supabase](https://supabase.com/docs/guides/cli) (để chạy local database)

### Các bước cài đặt (Installation)

**Bước 1: Clone repository**
```bash
git clone [https://github.com/your-username/snh48-osint-fanhub.git](https://github.com/your-username/snh48-osint-fanhub.git)
cd snh48-osint-fanhub
```
**Bước 2: Cấu hình biến môi trường**
Copy file .env.example thành .env và điền các thông tin cần thiết:
```
cp .env.example .env
```
(Điền Token Pocket48, Supabase URL, Anon Key, Discord Bot Token, v.v...)
**Bước 3: Khởi động Database Supabase (Local)**
```
cd supabase
supabase start
```
# Hệ thống sẽ tự động chạy các file SQL migration và seed dữ liệu mẫu
cd ..
**Bước 4: Khởi động toàn bộ Backend, Crawler & MongoDB bằng Docker**
```
docker-compose up -d --build
```
**Bước 5: Khởi động Frontend React
cd frontend**
```
npm install
npm run dev
```
ruy cập trang web tại: http://localhost:5173
### 🛡 Bảo mật & Phân quyền (Security & Access Control)
Dự án áp dụng mô hình bảo mật nghiêm ngặt:

### Xác thực: Tích hợp Supabase Auth (Google OAuth). Tự động tạo bản ghi tại public.profiles qua Database Trigger.

### RLS (Row Level Security): Mọi API truy vấn video bị ẩn hoặc dữ liệu Fan Analytics đều bị chặn ở tầng CSDL nếu cột is_vip của user là false. Admin (bạn) có quyền set VIP cho user thông qua Dashboard.

### 📝 Giấy phép (License)
Dự án được phân phối dưới giấy phép MIT License. Các dữ liệu thu thập thuộc về nền tảng Pocket48 và Star48, chỉ sử dụng với mục đích nghiên cứu phi thương mại.