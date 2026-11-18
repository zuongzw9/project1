import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import asyncio
from crawler_engine.workers.live_ripper import live_ripper
from crawler_engine.workers.auto_triage import auto_triage
from crawler_engine.ai_pipeline.translator import ai_translator
from crawler_engine.scripts.auto_highlight import auto_highlighter
from discord_bot.bot import create_stream_deleted_embed

async def run_phase5_demo():
    print("=" * 70)
    print("🚀 SNH48 OSINT PHASE 5: VŨ KHÍ HẠNG NẶNG & TỰ ĐỘNG HÓA AI")
    print("=" * 70)

    # 1. Real-time Live Ripper
    print("\n[1. LIVE STREAM RIPPER - FFmpeg BẮT LUỒNG .m3u8]")
    m3u8_url = "https://alcdn.hls.48.cn/live/mock_stream_songxinran.m3u8"
    rip_res = live_ripper.start_ripping(
        live_id="live_demo_999",
        stream_url=m3u8_url,
        member_name="SongXinran",
        mock_mode=True
    )
    print(f"🎬 Khởi chạy FFmpeg thu luồng: {rip_res['output_path']}")
    print(f"   Trạng thái: {rip_res['status']} | Không cần đợi idol live xong, video lưu từng giây!")

    # 2. AI Translation Pipeline
    print("\n[2. AI TRANSLATION - DỊCH TÚI PHÒNG CHUYÊN NGỮ FANDOM]")
    raw_texts = [
        "冉冉晚上好呀！今天的公演舞台太棒了！",
        "送了 66 个鸡腿！辛苦了早点休息哦",
        "隔壁三哥也下播了来看你啦"
    ]
    for text in raw_texts:
        vi_trans = ai_translator.translate(text, sender_name="FanSNH")
        print(f"  🇨🇳 [Gốc]: {text}")
        print(f"  🇻🇳 [Dịch]: {vi_trans}\n")

    # 3. Auto-Highlight Clip Cutter
    print("[3. AUTO-HIGHLIGHT - TỰ ĐỘNG PHÁT HIỆN ĐỈNH CHAT & CẮT CLIP 30S]")
    sample_buckets = [
        {"time_sec": 60, "chat_count": 8, "gift_count": 0},
        {"time_sec": 120, "chat_count": 12, "gift_count": 1},
        {"time_sec": 180, "chat_count": 85, "gift_count": 25}, # Bùng nổ chat & donate
        {"time_sec": 240, "chat_count": 14, "gift_count": 2},
    ]
    spikes = auto_highlighter.detect_spikes(sample_buckets)
    print(f"-> Quét vận tốc tương tác: Phát hiện {len(spikes)} mốc bão chat!")
    if spikes:
        sp = spikes[0]
        clip_res = auto_highlighter.cut_clip("mock_vod.mp4", start_sec=sp["start_sec"], duration_sec=30, mock_mode=True)
        print(f"   ✂️ Tự động gọi FFmpeg cắt đoạn 30s tại mốc {sp['start_sec']}s (Vận tốc: {sp['peak_velocity']} tương tác/phút)")
        print(f"   📁 File clip xuất ra: {clip_res['output_path']}")

    # 4. Auto-Triage (30m delayed check)
    print("\n[4. AUTO-TRIAGE 30 PHÚT - TỰ ĐỘNG KIỂM TRA LIVE BỊ XÓA]")
    triage_res = await auto_triage.triage_live(
        live_id="live_demo_999",
        member_id=677838,
        member_name="宋昕冉 (Tống Hân Nhiễm)",
        delay_seconds=0,
        mock_is_deleted=True
    )
    print(f"🔍 Kiểm tra VOD trên Pocket48: Live đã bị idol xóa!")
    print(f"   🔒 Gán cờ bảo mật: {triage_res['visibility']} (Khóa bằng Supabase RLS)")

    # 5. Discord Bot Alert
    print("\n[5. DISCORD BOT ALERT - THÔNG BÁO MẬT 24/7]")
    embed = create_stream_deleted_embed({
        "member_name": "宋昕冉 (Tống Hân Nhiễm)",
        "live_id": "live_demo_999"
    })
    print(f"🤖 Bot Discord đã chuẩn bị Embed thông báo mật:")
    print(f"   Tiêu đề: {embed.title}")
    print(f"   Nội dung: {embed.description}")
    print(f"   Trạng thái bảo mật: Khóa RLS cho Admin & VIP")

    print("\n" + "=" * 70)
    print("✅ TOÀN BỘ VŨ KHÍ HẠNG NẶNG GIAI ĐOẠN 5 ĐÃ HOÀN TẤT & SẴN SÀNG TRIỂN KHAI!")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(run_phase5_demo())
