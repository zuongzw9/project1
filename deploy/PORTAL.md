# Theo dõi livestream Pocket48 trên VPS

Dùng máy Linux có Docker Engine và Compose v2, CPU hỗ trợ AVX cho MongoDB 7.
Từ thư mục gốc của bản mã đã cập nhật, chạy

```sh
docker compose --env-file /dev/null -f deploy/portal.yml up -d --build --wait
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/api/v1/live
```

Dùng một tiến trình portal duy nhất. Không cần chạy crawler cũ. Máy chủ cần được phép gửi HTTPS đến pocketapi.48.cn. Nếu API thay đổi hay yêu cầu quyền truy cập, kiểm tra tài liệu và quyền của nhà cung cấp. Không coi HTTP 200 của portal là bằng chứng nguồn Pocket48 hoạt động. Kiểm tra trường error bằng null, updated mới và items là danh sách. Danh sách rỗng hợp lệ. Bộ thu thập đọc 30 giây/lần, khi lỗi tăng dần tới 5 phút. Giao diện đọc MongoDB qua API mỗi 15 giây. Lịch sử hiển thị 50 mục gần nhất, không lưu video.

Cổng 8080 chỉ mở trên máy chủ. Trên máy cá nhân chạy
`ssh -N -L 8080:127.0.0.1:8080 user@vps` với tài khoản và địa chỉ VPS của bạn.
Mở http://127.0.0.1:8080 trên máy cá nhân. Nếu cần chia sẻ, cấu hình HTTPS và kiểm soát truy cập ở reverse proxy, chỉ chuyển tiếp /, /assets/ và /api/v1/live. Không công khai MongoDB, Redis hay các API nội bộ.

Tùy chọn Discord dùng webhook. Đặt LIVE_DISCORD_WEBHOOK trong tệp riêng ngoài Git có quyền 600 và thay /dev/null bằng đường dẫn đó. Chỉ bật khi muốn gửi thông báo vào kênh. Sau lần đồng bộ đầu tiên, hệ thống thông báo khi có ID mới so với lần thành công trước. Có thể thông báo lại nếu buổi phát biến mất rồi xuất hiện lại. Không tự gửi lại khi Discord lỗi.

Kiểm tra và khởi động lại

```sh
docker compose --env-file /dev/null -f deploy/portal.yml ps
docker compose --env-file /dev/null -f deploy/portal.yml logs --tail 50 portal
docker compose --env-file /dev/null -f deploy/portal.yml restart portal
```

Dùng lại lệnh up sau khi cập nhật mã. Docker tự khởi động lại dịch vụ khi daemon chạy trừ khi đã dừng thủ công. Sao lưu volume MongoDB trước khi nâng cấp. Không dùng down -v nếu muốn giữ lịch sử. Không đưa tệp .env có sẵn trong repo lên VPS. Chỉ cần deploy/portal*, backend_api/app, backend_api/main.py, backend_api/requirements.txt, frontend/src, index.html và cấu hình cùng manifest npm của frontend.

Đồng bộ Supabase là tùy chọn. Chạy supabase/migrations/00002_public_broadcasts.sql trong dự án của bạn, sau đó cấu hình LIVE_SUPABASE_SYNC=1, SUPABASE_URL và SUPABASE_SERVICE_ROLE_KEY trong tệp riêng của máy chủ như hướng dẫn Discord. Không đưa khóa dịch vụ vào frontend. Mỗi lần đọc thành công, các buổi đang phát được cập nhật theo ID. MongoDB vẫn là nguồn chính. Kiểm tra nhật ký nếu đồng bộ thất bại.

## Xem dữ liệu phòng cục bộ

Mở mục Tin nhắn, quà tặng và người xem trên trang chính. Chọn JSON theo cấu trúc dự án, tối đa 5 MB. Ví dụ minh họa bên dưới không phải dữ liệu Pocket48 thật.

```json
{
  "room_id": "room1",
  "live_id": "live1",
  "chat_logs": [{"room_id":"room1","msg_id":"a","timestamp":1700000000000,"text_original":"Xin chào"}],
  "gift_logs": [{"room_id":"room1","msg_id":"b","timestamp":1700000001000,"gift_name":"Hoa","gift_num":2}],
  "ccv_metrics": [{"live_id":"live1","timestamp":1700000002000,"ccv":12}]
}
```

