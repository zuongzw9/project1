import os
import json
import logging
import time
from typing import Optional, Dict
from pathlib import Path
from dotenv import load_dotenv

# Load root .env
root_dir = Path(__file__).resolve().parent.parent.parent
load_dotenv(root_dir / ".env")

logger = logging.getLogger(__name__)

class SessionManager:
    """
    Manages Pocket48 authentication tokens ('pa'), headers, and session caching.
    Prevents repeated logins and token bans using Redis or local cache fallback.
    """
    def __init__(
        self,
        token: Optional[str] = None,
        redis_client = None,
        cache_file: Optional[Path] = None
    ):
        self._env_token = token or os.getenv("POCKET48_TOKEN", "")
        self._redis = redis_client
        self._cache_file = cache_file or (root_dir / ".pocket48_session.json")
        self._cached_token: Optional[str] = None
        self._token_expiry: float = 0
        self.device_imei: str = os.getenv("POCKET48_IMEI", "860472049182314")
        self.proxy_url: Optional[str] = os.getenv("PROXY_POOL_URL", None)

    async def get_token(self) -> str:
        """
        Retrieves valid token from memory, Redis, local file, or environment variable.
        """
        # 1. In-memory check
        if self._cached_token and time.time() < self._token_expiry:
            return self._cached_token

        # 2. Redis check
        if self._redis:
            try:
                cached = await self._redis.get("pocket48:session:token")
                if cached:
                    self._cached_token = cached
                    self._token_expiry = time.time() + 3600
                    return cached
            except Exception as e:
                logger.warning(f"Failed to read token from Redis: {e}")

        # 3. Local file cache check
        if self._cache_file.exists():
            try:
                data = json.loads(self._cache_file.read_text(encoding="utf-8"))
                cached_token = data.get("token")
                expiry = data.get("expiry", 0)
                if cached_token and time.time() < expiry:
                    self._cached_token = cached_token
                    self._token_expiry = expiry
                    return cached_token
            except Exception as e:
                logger.warning(f"Failed to read session cache file: {e}")

        # 4. Fallback to configured .env token
        if self._env_token:
            self._cached_token = self._env_token
            self._token_expiry = time.time() + 86400 * 7  # 7 days default
            await self.save_token(self._env_token, ttl=86400 * 7)
            return self._env_token

        # 5. Return placeholder / empty if unconfigured
        return ""

    async def save_token(self, token: str, ttl: int = 86400 * 7):
        """
        Saves token to memory, Redis, and local cache file.
        """
        self._cached_token = token
        self._token_expiry = time.time() + ttl

        # Save to Redis
        if self._redis:
            try:
                await self._redis.set("pocket48:session:token", token, ex=ttl)
            except Exception as e:
                logger.warning(f"Failed to cache token to Redis: {e}")

        # Save to file
        try:
            payload = {
                "token": token,
                "expiry": self._token_expiry,
                "updated_at": time.time()
            }
            self._cache_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        except Exception as e:
            logger.warning(f"Failed to write session file: {e}")

    def get_headers(self, token: Optional[str] = None) -> Dict[str, str]:
        """
        Constructs standard headers required by Pocket48 private API.
        """
        current_token = token or self._cached_token or self._env_token or ""
        headers = {
            "Host": "pocketapi.48.cn",
            "Accept": "*/*",
            "Accept-Language": "zh-Hans-CN;q=1",
            "User-Agent": "PocketFans201807/6.0.16 (iPhone; iOS 13.5.1; Scale/2.00)",
            "Accept-Encoding": "gzip, deflate, br",
            "app-ignore-pr": "false",
            "Content-Type": "application/json;charset=utf-8",
            "IMEI": self.device_imei,
        }
        if current_token:
            headers["pa"] = current_token
            headers["token"] = current_token
        return headers

    def get_proxy(self) -> Optional[str]:
        return self.proxy_url
