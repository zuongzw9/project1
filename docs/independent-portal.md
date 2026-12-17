# Kiến trúc 48Portal độc lập

Đối chiếu mã nguồn Yaya 3.8.0 do người dùng cung cấp với project1. Bản desktop có nhiều nguồn dữ liệu riêng. Việc Yaya hiển thị phòng trên Windows chưa chứng minh Cloud có quyền truy cập tương đương.

| Nghiệp vụ | Thành phần quan sát trong Yaya | Quyết định cho project1 |
|---|---|---|
| Thông tin thành viên và cập nhật phần mềm | member-data-service, app-update-service dùng data.gnz.hk | Không phụ thuộc máy chủ cập nhật của Yaya |
| Danh sách và chi tiết live | pocket-service, live-read-request dùng Pocket48 | Dùng bộ đọc riêng phía máy chủ. Chỉ xác nhận live khi nguồn trả dữ liệu hợp lệ |
| Tin nhắn phòng và thông báo | member-room-service, member-room-transport, room-notification-service dùng QChat | Cần quyền đọc sự kiện phòng riêng. Tách bộ xử lý khỏi kết nối |
| Bình luận và số người trực tuyến | danmaku-service dùng dịch vụ chatroom | Không suy ra lượt xem tích lũy từ số người trong phòng |
| Lưu và tra cứu | message-export-service, message-index-service, IPC Electron | Chỉ giữ bộ đọc JSONL tùy chọn trong trình duyệt |
| Quà tặng | gift-pricing, member-room-gift-service | Chỉ tính giao dịch thực, không quy đổi số phản hồi thành số quà |

Mã mới tự viết. Không đưa mã GPL của Yaya, tệp người dùng hoặc phiên đăng nhập vào bản phát hành. Không chạy CLI đăng nhập cũ của crawler trong cấu hình portal. Giữ dữ liệu riêng tư ngoài API công khai. Một tiến trình FastAPI chạy lịch cập nhật, MongoDB lưu dữ liệu, React hiển thị kết quả. Discord và Supabase là tùy chọn.

Các mốc kiểm tra gồm kiểm thử Python với MongoDB, dựng giao diện qua Docker, xác nhận giao diện đọc được hai tệp mẫu cục bộ và kiểm tra trạng thái nguồn riêng với trạng thái máy chủ.

## Kiểm tra nguồn danh sách live

Cả đường dẫn getOpenLiveList cũ và getLiveList mà Yaya 3.8 dùng đều trả HTTP 403 cho yêu cầu không đăng nhập từ Cloud. Chưa xác định nguyên nhân. Phiên bản mới thử getLiveList một lần khi khởi động. Nếu nhận HTTP 401 hoặc 403, bộ đọc giữ kết quả cũ, đánh dấu blocked và dừng đến khi khởi động lại sau khi giải quyết quyền truy cập. Không lấy thông tin đăng nhập từ Yaya.
