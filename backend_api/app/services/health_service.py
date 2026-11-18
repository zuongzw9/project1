import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import redis.asyncio as aioredis
from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)

# Sensitive health keyword dictionary
HEALTH_KEYWORDS = [
    # Chinese
    "生病", "感冒", "发烧", "发热", "胃痛", "胃疼", "胃溃疡", "喉咙痛", "咽炎",
    "咳嗽", "输液", "打吊针", "去医院", "好累", "头晕", "头痛", "恶心",
    "大姨妈", "例假", "经期", "肚子疼", "生理期", "过敏", "休养",
    # Vietnamese
    "ốm", "bị ốm", "sốt", "đau dạ dày", "đau bao tử", "đau họng", "viêm họng",
    "ho nhiều", "truyền dịch", "vào viện", "đi viện", "mệt mỏi", "chóng mặt",
    "đau đầu", "buồn nôn", "đau bụng kinh", "đến kỳ", "dị ứng", "kiệt sức"
]

class HealthContextService:
    """
    Scans chat logs for health & wellness concerns,
    tagging members with health alerts without invading privacy.
    """
    def __init__(
        self,
        mongo_db: Optional[AsyncIOMotorDatabase] = None,
        redis_client: Optional[aioredis.Redis] = None
    ):
        self.mongo_db = mongo_db
        self.redis = redis_client
        self.keywords = HEALTH_KEYWORDS

    async def scan_message(
        self,
        member_id: int,
        member_name: str,
        room_id: str,
        message_text: str,
        timestamp: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Scans an idol's message for wellness and fatigue indicators.
        """
        if not message_text:
            return None

        matched_keywords = [kw for kw in self.keywords if kw.lower() in message_text.lower()]
        if not matched_keywords:
            return None

        now_dt = datetime.now(timezone.utc)
        ts = timestamp or int(now_dt.timestamp() * 1000)

        alert_doc = {
            "member_id": member_id,
            "member_name": member_name,
            "room_id": room_id,
            "matched_keywords": matched_keywords,
            "sample_snippet": message_text[:100],
            "status_label": "Cần nghỉ ngơi",
            "timestamp": ts,
            "created_at": now_dt.isoformat()
        }

        if self.mongo_db is not None:
            await self.mongo_db.health_alerts.insert_one(alert_doc)

        if self.redis is not None:
            await self.redis.publish("pocket:health_alert", json.dumps(alert_doc))

        logger.info(f"🩺 [HEALTH ALERT] Idol {member_name} triggered wellness notice: {matched_keywords}")
        return alert_doc

    async def get_recent_alerts(
        self,
        member_id: Optional[int] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Retrieves recent health alerts.
        """
        if self.mongo_db is None:
            return []

        query = {}
        if member_id:
            query["member_id"] = member_id

        cursor = self.mongo_db.health_alerts.find(query, {"_id": 0}).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)

health_service = HealthContextService()
