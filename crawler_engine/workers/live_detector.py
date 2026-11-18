import asyncio
import json
import logging
from typing import Set, Dict, Any, Optional
from datetime import datetime, timezone
import redis.asyncio as aioredis
from crawler_engine.core.pocket_client import Pocket48Client

logger = logging.getLogger(__name__)

class LiveDetector:
    """
    Monitors live broadcast states from Pocket48.
    Detects when an idol starts broadcasting and extracts the .m3u8 stream URL.
    """
    def __init__(
        self,
        client: Optional[Pocket48Client] = None,
        redis_client: Optional[aioredis.Redis] = None
    ):
        self.client = client or Pocket48Client()
        self.redis = redis_client
        self.active_lives: Set[str] = set()

    async def check_open_lives(self) -> Dict[str, Any]:
        """
        Checks current live streams and triggers events for newly started / ended lives.
        """
        live_list = await self.client.get_open_live_list()
        current_live_ids: Set[str] = set()
        newly_started = []

        for live in live_list:
            live_id = str(live.get("liveId", ""))
            current_live_ids.add(live_id)

            if live_id not in self.active_lives:
                # New live detected!
                self.active_lives.add(live_id)
                stream_url = live.get("streamPath", "")
                user_info = live.get("userInfo", {})
                member_name = user_info.get("nickname", "Unknown")
                member_id = user_info.get("userId")

                event_data = {
                    "event": "LIVE_STARTED",
                    "live_id": live_id,
                    "title": live.get("title", ""),
                    "member_id": member_id,
                    "member_name": member_name,
                    "stream_url": stream_url,
                    "cover_url": live.get("coverPath", ""),
                    "detected_at": datetime.now(timezone.utc).isoformat()
                }
                newly_started.append(event_data)
                logger.info(f"🚨 Idol {member_name} is LIVE! Stream URL: {stream_url}")

                if self.redis is not None:
                    await self.redis.publish("pocket:live_start", json.dumps(event_data))

        # Check ended lives
        ended_live_ids = self.active_lives - current_live_ids
        for ended_id in ended_live_ids:
            self.active_lives.remove(ended_id)
            end_event = {
                "event": "LIVE_ENDED",
                "live_id": ended_id,
                "ended_at": datetime.now(timezone.utc).isoformat()
            }
            logger.info(f"Live {ended_id} has ended.")
            if self.redis is not None:
                await self.redis.publish("pocket:live_end", json.dumps(end_event))

        return {
            "active_count": len(self.active_lives),
            "new_lives": newly_started,
            "ended_count": len(ended_live_ids)
        }
