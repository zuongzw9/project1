import os
import asyncio
import json
import redis.asyncio as redis
from dotenv import load_dotenv

load_dotenv()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
CHANNELS = ["stream_deleted", "idol_footprint", "health_alert"]

async def listen_events():
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    pubsub = r.pubsub()
    await pubsub.subscribe(*CHANNELS)
    print(f"Subscribed to Redis channels: {', '.join(CHANNELS)}")

    async for message in pubsub.listen():
        if message["type"] == "message":
            channel = message["channel"]
            data = message["data"]
            print(f"[{channel}] Received alert: {data}")
            # Logic: Send webhook or forward to Discord channel

if __name__ == "__main__":
    asyncio.run(listen_events())

