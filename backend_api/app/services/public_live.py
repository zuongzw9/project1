"""Single-process public live monitor. No credentials or playback URLs are collected."""
import asyncio
import logging
import os
import time

import httpx
from fastapi import HTTPException

from app.core.database import db_manager

SOURCE = "https://pocketapi.48.cn/live/api/v1/live/getLiveList"
log = logging.getLogger(__name__)


def normalize(body):
    if body.get("status") != 200:
        raise ValueError("upstream status")
    rows = body["content"]["liveList"]
    if not isinstance(rows, list):
        raise ValueError("missing list")
    result = {}
    for row in rows:
        if row.get("isLive") is False:
            continue
        key = str(row.get("liveId") or "").strip()
        if not key or len(key) > 128:
            raise ValueError("invalid liveId")
        result[key] = {
            "id": key,
            "title": str(row.get("title") or "Livestream")[:200],
            "name": str((row.get("userInfo") or {}).get("nickname") or "Pocket48")[:100],
        }
    return list(result.values())


async def refresh(client, db):
    now = int(time.time())
    try:
        response = await client.post(SOURCE, json={"next": 0, "groupId": 0, "record": False})
        if response.status_code in (401, 403):
            await db.monitor.update_one({"_id": "live"}, {"$set": {
                "attempt": now, "blocked": True,
                "error": f"Nguồn từ chối truy cập (HTTP {response.status_code}). Đã tạm dừng"
            }}, upsert=True)
            return None
        response.raise_for_status()
        items = normalize(response.json())
    except (httpx.HTTPError, ValueError, TypeError, KeyError, AttributeError) as exc:
        error = "Không đọc được danh sách Pocket48"
        if isinstance(exc, httpx.ProxyError):
            error = "Proxy chặn kết nối tới Pocket48"
        elif isinstance(exc, httpx.HTTPStatusError):
            error += f" (HTTP {exc.response.status_code})"
        await db.monitor.update_one({"_id": "live"}, {"$set": {
            "attempt": now, "blocked": False, "error": error}}, upsert=True)
        return False

    previous = await db.monitor.find_one({"_id": "live"})
    for item in items:
        await db.broadcasts.update_one({"_id": item["id"]}, {
            "$set": {**item, "last": now}, "$setOnInsert": {"first": now}
        }, upsert=True)
    snapshot = {"attempt": now, "updated": now, "items": items, "error": None}
    await db.monitor.replace_one({"_id": "live"}, snapshot, upsert=True)
    webhook = os.getenv("LIVE_DISCORD_WEBHOOK")
    if webhook and previous and previous.get("updated"):
        known = {x["id"] for x in previous["items"]}
        names = [x["name"] for x in items if x["id"] not in known]
        if names:
            try:
                result = await client.post(webhook, json={
                    "content": ("Pocket48 · Đang phát: " + ", ".join(names))[:1900],
                    "allowed_mentions": {"parse": []}})
                result.raise_for_status()
            except httpx.HTTPError:
                log.warning("Discord delivery failed")
    if items and db_manager.supabase_client is not None and os.getenv("LIVE_SUPABASE_SYNC") == "1":
        rows = [{**item, "last_seen": now} for item in items]
        try:
            table = db_manager.supabase_client.table("portal_broadcasts")
            await asyncio.to_thread(table.upsert(rows, on_conflict="id").execute)
        except Exception as exc:
            log.warning("Supabase sync failed: %s", type(exc).__name__)
    return True


async def monitor():
    delay = 30
    async with httpx.AsyncClient(timeout=12) as client:
        while True:
            try:
                success = await refresh(client, db_manager.mongo_db)
            except Exception as exc:
                log.warning("Live update failed: %s", type(exc).__name__)
                success = False
            if success is None:
                return
            delay = 30 if success else min(delay * 2, 300)
            await asyncio.sleep(delay)


async def live_status():
    db = db_manager.mongo_db
    if db is None:
        raise HTTPException(503, "MongoDB unavailable")
    state = await db.monitor.find_one({"_id": "live"}, {"_id": 0}) or {}
    if time.time() - state.get("attempt", 0) > 120 and not state.get("error"):
        state["error"] = "Chưa nhận được cập nhật từ bộ thu thập"
    state["checked"] = int(time.time())
    state["history"] = await db.broadcasts.find({}, {"_id": 0}).sort("last", -1).to_list(50)
    return state
