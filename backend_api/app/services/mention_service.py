import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import redis.asyncio as aioredis
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.core.database import db_manager

logger = logging.getLogger(__name__)

# Default alias dictionary fallback for SNH48 Group
DEFAULT_ALIAS_DICTIONARY = [
    {"member_id": 677838, "name_cn": "宋昕冉", "aliases": ["Tống Hân Nhiễm", "Song Xinran", "RanRan", "Nhiễm Nhiễm", "冉冉"]},
    {"member_id": 63556, "name_cn": "孙芮", "aliases": ["Tôn Nhuế", "Sun Rui", "Tam Ca", "三哥", "JJ"]},
    {"member_id": 63557, "name_cn": "许佳琪", "aliases": ["Hứa Giai Kỳ", "Xu Jiaqi", "Kiki", "77", "Ki ca"]},
    {"member_id": 63558, "name_cn": "戴萌", "aliases": ["Đới Manh", "Dai Meng", "Diamond", "Đới Đới"]},
    {"member_id": 63559, "name_cn": "莫寒", "aliases": ["Mạc Hàn", "Mo Han", "momo", "Mạc ba"]},
    {"member_id": 63560, "name_cn": "张语格", "aliases": ["Trương Ngữ Cách", "Zhang Yuge", "Tako"]},
    {"member_id": 63561, "name_cn": "孔肖吟", "aliases": ["Khổng Tiêu Âm", "Kong Xiaoyin", "Bee", "Đại Ái"]},
    {"member_id": 63562, "name_cn": "钱蓓婷", "aliases": ["Tiền Bội Đình", "Qian Beiting", "Money", "Tiền Thiểu"]},
]

class MentionRadarService:
    """
    OSINT Cross-room Mention Radar.
    Detects when an idol is mentioned in another member's chatroom.
    """
    def __init__(
        self,
        mongo_db: Optional[AsyncIOMotorDatabase] = None,
        redis_client: Optional[aioredis.Redis] = None
    ):
        self.mongo_db = mongo_db
        self.redis = redis_client
        self._alias_dict = DEFAULT_ALIAS_DICTIONARY

    async def sync_aliases_from_supabase(self):
        """
        Attempts to load latest alias dictionary from Supabase table 'alias_dictionary'.
        """
        if db_manager.supabase_client:
            try:
                res = db_manager.supabase_client.table("alias_dictionary").select("member_id, alias").execute()
                if res.data:
                    # Group by member_id
                    grouped: Dict[int, List[str]] = {}
                    for row in res.data:
                        m_id = row["member_id"]
                        grouped.setdefault(m_id, []).append(row["alias"])
                    
                    new_dict = []
                    for m_id, aliases in grouped.items():
                        new_dict.append({"member_id": m_id, "name_cn": f"Member_{m_id}", "aliases": aliases})
                    self._alias_dict = new_dict
                    logger.info(f"Loaded {len(new_dict)} member aliases from Supabase.")
            except Exception as e:
                logger.warning(f"Could not load aliases from Supabase, using defaults: {e}")

    async def scan_message(
        self,
        room_id: str,
        source_owner_id: str,
        source_owner_name: str,
        sender_id: int,
        sender_name: str,
        message_text: str,
        timestamp: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Scans message content for cross-room mentions.
        Excludes mentions of the room owner themselves.
        """
        if not message_text:
            return []

        detected_mentions = []
        now_ts = timestamp or int(datetime.now(timezone.utc).timestamp() * 1000)

        for item in self._alias_dict:
            target_id = str(item["member_id"])
            # Ignore if the idol mentioned is the owner of this room
            if target_id == str(source_owner_id):
                continue

            for alias in item["aliases"]:
                if alias.lower() in message_text.lower():
                    alert_doc = {
                        "target_member_id": item["member_id"],
                        "target_member_name": item["name_cn"],
                        "matched_alias": alias,
                        "source_room_id": room_id,
                        "source_owner_id": source_owner_id,
                        "source_owner_name": source_owner_name,
                        "sender_id": sender_id,
                        "sender_name": sender_name,
                        "message_text": message_text,
                        "timestamp": now_ts,
                        "created_at": datetime.now(timezone.utc).isoformat()
                    }
                    detected_mentions.append(alert_doc)

                    # Save to MongoDB
                    if self.mongo_db is not None:
                        await self.mongo_db.mention_alerts.insert_one(alert_doc)

                    # Publish real-time event to Redis
                    if self.redis is not None:
                        await self.redis.publish("pocket:mention_alert", json.dumps(alert_doc))

                    logger.info(f"🎯 [MENTION RADAR] '{alias}' ({item['name_cn']}) was mentioned in room {source_owner_name} by {sender_name}")
                    break  # Found match for this idol, move to next idol

        return detected_mentions

    async def get_recent_mentions(
        self,
        target_member_id: Optional[int] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Retrieves recent cross-room mention alerts from MongoDB.
        """
        if self.mongo_db is None:
            return []

        query = {}
        if target_member_id:
            query["target_member_id"] = target_member_id

        cursor = self.mongo_db.mention_alerts.find(query, {"_id": 0}).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)

mention_radar = MentionRadarService()
