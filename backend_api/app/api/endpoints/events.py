"""Private, single-owner event store for authorized producers."""
import os
from hashlib import sha256
from secrets import compare_digest
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field, model_validator
from pymongo import UpdateOne

from app.core.database import db_manager


def authorize(authorization: str = Header(default="")):
    key = os.getenv("PORTAL_EVENTS_KEY", "")
    if len(key) < 32:
        raise HTTPException(503, "Event storage disabled")
    if not compare_digest(authorization.encode(), ("Bearer " + key).encode()):
        raise HTTPException(401, "Unauthorized")
    if db_manager.mongo_db is None:
        raise HTTPException(503, "MongoDB unavailable")


router = APIRouter(prefix="/api/v1/events", dependencies=[Depends(authorize)])
Identifier = Annotated[str, Field(min_length=1, max_length=128, pattern=r"^[\w.-]+$")]


class Event(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    room: Identifier
    live: Identifier
    event: Identifier
    timestamp: int = Field(ge=10**12, lt=10**13)
    kind: Literal["chat", "reply", "live_notice", "gift", "ccv", "views"]
    text: str = Field(default="", max_length=4000)
    count: int | None = Field(default=None, ge=0, le=10**12)

    @model_validator(mode="after")
    def fields_for_kind(self):
        if self.kind in ("views", "ccv"):
            if self.count is None or self.text:
                raise ValueError("Expected a numeric reading")
        elif self.kind == "gift":
            if not self.text or not self.count:
                raise ValueError("Gift name and positive quantity required")
        elif not self.text or self.count is not None:
            raise ValueError("Expected text only")
        return self


@router.post("")
async def ingest(batch: Annotated[list[Event], Field(min_length=1, max_length=250)]):
    operations = []
    for item in batch:
        identity = "\0".join((item.room, item.live, item.kind, item.event))
        key = sha256(identity.encode()).hexdigest()
        operations.append(UpdateOne({"_id": key}, {"$setOnInsert": item.model_dump()}, upsert=True))
    result = await db_manager.mongo_db.portal_events.bulk_write(operations)
    return {"inserted": result.upserted_count, "duplicates": len(batch) - result.upserted_count}


@router.get("")
async def timeline(room: Identifier, live: Identifier, response: Response,
                   limit: Annotated[int, Query(ge=1, le=200)] = 50):
    response.headers["Cache-Control"] = "no-store"
    collection = db_manager.mongo_db.portal_events
    match = {"room": room, "live": live}
    pipeline = [
        {"$match": match},
        {"$sort": {"timestamp": -1, "_id": -1}},
        {"$facet": {
            "recent": [{"$limit": limit}, {"$project": {"_id": 0}}],
            "stats": [{"$group": {"_id": "$kind", "events": {"$sum": 1},
                                   "sum": {"$sum": "$count"}, "peak": {"$max": "$count"},
                                   "latest": {"$first": "$count"}}}],
        }},
    ]
    report = (await collection.aggregate(pipeline).to_list(1))[0]
    stats = {s["_id"]: s for s in report["stats"]}
    return {"recent": report["recent"],
            "messages": sum(stats.get(k, {}).get("events", 0) for k in ("chat", "reply")),
            "gifts": stats.get("gift", {}).get("sum"),
            "peak_ccv": stats.get("ccv", {}).get("peak"),
            "views": stats.get("views", {}).get("latest")}
