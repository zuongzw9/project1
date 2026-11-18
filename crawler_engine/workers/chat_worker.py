import asyncio
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import redis.asyncio as aioredis
from crawler_engine.core.pocket_client import Pocket48Client
from crawler_engine.core.session_manager import SessionManager

logger = logging.getLogger(__name__)

class ChatWorker:
    """
    Worker responsible for monitoring Pocket48 chatrooms, separating
    text messages, gift rewards ('đùi gà'), and member footprints into MongoDB.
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
        self._last_msg_timestamps: Dict[str, int] = {}

    async def process_raw_message(self, owner_id: str, room_id: str, raw_msg: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parses and classifies raw message into Chat, Gift, or Footprint.
        """
        msg_id = str(raw_msg.get("msgId", ""))
        msg_type = raw_msg.get("msgType", "TEXT")
        sender = raw_msg.get("senderInfo", {})
        sender_id = sender.get("userId")
        sender_name = sender.get("nickname", "Unknown")
        sender_avatar = sender.get("avatar", "")
        msg_time = raw_msg.get("msgTime", int(datetime.now(timezone.utc).timestamp() * 1000))

        # Parse body payload
        bodys_raw = raw_msg.get("bodys", "{}")
        try:
            bodys = json.loads(bodys_raw) if isinstance(bodys_raw, str) else bodys_raw
        except Exception:
            bodys = {"text": str(bodys_raw)}

        result = {
            "type": "UNKNOWN",
            "msg_id": msg_id,
            "room_id": room_id,
            "owner_id": owner_id,
            "timestamp": msg_time
        }

        # 1. Gift Rewards (e.g., Đùi gà, Diamond gifts)
        if msg_type in ["GIFT_REWARD", "PRESENT_NORMAL", "LIVE_GIFT"]:
            gift_doc = {
                "msg_id": msg_id,
                "room_id": room_id,
                "owner_id": owner_id,
                "sender_id": sender_id,
                "sender_name": sender_name,
                "sender_avatar": sender_avatar,
                "gift_name": bodys.get("giftName", "Đùi gà"),
                "gift_num": int(bodys.get("giftNum", 1)),
                "gift_value": int(bodys.get("giftValue", bodys.get("giftNum", 1))),
                "timestamp": msg_time,
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            if self.mongo_db is not None:
                await self.mongo_db.gift_logs.update_one(
                    {"msg_id": msg_id},
                    {"$setOnInsert": gift_doc},
                    upsert=True
                )
            if self.redis is not None:
                await self.redis.publish("pocket:gift", json.dumps(gift_doc))
            result["type"] = "GIFT"
            result["data"] = gift_doc
            return result

        # 2. Member Footprint (Idol visiting another idol's room)
        is_idol = sender.get("isIdol", False) or sender.get("roleId") == 1
        if msg_type == "ROOM_ENTER" or is_idol:
            footprint_doc = {
                "msg_id": msg_id,
                "visitor_id": sender_id,
                "visitor_name": sender_name,
                "visitor_avatar": sender_avatar,
                "visited_room_id": room_id,
                "room_owner_id": owner_id,
                "timestamp": msg_time,
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            if self.mongo_db is not None:
                await self.mongo_db.member_footprints.update_one(
                    {"msg_id": msg_id},
                    {"$setOnInsert": footprint_doc},
                    upsert=True
                )
            if self.redis is not None:
                await self.redis.publish("pocket:footprint", json.dumps(footprint_doc))
            result["type"] = "FOOTPRINT"
            result["data"] = footprint_doc
            return result

        # 3. Regular Text Chat
        text_content = bodys.get("text", "")
        chat_doc = {
            "msg_id": msg_id,
            "room_id": room_id,
            "owner_id": owner_id,
            "sender_id": sender_id,
            "sender_name": sender_name,
            "sender_avatar": sender_avatar,
            "message_type": msg_type,
            "text_original": text_content,
            "text_translated": None,
            "timestamp": msg_time,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        if self.mongo_db is not None:
            await self.mongo_db.chat_logs.update_one(
                {"msg_id": msg_id},
                {"$setOnInsert": chat_doc},
                upsert=True
            )
        if self.redis is not None:
            await self.redis.publish("pocket:chat", json.dumps(chat_doc))

        result["type"] = "CHAT"
        result["data"] = chat_doc
        return result

    async def poll_room(self, owner_id: str, room_id: str, limit: int = 30) -> int:
        """
        Polls new messages for a specific room and processes them.
        Returns count of processed messages.
        """
        last_time = self._last_msg_timestamps.get(room_id, 0)
        messages = await self.client.get_chatroom_messages(
            owner_id=owner_id,
            room_id=room_id,
            last_time=last_time,
            limit=limit
        )

        count = 0
        max_time = last_time
        for raw_msg in messages:
            msg_time = raw_msg.get("msgTime", 0)
            if msg_time > max_time:
                max_time = msg_time
            await self.process_raw_message(owner_id, room_id, raw_msg)
            count += 1

        self._last_msg_timestamps[room_id] = max_time
        return count
