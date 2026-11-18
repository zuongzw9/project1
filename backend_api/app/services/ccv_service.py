import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)

class CCVAnalyticsService:
    """
    Tracks Concurrent Viewers (CCV) per minute for live streams
    and logs attendee identities (Audience Log).
    """
    def __init__(self, mongo_db: Optional[AsyncIOMotorDatabase] = None):
        self.mongo_db = mongo_db

    async def record_snapshot(
        self,
        live_id: str,
        ccv_count: int,
        timestamp: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Records a 1-minute CCV data point.
        """
        now_dt = datetime.now(timezone.utc)
        ts = timestamp or int(now_dt.timestamp() * 1000)

        doc = {
            "live_id": live_id,
            "ccv": ccv_count,
            "timestamp": ts,
            "time_str": now_dt.strftime("%H:%M"),
            "created_at": now_dt.isoformat()
        }

        if self.mongo_db is not None:
            await self.mongo_db.ccv_metrics.insert_one(doc)

        return doc

    async def get_ccv_timeline(self, live_id: str) -> List[Dict[str, Any]]:
        """
        Retrieves chronological CCV timeline for line chart plotting.
        """
        if self.mongo_db is None:
            return []

        cursor = self.mongo_db.ccv_metrics.find(
            {"live_id": live_id},
            {"_id": 0}
        ).sort("timestamp", 1)
        return await cursor.to_list(length=1000)

    async def record_audience_entry(
        self,
        live_id: str,
        user_id: int,
        nickname: str,
        avatar: str = "",
        timestamp: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Logs a viewer attending the live stream.
        """
        ts = timestamp or int(datetime.now(timezone.utc).timestamp() * 1000)
        doc = {
            "live_id": live_id,
            "user_id": user_id,
            "nickname": nickname,
            "avatar": avatar,
            "joined_at": ts
        }

        if self.mongo_db is not None:
            await self.mongo_db.audience_logs.update_one(
                {"live_id": live_id, "user_id": user_id},
                {"$setOnInsert": doc},
                upsert=True
            )
        return doc

    async def get_audience_log(self, live_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Retrieves list of attendees for a live stream.
        """
        if self.mongo_db is None:
            return []

        cursor = self.mongo_db.audience_logs.find(
            {"live_id": live_id},
            {"_id": 0}
        ).sort("joined_at", -1).limit(limit)
        return await cursor.to_list(length=limit)

ccv_service = CCVAnalyticsService()
