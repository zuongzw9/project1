import json
import logging
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timezone
import redis.asyncio as aioredis
from motor.motor_asyncio import AsyncIOMotorDatabase
from crawler_engine.core.pocket_client import Pocket48Client

logger = logging.getLogger(__name__)

class AutoTriageService:
    """
    Auto-Triage Workflow:
    Monitors ended live streams. After a delay (e.g. 30 minutes), checks whether
    the idol deleted the VOD on Pocket48.
    - If kept -> visibility = 'public' (accessible to everyone).
    - If deleted -> visibility = 'admin_only' (locked by Supabase RLS; triggers confidential alerts).
    """
    def __init__(
        self,
        client: Optional[Pocket48Client] = None,
        mongo_db: Optional[AsyncIOMotorDatabase] = None,
        redis_client: Optional[aioredis.Redis] = None
    ):
        self.client = client or Pocket48Client()
        self.mongo_db = mongo_db
        self.redis = redis_client

    async def check_vod_status(self, live_id: str, mock_is_deleted: Optional[bool] = None) -> bool:
        """
        Queries Pocket48 API to check if VOD is still accessible.
        Returns True if deleted, False if still public.
        """
        if mock_is_deleted is not None:
            return mock_is_deleted

        if self.client.mock_mode:
            # By default in mock mode, simulate live deleted for demonstration
            return True

        # In real mode, check /live/api/v1/live/getLiveOne
        try:
            data = await self.client._post("/live/api/v1/live/getLiveOne", {"liveId": live_id})
            if data.get("status") == 200:
                vod_info = data.get("content", {})
                play_stream = vod_info.get("playStreamPath", "")
                return not bool(play_stream)
            return True
        except Exception as e:
            logger.warning(f"Error checking VOD on Pocket48: {e}")
            return False

    async def triage_live(
        self,
        live_id: str,
        member_id: int,
        member_name: str,
        delay_seconds: int = 0,
        mock_is_deleted: Optional[bool] = None
    ) -> Dict[str, Any]:
        """
        Runs triage evaluation for an ended live stream.
        """
        if delay_seconds > 0:
            logger.info(f"⏳ Scheduling 30-minute auto-triage for live: {live_id} (delaying {delay_seconds}s)")
            await asyncio.sleep(delay_seconds)

        is_deleted = await self.check_vod_status(live_id, mock_is_deleted=mock_is_deleted)
        visibility = "admin_only" if is_deleted else "public"

        triage_result = {
            "live_id": live_id,
            "member_id": member_id,
            "member_name": member_name,
            "is_deleted_on_pocket": is_deleted,
            "visibility": visibility,
            "triaged_at": datetime.now(timezone.utc).isoformat()
        }

        # Update MongoDB if available
        if self.mongo_db is not None:
            await self.mongo_db.live_streams.update_one(
                {"live_id": live_id},
                {"$set": triage_result},
                upsert=True
            )

        # If deleted, emit confidential event to Redis Pub/Sub for Discord Bot & VIP
        if is_deleted and self.redis is not None:
            event_payload = {
                "event": "STREAM_DELETED",
                "live_id": live_id,
                "member_id": member_id,
                "member_name": member_name,
                "visibility": "admin_only",
                "alert_msg": f"🚨 [LIVE ĐÃ BỊ XÓA] Idol {member_name} vừa xóa VOD sau khi live! File đã được lưu an toàn tại kho Admin.",
                "timestamp": int(datetime.now(timezone.utc).timestamp() * 1000)
            }
            await self.redis.publish("pocket:stream_deleted", json.dumps(event_payload))
            logger.info(f"🚨 Triage complete: Live {live_id} was deleted on Pocket! Gated to admin_only.")

        return triage_result

auto_triage = AutoTriageService()
