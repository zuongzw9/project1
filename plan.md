# 📋 SNH48 OSINT & Fan Hub Portal - Kế Hoạch Triển Khai (Plan.md)

Tài liệu này tổng hợp chi tiết lộ trình 6 giai đoạn phát triển, tiêu chuẩn nghiệm thu từng giai đoạn (DoD) và kịch bản kiểm thử (Testing Strategy) cho siêu dự án **SNH48 OSINT & Fan Hub Portal**.

---

## 🏗 Kiến Trúc Tổng Quan (Architecture Overview)

Hệ thống được thiết kế theo kiến trúc **Polyglot Persistence** kết hợp **Microservices**:
* **Frontend:** React + TypeScript + Tailwind CSS + Vite + Zustand.
* **Backend API:** Python FastAPI (RESTful & WebSockets) xử lý nghiệp vụ OSINT & phân tích.
* **Crawler & Worker:** Python (Async HTTP) + Celery + Redis làm Message Broker.
* **Databases:**
  * **MongoDB:** Hứng và lưu trữ log chat, sự kiện tặng quà (đùi gà), footprint, chuỗi thời gian CCV.
  * **Supabase (PostgreSQL):** Quản lý User (Google OAuth), Phân quyền VIP/Admin qua RLS, Wiki Quan hệ Idol, Bucket Storage lưu VOD MP4.
* **AI & Media:** FFmpeg (Live stream ripper), Whisper (STT) & Helsinki-NLP (Dịch thuật Trung - Việt).
* **Alert Bot:** Discord Bot (`discord.py`) thông báo mật qua Redis Pub/Sub.

---

## 🎯 Chi Tiết 6 Giai Đoạn Phát Triển (Detailed Implementation Phases)

### 📌 Giai đoạn 1: Khởi tạo Nền tảng & Cấu hình Hạ tầng (Foundation & Infrastructure)
* **Mục tiêu:** Thiết lập môi trường phát triển cục bộ và trên mây; thông suốt kết nối tới MongoDB, Supabase và Redis.
* **Nhiệm vụ cần thực hiện:**
  - [ ] Điền file `.env` từ `.env.example` với đầy đủ credentials (MongoDB, Supabase, Redis).
  - [ ] Khởi chạy dịch vụ Docker cục bộ bằng `docker-compose up -d mongodb redis`.
  - [ ] Chạy file SQL migration `supabase/migrations/00001_initial_schema.sql` (bảng `profiles`, `wiki_groups`, `wiki_teams`, `wiki_members`, `alias_dictionary`, `live_streams` và RLS policies).
  - [ ] Chạy dữ liệu mẫu `supabase/seed.sql`.
  - [ ] Kiểm tra kết nối từ FastAPI (`backend_api/main.py`) đến MongoDB (`motor`) và Supabase.
* **Nghiệm thu (DoD):**
  - Endpoint `http://localhost:8000/health` trả về trạng thái `ok` và xác nhận kết nối thành công tới cả 2 cơ sở dữ liệu.
* **Cách test:**
  ```bash
  # 1. Khởi động database
  docker-compose up -d mongodb redis
  # 2. Chạy test kiểm tra kết nối
  cd backend_api
  python main.py
  # 3. Mở trình duyệt kiểm tra: http://localhost:8000/health
  ```

---

### 📌 Giai đoạn 2: Trái Tim Cào Dữ Liệu (Crawler Engine & Ingestion)
* **Mục tiêu:** Xây dựng cỗ máy giao tiếp Pocket48 API, chống ban token `pa`, cào tin nhắn và sự kiện túi phòng vào MongoDB.
* **Nhiệm vụ cần thực hiện:**
  - [ ] `crawler_engine/core/session_manager.py`: Quản lý token xác thực `pa`, lưu trữ và tự động làm mới qua Redis cache, hỗ trợ xoay vòng IP qua proxy.
  - [ ] `crawler_engine/core/pocket_client.py`: Reverse-engineered client gọi API Pocket48 (đăng nhập, lấy danh sách phòng, lấy lịch sử chat).
  - [ ] `crawler_engine/workers/chat_worker.py`: Lắng nghe/polling chatroom của các thành viên, phân tách message text, event tặng quà (đùi gà) và sự kiện `ROOM_ENTER`.
  - [ ] `crawler_engine/workers/live_detector.py`: Quét trạng thái `is_live == True` của thành viên để kích hoạt bộ phận thu video.
  - [ ] Ghi trực tiếp dữ liệu vào MongoDB collections: `chat_logs`, `gift_logs`, `member_footprints`.
* **Nghiệm thu (DoD):**
  - Mở MongoDB (hoặc qua MongoDB Compass), thấy tin nhắn mới trong phòng chat của idol mục tiêu đổ về liên tục theo thời gian thực mà không bị chặn token.
