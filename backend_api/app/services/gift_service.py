import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)

class GiftAnalyticsService:
    """
    Service for calculating Gift & Donation metrics (Đùi gà, gifts, coins)
    using MongoDB Aggregation Pipelines.
    """
    def __init__(self, mongo_db: Optional[AsyncIOMotorDatabase] = None):
        self.mongo_db = mongo_db

    async def get_live_gift_summary(self, room_id: str) -> Dict[str, Any]:
        """
        Calculates total chicken legs, gift coins, and top donors for a room/live stream.
        """
        if self.mongo_db is None:
            return {"room_id": room_id, "total_chicken_legs": 0, "total_value": 0, "top_donors": []}

        pipeline = [
            {"$match": {"room_id": room_id}},
            {
                "$group": {
                    "_id": None,
                    "total_chicken_legs": {
                        "$sum": {
                            "$cond": [
                                {"$in": ["$gift_name", ["Đùi gà", "鸡腿", "chicken_leg"]]},
                                "$gift_num",
                                0
                            ]
                        }
                    },
                    "total_value": {"$sum": "$gift_value"},
                    "total_gifts_count": {"$sum": "$gift_num"}
                }
            }
        ]

        summary_cursor = self.mongo_db.gift_logs.aggregate(pipeline)
        summary_res = await summary_cursor.to_list(length=1)

        total_chicken_legs = 0
        total_value = 0
        total_gifts_count = 0
        if summary_res:
            total_chicken_legs = summary_res[0].get("total_chicken_legs", 0)
            total_value = summary_res[0].get("total_value", 0)
            total_gifts_count = summary_res[0].get("total_gifts_count", 0)

        # Top 5 Donors
        top_donors_pipeline = [
            {"$match": {"room_id": room_id}},
            {
                "$group": {
                    "_id": "$sender_id",
                    "sender_name": {"$first": "$sender_name"},
                    "sender_avatar": {"$first": "$sender_avatar"},
                    "total_donated_value": {"$sum": "$gift_value"},
                    "total_chicken_legs": {
                        "$sum": {
                            "$cond": [
                                {"$in": ["$gift_name", ["Đùi gà", "鸡腿", "chicken_leg"]]},
                                "$gift_num",
                                0
                            ]
                        }
                    }
                }
            },
            {"$sort": {"total_donated_value": -1}},
            {"$limit": 5}
        ]

        donors_cursor = self.mongo_db.gift_logs.aggregate(top_donors_pipeline)
        top_donors = await donors_cursor.to_list(length=5)

        return {
            "room_id": room_id,
            "total_chicken_legs": total_chicken_legs,
            "total_value": total_value,
            "total_gifts_count": total_gifts_count,
            "top_donors": top_donors
        }

    async def get_top_donors_leaderboard(
        self,
        owner_id: Optional[str] = None,
        days: int = 30,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Ranks top donors (Phú bà/Phú ông) across an idol's history or all rooms.
        """
        if self.mongo_db is None:
            return []

        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        start_time_ms = now_ms - (days * 86400 * 1000)

        match_stage: Dict[str, Any] = {"timestamp": {"$gte": start_time_ms}}
        if owner_id:
            match_stage["owner_id"] = str(owner_id)

        pipeline = [
            {"$match": match_stage},
            {
                "$group": {
                    "_id": "$sender_id",
                    "sender_name": {"$first": "$sender_name"},
                    "sender_avatar": {"$first": "$sender_avatar"},
                    "total_coins": {"$sum": "$gift_value"},
                    "total_chicken_legs": {
                        "$sum": {
                            "$cond": [
                                {"$in": ["$gift_name", ["Đùi gà", "鸡腿", "chicken_leg"]]},
                                "$gift_num",
                                0
                            ]
                        }
                    },
                    "gift_events_count": {"$sum": 1}
                }
            },
            {"$sort": {"total_coins": -1}},
            {"$limit": limit}
        ]

        cursor = self.mongo_db.gift_logs.aggregate(pipeline)
        return await cursor.to_list(length=limit)

gift_service = GiftAnalyticsService()
