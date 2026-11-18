from typing import List, Optional
from fastapi import APIRouter, Query, HTTPException
from app.services.mention_service import mention_radar
from app.services.footprint_service import footprint_service
from app.services.gift_service import gift_service
from app.services.ccv_service import ccv_service
from app.services.health_service import health_service
from app.core.database import db_manager

router = APIRouter(prefix="/analytics", tags=["OSINT Analytics"])

# ----------------- 1. Cross-room Mentions -----------------
@router.get("/mentions", summary="Retrieve cross-room mention alerts")
async def get_mention_alerts(
    target_member_id: Optional[int] = Query(None, description="Filter by mentioned idol ID"),
    limit: int = Query(50, ge=1, le=200)
):
    mention_radar.mongo_db = db_manager.mongo_db
    mention_radar.redis = db_manager.redis_client
    alerts = await mention_radar.get_recent_mentions(target_member_id=target_member_id, limit=limit)
    return {"status": "ok", "count": len(alerts), "data": alerts}

# ----------------- 2. Footprint Tracker -----------------
@router.get("/footprints", summary="Retrieve idol cross-room footprints")
async def get_footprints(
    pushed_ids: Optional[str] = Query(None, description="Comma-separated IDs of pushed idols for VIP view"),
    is_admin: bool = Query(False, description="Admin flag to view complete matrix"),
    limit: int = Query(50, ge=1, le=200)
):
    footprint_service.mongo_db = db_manager.mongo_db

    if is_admin:
        logs = await footprint_service.get_all_footprints(limit=limit)
    elif pushed_ids:
        try:
            ids = [int(x.strip()) for x in pushed_ids.split(",") if x.strip()]
            logs = await footprint_service.get_vip_footprints(pushed_member_ids=ids, limit=limit)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid pushed_ids format, expected integers")
    else:
        # Default limited preview for non-VIP
        logs = await footprint_service.get_all_footprints(limit=10)

    return {"status": "ok", "count": len(logs), "data": logs}

@router.get("/footprints/daily/{member_id}", summary="24-hour visit digest for an idol")
async def get_daily_footprint_digest(member_id: int):
    footprint_service.mongo_db = db_manager.mongo_db
    digest = await footprint_service.get_daily_digest(member_id=member_id)
    return {"status": "ok", "data": digest}

# ----------------- 3. Gift Analytics (Đùi gà) -----------------
@router.get("/gifts/summary/{room_id}", summary="Gift and chicken leg summary for a room/live")
async def get_room_gift_summary(room_id: str):
    gift_service.mongo_db = db_manager.mongo_db
    summary = await gift_service.get_live_gift_summary(room_id=room_id)
    return {"status": "ok", "data": summary}

@router.get("/gifts/leaderboard", summary="Top donors (Phú bà/Phú ông) leaderboard")
async def get_top_donors(
    owner_id: Optional[str] = Query(None, description="Filter donors for specific idol"),
    days: int = Query(30, ge=1, le=365),
    limit: int = Query(10, ge=1, le=50)
):
    gift_service.mongo_db = db_manager.mongo_db
    top = await gift_service.get_top_donors_leaderboard(owner_id=owner_id, days=days, limit=limit)
    return {"status": "ok", "count": len(top), "data": top}

# ----------------- 4. CCV & Audience -----------------
@router.get("/ccv/{live_id}", summary="1-minute CCV time series for chart plotting")
async def get_ccv_timeline(live_id: str):
    ccv_service.mongo_db = db_manager.mongo_db
    timeline = await ccv_service.get_ccv_timeline(live_id=live_id)
    return {"status": "ok", "count": len(timeline), "data": timeline}

@router.get("/ccv/{live_id}/audience", summary="Audience attendees log for a live stream")
async def get_live_audience(live_id: str, limit: int = Query(100, ge=1, le=500)):
    ccv_service.mongo_db = db_manager.mongo_db
    audience = await ccv_service.get_audience_log(live_id=live_id, limit=limit)
    return {"status": "ok", "count": len(audience), "data": audience}

# ----------------- 5. Health & Wellness -----------------
@router.get("/health-alerts", summary="Idol health & fatigue warnings")
async def get_health_alerts(
    member_id: Optional[int] = Query(None),
    limit: int = Query(20, ge=1, le=100)
):
    health_service.mongo_db = db_manager.mongo_db
    alerts = await health_service.get_recent_alerts(member_id=member_id, limit=limit)
    return {"status": "ok", "count": len(alerts), "data": alerts}