Chỉ dùng dữ liệu được phép xử lý. Chọn các bản ghi cùng phòng và khoảng thời gian của buổi phát. Có thể bỏ nhóm chưa có dữ liệu. Dấu thời gian tính bằng mili giây Unix. Các tổng tính trên toàn tệp sau khi loại trùng theo mã tin trong từng nhóm và thời điểm đo người xem. Danh sách chỉ hiện 200 sự kiện mới nhất. Số người xem đồng thời không phải tổng lượt xem. Đóng dữ liệu hoặc tải lại trang để bỏ nội dung khỏi giao diện.

Nếu chỉ có ứng dụng trên điện thoại, mở Ghi nhận từ điện thoại, đặt tên phòng và buổi phát, chọn loại sự kiện rồi ghi nhận từng lần. Với quà, nhập số quà mới phát sinh. Với tổng lượt xem, nhập số hiển thị tại thời điểm đó (view_metrics, trường views). Tải JSON trước khi đóng trang. Tệp có thể chứa nội dung tin nhắn, hãy giữ riêng tư.

## Tin nhắn Yaya

Mở Kho tin nhắn Yaya và chọn một hoặc nhiều tệp JSONL phiên bản 1. Mỗi lần chọn tối đa 25 MB. Có thể chọn lại bản xuất mới để bổ sung tin theo cặp channelId và key. Nội dung không được gửi lên máy chủ. Tải lại trang sẽ xóa danh sách. LIVEPUSH là thông báo trong lịch sử. Phản hồi quà không cho biết giá trị giao dịch. Dùng bash deploy/yaya-offline.sh /tmp/Yaya-Reader.html để tạo bản đọc riêng sau khi cài các phụ thuộc frontend trên Linux.

## Dữ liệu phòng độc lập

API sự kiện riêng mặc định tắt. Tạo khóa mới bằng trình quản lý mật khẩu (ít nhất 32 ký tự ASCII ngẫu nhiên), lưu dưới tên PORTAL_EVENTS_KEY trong tệp cấu hình riêng có quyền 600 bên ngoài Git. Dùng --env-file trỏ đến tệp này thay cho /dev/null trong các lệnh Compose. Cấu hình LIVE_MONITOR=0 nếu không có quyền đọc danh sách live. Khi Pocket48 từ chối với HTTP 401 hoặc 403, lịch đọc dừng đến lần khởi động lại. Trạng thái container healthy không xác nhận Pocket48 hoạt động.

Đọc docs/independent-portal.md để cấu hình bên gửi được cấp phép. Dùng đường hầm SSH đã hướng dẫn, mở mục Theo dõi phòng và nhập mã phòng, mã buổi cùng khóa riêng. Khóa này dành cho một quản trị viên duy nhất, có quyền đọc và ghi mọi phòng. Không chia sẻ khóa và không mở API sự kiện ra Internet. Không có dữ liệu tự động nếu chưa kết nối bên gửi. Nút Đóng phòng xóa báo cáo khỏi màn hình, dữ liệu trong volume MongoDB vẫn được giữ.

Chạy python3 deploy/check_portal.py sau khi khởi động. Kiểm tra chỉ đọc, không gửi thông tin tài khoản.

## Xem trước trên Codex Cloud

Với Docker Compose từ 2.24.4, dùng thêm deploy/cloud.yml để phục vụ cổng 3000 trong Cloud có HTTP Preview riêng. Chỉ dùng tệp này trên Cloud vì nó mở cổng trên các giao diện mạng của máy. Trên VPS giữ cấu hình mặc định chỉ nghe tại loopback. Dùng URL mà Cloud cấp sau khi kiểm tra.

```sh
docker compose --env-file /dev/null -f deploy/portal.yml -f deploy/cloud.yml up -d --build --wait
PORTAL_PORT=3000 python3 deploy/check_portal.py
# Kiểm tra tùy chọn nếu đã có Playwright và Chromium
PORTAL_PORT=3000 python3 deploy/check_tabs.py
```

Chọn Kho tin nhắn để đọc JSONL trong trình duyệt. Chọn một phòng để cập nhật số liệu của phòng đó, sau đó chọn thẻ thống kê để lọc. Thẻ phản hồi quà bao gồm phản hồi văn bản và âm thanh. Chuyển mục vẫn giữ dữ liệu. Đóng kho hoặc tải lại trang để xóa dữ liệu khỏi giao diện.
