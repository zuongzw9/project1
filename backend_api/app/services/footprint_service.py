import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)

class FootprintService:
    """
    OSINT Footprint Tracker Service.
    Monitors idol cross-room visits, tracks daily itineraries, and filters access for VIP users.
    """
    def __init__(self, mongo_db: Optional[AsyncIOMotorDatabase] = None):
        self.mongo_db = mongo_db

    async def get_all_footprints(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Master footprint log for Admin Dashboard.
        """
        if self.mongo_db is None:
            return []
        cursor = self.mongo_db.member_footprints.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)

    async def get_vip_footprints(
        self,
        pushed_member_ids: List[int],
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Filters footprints so VIP fans only see movements involving their pushed idols.
        Matches if visitor_id is pushed OR room_owner_id is pushed.
        """
        if self.mongo_db is None or not pushed_member_ids:
            return []

        # Convert to strings and ints to handle both representations
        ids_set = set(pushed_member_ids)
        str_ids = [str(i) for i in ids_set]
        int_ids = [int(i) for i in ids_set]

        query = {
            "$or": [
                {"visitor_id": {"$in": int_ids}},
                {"room_owner_id": {"$in": str_ids + int_ids}}
            ]
        }
        cursor = self.mongo_db.member_footprints.find(query, {"_id": 0}).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)

    async def get_daily_digest(self, member_id: int) -> Dict[str, Any]:
        """
        Returns a 24-hour summary of visits:
        - Rooms this idol visited (Outgoing)
        - Idols who visited this idol's room (Incoming)
        """
        if self.mongo_db is None:
            return {"member_id": member_id, "outgoing_visits": [], "incoming_visits": []}

        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        start_of_day_ms = now_ms - (86400 * 1000)

        # 1. Outgoing (Idol visited other rooms)
        outgoing_cursor = self.mongo_db.member_footprints.find(
            {
                "visitor_id": member_id,
                "timestamp": {"$gte": start_of_day_ms}
            },
            {"_id": 0}
        ).sort("timestamp", -1)
        outgoing = await outgoing_cursor.to_list(length=100)

        # 2. Incoming (Other idols visited this idol's room)
        incoming_cursor = self.mongo_db.member_footprints.find(
            {
                "room_owner_id": str(member_id),
                "timestamp": {"$gte": start_of_day_ms}
            },
            {"_id": 0}
        ).sort("timestamp", -1)
        incoming = await incoming_cursor.to_list(length=100)

        return {
            "member_id": member_id,
            "period": "last_24h",
            "outgoing_count": len(outgoing),
            "outgoing_visits": outgoing,
            "incoming_count": len(incoming),
            "incoming_visits": incoming
        }

footprint_service = FootprintService()
