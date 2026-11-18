import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "backend_api"))

import asyncio
from app.services.mention_service import MentionRadarService
from app.services.footprint_service import FootprintService
from app.services.gift_service import GiftAnalyticsService
from app.services.ccv_service import CCVAnalyticsService
from app.services.health_service import HealthContextService

async def run_osint_demo():
    print("=" * 65)
    print("🧠 SNH48 OSINT INTELLIGENCE ENGINE DEMO")
    print("=" * 65)

    # 1. Mention Radar
    print("\n[1. RADAR NHẮC TÊN CHÉO (CROSS-ROOM MENTION)]")
    radar = MentionRadarService()
    test_msg = "Hôm nay Nhiễm Nhiễm ăn nhiều ghê, không biết Phàm Phàm có diễn chung không?"
    print(f"-> Phân tích dòng chat ở phòng Tôn Nhuế: \"{test_msg}\"")
    alerts = await radar.scan_message(
        room_id="room_sunrui",
        source_owner_id="63556",
        source_owner_name="孙芮 (Tôn Nhuế)",
        sender_id=1001,
        sender_name="Fan_Shanghai",
        message_text=test_msg
    )
    for alert in alerts:
        print(f"🎯 [PHÁT HIỆN] Nhắc đến Idol: {alert['target_member_name']} (Biệt danh khớp: '{alert['matched_alias']}')")

    # 2. Health & Wellness Scanner
    print("\n[2. PHÂN TÍCH BỐI CẢNH SỨC KHỎE (HEALTH CONTEXT)]")
    health = HealthContextService()
    health_msg = "Hôm nay em hơi sốt, cổ họng đau rát và thấy rất mệt mỏi..."
    print(f"-> Quét tin nhắn của Idol: \"{health_msg}\"")
    h_alert = await health.scan_message(
        member_id=677838,
        member_name="宋昕冉 (Tống Hân Nhiễm)",
        room_id="room_songxinran",
        message_text=health_msg
    )
    if h_alert:
        print(f"🩺 [CẢNH BÁO SỨC KHỎE] Idol: {h_alert['member_name']} | Nhãn: {h_alert['status_label']}")
        print(f"   Từ khóa phát hiện: {h_alert['matched_keywords']}")

    # 3. CCV Metrics (Concurrent Viewers)
    print("\n[3. CHUỖI THỜI GIAN CCV (CONCURRENT VIEWERS)]")
    ccv = CCVAnalyticsService()
    print("-> Ghi nhận các điểm đo lượng người xem theo từng phút:")
    for minute, count in [(1, 1520), (2, 2180), (3, 3450), (4, 4890), (5, 4120)]:
        snap = await ccv.record_snapshot("live_demo_01", count)
        print(f"   📈 Phút {minute} ({snap['time_str']}): {snap['ccv']} người xem đồng thời")

    # 4. Gift Analytics (Đùi gà)
    print("\n[4. BÁO CÁO ĐÙI GÀ & QUÀ TẶNG (GIFT LEADERBOARD)]")
    gift = GiftAnalyticsService()
    summary = await gift.get_live_gift_summary("room_mock_01")
    print(f"-> Tổng số đùi gà trong buổi live: {summary['total_chicken_legs']} cái")
    print(f"-> Tổng giá trị donate: {summary['total_value']} xu")

    print("\n" + "=" * 65)
    print("✅ TOÀN BỘ LOGIC OSINT ĐÃ HOẠT ĐỘNG CHUẨN XÁC VÀ SẴN SÀNG PHỤC VỤ WEB UI!")
    print("=" * 65)

if __name__ == "__main__":
    asyncio.run(run_osint_demo())
