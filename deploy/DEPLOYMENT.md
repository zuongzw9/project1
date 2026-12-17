# 🚀 Hướng Dẫn Triển Khai Thực Tế Dự Án (Production Deployment Guide)

Tài liệu này hướng dẫn chi tiết cách đưa toàn bộ hệ thống **SNH48 OSINT & Fan Hub Portal** lên mạng Internet hoạt động 24/7 với **chi phí 0 đồng**.

---

## 🏗 Kiến Trúc Triển Khai Thực Tế (Deployment Topology)

```
[Người dùng / Fan hâm mộ]
         │
         ├───► Giao diện Web (React / TypeScript) ──► Host trên VERCEL (Miễn phí, HTTPS)
         │
         └───► Backend API & Live Ripper ──► Host trên ORACLE CLOUD VPS (Always Free)
                 │
                 ├── MongoDB 6.0 (Chat Logs & Gift Analytics)
                 ├── Redis 7 (Message Broker & Pub/Sub)
                 ├── Celery Workers (Cào tin nhắn & FFmpeg thu stream .m3u8)
                 └── Discord Sentinel Bot (Gửi thông báo mật 24/7)
```

---

## 1. Triển Khai Giao Diện Frontend Lên Vercel (Miễn Phí)

1. Đẩy mã nguồn dự án lên GitHub của bạn:
   ```bash
   git add .
   git commit -m "feat: complete snh48 osint fanhub portal"
   git push origin main
   ```
2. Truy cập [Vercel.com](https://vercel.com) và đăng nhập bằng tài khoản GitHub.
3. Bấm **"Add New Project"** $\rightarrow$ Chọn repository `snh48-osint-fanhub`.
4. Cấu hình cài đặt:
   - **Framework Preset:** `Vite`
   - **Root Directory:** Chọn `frontend`
   - **Environment Variables:**
     - `VITE_SUPABASE_URL`: Điền URL dự án Supabase của bạn
     - `VITE_SUPABASE_ANON_KEY`: Điền Anon Key của Supabase
5. Bấm **"Deploy"**. Vercel sẽ tự động build và cấp phát tên miền miễn phí (VD: `https://snh48-fanhub.vercel.app`).

---

## 2. Triển Khai Backend & Cỗ Máy Cào Lên Oracle Cloud VPS (Always Free)

Oracle Cloud cung cấp gói **Ampere A1 (ARM64)** hoàn toàn miễn phí trọn đời với cấu hình cực khủng: **4 OCPU, 24GB RAM, 200GB ROM**.

### Bước 2.1: Khởi tạo Máy Chủ Ảo (Instance)
1. Đăng nhập trang quản trị Oracle Cloud.
2. Vào **Compute** $\rightarrow$ **Instances** $\rightarrow$ **Create Instance**.
3. **Image:** Chọn `Ubuntu 22.04 LTS` hoặc `Ubuntu 24.04 LTS`.
4. **Shape:** Chọn `Ampere VM.Standard.A1.Flex` (Kéo thanh CPU lên 4 OCPUs, 24 GB RAM, gắn cờ *Always Free Eligible*).
5. **SSH Keys:** Tải file private key `.key` về máy tính (bảo mật kỹ file này).
6. **Boot Volume:** Đặt dung lượng 200 GB. Bấm **Create**.

### Bước 2.2: Mở Cổng Mạng (Security List & Iptables)
1. Trên giao diện Oracle: Vào **Virtual Cloud Networks (VCN)** $\rightarrow$ **Default Security List** $\rightarrow$ **Add Ingress Rules**:
   - `Port 80` (HTTP)
   - `Port 443` (HTTPS)
   - `Port 8000` (FastAPI)
2. Kết nối SSH vào VPS từ máy tính của bạn:
   ```bash
   ssh -i "path/to/your-key.key" ubuntu@<IP_PUBLIC_ORACLE>
   ```

### Bước 2.3: Chạy Script Khởi Tạo Tự Động
Trên Terminal VPS, chạy lệnh:
```bash
# Clone repo
git clone https://github.com/your-username/snh48-osint-fanhub.git
cd snh48-osint-fanhub

# Cấp quyền và chạy script cấu hình
chmod +x deploy/oracle_setup.sh
./deploy/oracle_setup.sh
```

### Bước 2.4: Khởi Động Toàn Bộ Cỗ Máy Bằng Docker Compose
```bash
# Tạo file .env và điền các API Key cần thiết
cp .env.example .env
nano .env

# Bật công tắc hệ thống
docker-compose up -d --build

# Kiểm tra trạng thái các container
docker-compose ps
```
Toàn bộ cụm FastAPI, Celery Worker, MongoDB, Redis và Discord Bot sẽ hoạt động liên tục 24/7.

---

## 3. Phương Án Dự Phòng: Cloudflare Tunnels (Dùng Laptop Cá Nhân Làm Server)

Nếu bạn chưa đăng ký được thẻ ngân hàng cho Oracle Cloud, bạn có thể chạy toàn bộ Backend trên chính chiếc máy tính cá nhân của mình và dùng Cloudflare Tunnels để bạn bè bên ngoài truy cập được:

1. Chạy Docker Compose trên máy tính:
   ```bash
   docker-compose up -d
   ```
2. Cài đặt và mở đường hầm Cloudflare:
   - Tải [Cloudflared cho Windows](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/).
   - Chạy lệnh:
     ```bash
     cloudflared tunnel --url http://localhost:8000
     ```
3. Cloudflare sẽ cấp cho bạn một đường link HTTPS công khai (VD: `https://my-api-tunnel.trycloudflare.com`). Bạn dán link này vào biến môi trường của Frontend trên Vercel là xong!