* **Cách test:**
  ```bash
  # Chạy thử nghiệm worker cào 1 phòng chat chỉ định
  cd crawler_engine
  python -m workers.chat_worker --room-id <TEST_ROOM_ID>
  # Kiểm tra số lượng document ghi nhận trong MongoDB:
  # db.chat_logs.countDocuments() > 0
  ```

---

### 📌 Giai đoạn 3: Não Bộ Phân Tích & Tình Báo OSINT (Backend API & Intelligence)
* **Mục tiêu:** Chuyển hóa dữ liệu thô từ MongoDB thành thông tin phân tích giá trị cao; thiết lập các radar tình báo.
* **Nhiệm vụ cần thực hiện:**
  - [ ] **Cross-room Mention Radar:** Dùng `alias_dictionary` để phát hiện phòng idol B đang nhắc tên idol A; bắn thông báo qua Redis Pub/Sub.
  - [ ] **Footprint Tracker:** Bắt sự kiện idol ghé thăm túi phòng khác (`ROOM_ENTER`); tổng hợp nhật ký "la cà" trong ngày.
  - [ ] **Concurrent Viewers (CCV):** Gom nhóm số người xem theo từng phút vào `ccv_metrics` và ghi nhận danh tính khán giả ("Audience Log").
  - [ ] **Health Context Tracker:** Quét từ khóa sức khỏe (ốm, đau, sốt, mệt...) để gắn cờ cảnh báo `[Cảnh báo Sức khỏe]`.
  - [ ] **Cronjob Tổng hợp Đùi gà (Gift Aggregation):** Tính tổng đùi gà theo live, tuần, tháng và đồng bộ bảng xếp hạng "Top Phú bà/Phú ông" sang Supabase.
  - [ ] **RESTful Endpoints trên FastAPI:** Viết API cung cấp dữ liệu cho Frontend (phân quyền VIP chặt chẽ).
* **Nghiệm thu (DoD):**
  - Thử nghiệm chèn một tin nhắn có chứa biệt danh idol vào phòng khác $\rightarrow$ Radar bắt tín hiệu và đẩy event Redis trong chưa đầy 1 giây.
  - Endpoint tính toán đùi gà trả kết quả nhanh chóng (< 150ms).
* **Cách test:**
  ```bash
  # Chạy test suite cho các logic phân tích OSINT
  pytest backend_api/tests/test_mention_radar.py
  pytest backend_api/tests/test_gift_aggregation.py
  ```

---

### 📌 Giai đoạn 4: Mặt Tiền Trải Nghiệm & Phân Quyền VIP (Frontend Portal & Auth)
* **Mục tiêu:** Xây dựng giao diện React hoàn chỉnh, đăng nhập Google qua Supabase Auth, Danmaku Player với toggle dịch thuật, và Dashboard phân quyền.
* **Nhiệm vụ cần thực hiện:**
  - [ ] **Google OAuth & Profile Sync:** Tích hợp nút "Đăng nhập Google"; tự động kích hoạt trigger tạo profile trên Supabase.
  - [ ] **Idol Wiki & Sơ đồ quan hệ:** Hiển thị danh sách idol, thông tin chi tiết, lịch công diễn, và sơ đồ liên kết giữa các thành viên.
  - [ ] **Danmaku Video Player VIP:** Trình phát video đồng bộ timestamp với tin nhắn chat. Thiết kế công tắc Toggle:
    - User thường: Chỉ xem chat tiếng Trung gốc.
    - User VIP/Admin: Được bật bản dịch tiếng Việt chạy dạng đạn mạc.
  - [ ] **Cá nhân hóa Dashboard (Push Filter):** Cho phép user chọn idol yêu thích; chỉ nhận thông báo và luồng tin tức liên quan đến các idol đó.
  - [ ] **Admin Dashboard:** Danh sách live bị xóa (gán nhãn `admin_only`), cấp quyền VIP cho các tài khoản người dùng khác.
* **Nghiệm thu (DoD):**
  - Người dùng thường đăng nhập không thể thấy hoặc mở các live bị xóa và không bật được phụ đề dịch VIP (được bảo vệ tuyệt đối từ tầng RLS).
  - Trình phát Danmaku hiển thị chữ chạy mượt mà ở 60fps.
* **Cách test:**
  ```bash
  cd frontend
  npm install
  npm run dev
  # Mở trình duyệt tại http://localhost:5173
  # 1. Đăng nhập Google
  # 2. Thử nghiệm cấp quyền VIP trên Supabase và kiểm tra quyền truy cập Danmaku/Live bị ẩn
  ```

---

