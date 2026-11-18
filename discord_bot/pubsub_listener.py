import os
import asyncio
import json
import logging
from pathlib import Path
from dotenv import load_dotenv
import redis.asyncio as aioredis

# Load root .env
root_dir = Path(__file__).resolve().parent.parent
load_dotenv(root_dir / ".env")

logger = logging.getLogger("DiscordPubSub")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", None)

CHANNELS = [
    "pocket:stream_deleted",
    "pocket:footprint",
    "pocket:mention_alert",
    "pocket:health_alert",
    "pocket:live_start"
]

def format_terminal_alert(channel: str, data: dict):
    """
    Pretty-prints alert payload to terminal when Discord Bot credentials are not yet supplied.
    """
    if channel == "pocket:stream_deleted":
        print(f"\n🚨 [DISCORD VIP ALERT - LIVE BỊ XÓA]")
        print(f"   Idol: {data.get('member_name')} | Live ID: {data.get('live_id')}")
        print(f"   Trạng thái: Đã chuyển sang 'admin_only' (Khóa RLS)")
    elif channel == "pocket:footprint":
        print(f"\n👣 [DISCORD ALERT - DẤU CHÂN IDOL]")
        print(f"   {data.get('visitor_name')} vừa ghé thăm phòng của {data.get('room_owner_id')}")
    elif channel == "pocket:mention_alert":
        print(f"\n🎯 [DISCORD ALERT - RADAR NHẮC TÊN]")
        print(f"   Biệt danh: {data.get('matched_alias')} | Phòng: {data.get('source_owner_name')}")
    elif channel == "pocket:health_alert":
        print(f"\n🩺 [DISCORD ALERT - CẢNH BÁO SỨC KHỎE]")
        print(f"   Idol: {data.get('member_name')} | Nhãn: {data.get('status_label')}")
    elif channel == "pocket:live_start":
        print(f"\n🎥 [DISCORD ALERT - IDOL PHÁT SÓNG]")
        print(f"   {data.get('member_name')} đang live! Stream: {data.get('stream_url')}")

async def listen_redis_events(callback=None):
    """
    Subscribes to all intelligence Redis channels and forwards to callback or logger.
    """
    logger.info(f"Connecting to Redis {REDIS_HOST}:{REDIS_PORT}...")
    try:
        r = aioredis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            password=REDIS_PASSWORD,
            decode_responses=True
        )
        pubsub = r.pubsub()
        await pubsub.subscribe(*CHANNELS)
        logger.info(f"Subscribed to {len(CHANNELS)} OSINT Redis channels: {', '.join(CHANNELS)}")

        async for message in pubsub.listen():
            if message["type"] == "message":
                channel = message["channel"]
                try:
                    payload = json.loads(message["data"])
                except Exception:
                    payload = {"raw": message["data"]}

                format_terminal_alert(channel, payload)

                if callback:
                    await callback(channel, payload)
    except Exception as e:
        logger.warning(f"Redis connection offline ({e}). Running in standalone listener mode.")

if __name__ == "__main__":
    asyncio.run(listen_redis_events())
