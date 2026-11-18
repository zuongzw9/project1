import logging
import httpx
from typing import Optional, Dict, Any, List
from crawler_engine.core.session_manager import SessionManager

logger = logging.getLogger(__name__)

class Pocket48Client:
    """
    Async client for Pocket48 mobile private API endpoints.
    Handles authentication, live streaming status, and chatroom messages.
    """
    def __init__(
        self,
        session_manager: Optional[SessionManager] = None,
        base_url: str = "https://pocketapi.48.cn",
        timeout: float = 10.0,
        mock_mode: bool = False
    ):
        self.session_manager = session_manager or SessionManager()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.mock_mode = mock_mode

    async def _post(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes authenticated POST request to Pocket48 API.
        """
        if self.mock_mode:
            return self._get_mock_response(endpoint, payload)

        token = await self.session_manager.get_token()
        headers = self.session_manager.get_headers(token)
        url = f"{self.base_url}{endpoint}"
        proxy = self.session_manager.get_proxy()

        async with httpx.AsyncClient(timeout=self.timeout, proxy=proxy) as client:
            try:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
                if data.get("status") == 401:
                    logger.warning("Token expired or unauthorized from Pocket48 API.")
                return data
            except httpx.HTTPError as e:
                logger.error(f"HTTP error calling {endpoint}: {e}")
                return {"status": -1, "message": str(e), "content": None}

    async def get_open_live_list(self) -> List[Dict[str, Any]]:
        """
        Retrieves current live streaming idols.
        API: /live/api/v1/live/getOpenLiveList
        """
        payload = {"groupId": 0, "record": "false"}
        data = await self._post("/live/api/v1/live/getOpenLiveList", payload)
        if data.get("status") == 200 and data.get("content"):
            return data["content"].get("liveList", [])
        return []

    async def get_chatroom_messages(
        self,
        owner_id: str,
        room_id: str,
        last_time: int = 0,
        limit: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Retrieves chatroom messages and events.
        API: /im/api/v1/chatroom/msg/list/all
        """
        payload = {
            "ownerId": int(owner_id) if str(owner_id).isdigit() else owner_id,
            "roomId": room_id,
            "nextTime": last_time,
            "limit": limit
        }
        data = await self._post("/im/api/v1/chatroom/msg/list/all", payload)
        if data.get("status") == 200 and data.get("content"):
            return data["content"].get("message", [])
        return []

    def _get_mock_response(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Returns mock data for testing & development environments.
        """
        import time
        now_ts = int(time.time() * 1000)

        if "getOpenLiveList" in endpoint:
            return {
                "status": 200,
                "message": "success",
                "content": {
                    "liveList": [
                        {
                            "liveId": "mock_live_677838_01",
                            "title": "Buổi tối vui vẻ cùng Nhiễm Nhiễm",
                            "coverPath": "https://source.48.cn/mock/cover.jpg",
                            "liveType": 1,
                            "streamPath": "https://alcdn.hls.48.cn/live/mock_stream_01.m3u8",
                            "userInfo": {
                                "userId": 677838,
                                "nickname": "宋昕冉",
                                "avatar": "https://source.48.cn/mock/songxinran.jpg",
                                "teamLogo": "https://source.48.cn/mock/teamx.png"
                            },
                            "ctime": now_ts - 600000,
                            "isLive": True
                        }
                    ]
                }
            }

        if "chatroom/msg" in endpoint:
            return {
                "status": 200,
                "message": "success",
                "content": {
                    "message": [
                        {
                            "msgId": f"msg_{now_ts}_1",
                            "msgType": "TEXT",
                            "roomId": payload.get("roomId", "room_mock_01"),
                            "senderInfo": {
                                "userId": 10001,
                                "nickname": "FanSNH_01",
                                "avatar": "https://source.48.cn/mock/fan.jpg"
                            },
                            "bodys": '{"text": "Hôm nay Nhiễm Nhiễm diễn đẹp quá!"}',
                            "msgTime": now_ts - 20000
                        },
                        {
                            "msgId": f"msg_{now_ts}_2",
                            "msgType": "GIFT_REWARD",
                            "roomId": payload.get("roomId", "room_mock_01"),
                            "senderInfo": {
                                "userId": 10002,
                                "nickname": "PhuBa_Shanghai",
                                "avatar": "https://source.48.cn/mock/phuba.jpg"
                            },
                            "bodys": '{"giftName": "Đùi gà", "giftNum": 66, "giftValue": 660}',
                            "msgTime": now_ts - 10000
                        },
                        {
                            "msgId": f"msg_{now_ts}_3",
                            "msgType": "ROOM_ENTER",
                            "roomId": payload.get("roomId", "room_mock_01"),
                            "senderInfo": {
                                "userId": 63556,
                                "nickname": "孙芮",
                                "avatar": "https://source.48.cn/mock/sunrui.jpg",
                                "isIdol": True
                            },
                            "bodys": '{"text": "Thành viên Tôn Nhuế đã bước vào phòng chat"}',
                            "msgTime": now_ts - 5000
                        }
                    ]
                }
            }

        return {"status": 200, "message": "mock default", "content": {}}