### 📌 Giai đoạn 5: Vũ Khí Hạng Nặng & Tự Động Hóa AI (Heavy Duty & Automation)
* **Mục tiêu:** Xử lý các tác vụ nặng: thu trực tiếp luồng `.m3u8` qua FFmpeg, tự động phân loại live sau 30 phút, AI dịch thuật, tự cắt highlight và Discord Bot.
* **Nhiệm vụ cần thực hiện:**
  - [ ] **Real-time Stream Ripper:** Khi `is_live == True`, Celery gọi ngay FFmpeg tải luồng m3u8 ghép thành `.mp4` (chống mất video khi idol tắt live xóa ngay).
  - [ ] **Auto-Triage Workflow (Delayed Task 30 Phút):** Hẹn giờ kiểm tra lại VOD sau 30 phút kể từ lúc tắt live; nếu video biến mất $\rightarrow$ chuyển trạng thái thành `admin_only`.
  - [ ] **AI Translation Pipeline:** Tích hợp mô hình dịch `Helsinki-NLP/opus-mt-zh-vi` (chỉ dịch nội dung chat, giữ nguyên tên người).
  - [ ] **Auto-Highlight Clip Cutter:** Phát hiện các mốc thời gian có bùng nổ chat hoặc bão đùi gà $\rightarrow$ FFmpeg tự cắt clip 30 giây quanh mốc đó.
  - [ ] **Discord Bot Báo Cáo Mật (`discord.py`):** Lắng nghe Redis Pub/Sub và gửi thông báo giàu hình ảnh (Embed) vào kênh bí mật `#vip-intel` khi có live bị xóa hoặc dấu chân mới.
* **Nghiệm thu (DoD):**
  - Giả lập một buổi live bị xóa ngay sau khi kết thúc: Hệ thống vẫn lưu trọn vẹn file `.mp4`, tự động khóa quyền truy cập chỉ cho Admin/VIP sau 30 phút.
  - Bot Discord nổ thông báo trong vòng 2 giây khi có sự kiện hot.
* **Cách test:**
  ```bash
  # Chạy thử bot Discord
  cd discord_bot
  python bot.py
  # Chạy thử listener bắt sự kiện Redis
  python pubsub_listener.py
  # Bắn thử một event giả lập vào Redis: PUBLISH stream_deleted '{"title": "Live bí mật", "member": "宋昕冉"}'
  ```

---

### 📌 Giai đoạn 6: Đóng Gói, Tối Ưu & Triển Khai (Deployment & Production)
* **Mục tiêu:** Đưa toàn bộ hệ sinh thái lên mạng Internet hoạt động 24/7 với chi phí 0đ.
* **Nhiệm vụ cần thực hiện:**
  - [ ] Triển khai Frontend React lên **Vercel** (Miễn phí, tự động deploy qua GitHub).
  - [ ] Triển khai Backend, Crawler, Redis lên **Oracle Cloud VPS Always Free** (4 CPU, 24GB RAM, 200GB ROM) bằng `docker-compose up -d --build`.
    *(Phương án dự phòng: Sử dụng Cloudflare Tunnels để chạy từ máy tính cá nhân trong giai đoạn test đầu).*
  - [ ] Cấu hình dọn dẹp ổ đĩa (Retention Policy) cho các file video tạm để tránh đầy bộ nhớ.
  - [ ] Cấu hình CI/CD qua GitHub Actions để tự động kiểm thử mỗi khi push code.
* **Nghiệm thu (DoD):**
  - Website truy cập mượt mà qua tên miền công khai.
  - Cỗ máy cào dữ liệu và Discord Bot duy trì trạng thái online 24/7 với mức tiêu hao tài nguyên an toàn (< 6GB RAM).

---

## 📅 Bảng Theo Dõi Tiến Độ Thực Hiện (Checklist)

| Giai đoạn | Nội dung chính | Trạng thái | Ghi chú |
| :--- | :--- | :---: | :--- |
| **Giai đoạn 1** | Khởi tạo Khung Thư mục, Cấu hình DB Supabase, Mongo, Redis | 🟢 Hoàn thành | Backend & Frontend setup hoàn tất, test pass |
| **Giai đoạn 2** | Pocket48 Session, API Client & MongoDB Chat Ingestion | 🟢 Hoàn thành | SessionManager, PocketClient, ChatWorker & LiveDetector hoàn tất (7/7 test pass) |
| **Giai đoạn 3** | Logic OSINT (Mention Radar, Footprint, CCV, Đùi gà) | 🟢 Hoàn thành | MentionRadar, FootprintService, CCV, GiftAnalytics, HealthContext & REST APIs (20/20 test pass) |
| **Giai đoạn 4** | React Frontend, Google Auth, Danmaku Player & RLS VIP | 🟢 Hoàn thành | DanmakuPlayer (Toggle dịch VIP), Idol Wiki, Oshi Filter, FanAnalytics & Admin Vault (0 lỗi TS) |
| **Giai đoạn 5** | FFmpeg Ripper, Auto-Triage 30m, AI Dịch & Discord Bot | 🟢 Hoàn thành | LiveRipper, AutoTriage, AITranslator, AutoHighlight & Discord Bot 24/7 (31/31 test pass) |
| **Giai đoạn 6** | Deploy Vercel + Oracle Cloud VPS / Cloudflare Tunnels | 🟢 Hoàn thành | Docker Compose chuẩn hóa, Vercel SPA config, Oracle Setup script & CI/CD pipeline |

