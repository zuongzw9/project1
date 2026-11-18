import asyncio
from crawler_engine.core.pocket_client import Pocket48Client
from crawler_engine.workers.chat_worker import ChatWorker
from crawler_engine.workers.live_detector import LiveDetector

async def run_demo():
    print("=" * 65)
    print("🌸 DEMO CÀO DỮ LIỆU & BẮT TÍN HIỆU TỪ POCKET48 ENGINE")
    print("=" * 65)

    # Khởi tạo Client
    client = Pocket48Client(mock_mode=True)

    # 1. Kiểm tra Radar Live Stream
    print("\n[RADAR LIVE STREAM]")
    detector = LiveDetector(client=client)
    live_res = await detector.check_open_lives()
    for live in live_res["new_lives"]:
        print(f"🚨 Phát hiện Idol đang Live: {live['member_name']} (Mã ID: {live['member_id']})")
        print(f"   📌 Tiêu đề: {live['title']}")
        print(f"   🎥 Luồng Video .m3u8: {live['stream_url']}")
        print(f"   ⏰ Thời gian phát hiện: {live['detected_at']}")

    # 2. Kiểm tra Cào Chatroom & Phân loại dữ liệu
    print("\n[CÀO TIN NHẮN TÚI PHÒNG]")
    worker = ChatWorker(client=client)
    messages = await client.get_chatroom_messages(owner_id="677838", room_id="room_mock_01")
    print(f"-> Thu thập được {len(messages)} gói tin mới từ phòng chat. Đang phân loại:\n")

    for raw in messages:
        res = await worker.process_raw_message(owner_id="677838", room_id="room_mock_01", raw_msg=raw)
        m_type = res["type"]
        data = res["data"]

        if m_type == "CHAT":
            print(f"  💬 [TIN NHẮN CHAT] {data['sender_name']}: {data['text_original']}")
        elif m_type == "GIFT":
            print(f"  🍗 [TẶNG QUÀ - ĐÙI GÀ] {data['sender_name']} đã tặng {data['gift_num']} cái '{data['gift_name']}' ({data['gift_value']} xu)")
        elif m_type == "FOOTPRINT":
            print(f"  👣 [DẤU CHÂN IDOL] Thành viên {data['visitor_name']} (ID: {data['visitor_id']}) vừa ghé thăm phòng này!")

    print("\n" + "=" * 65)
    print("✅ TOÀN BỘ DỮ LIỆU ĐÃ ĐƯỢC BÓC TÁCH VÀ SẴN SÀNG NẠP VÀO MONGODB & REDIS!")
    print("=" * 65)

if __name__ == "__main__":
    asyncio.run(run_demo())
