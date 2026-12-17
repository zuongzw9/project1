import asyncio
import os
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.database import db_manager
from backend_api.main import app


def test_private_by_default(monkeypatch):
    monkeypatch.delenv("PORTAL_EVENTS_KEY", raising=False)
    client = TestClient(app)
    assert client.get("/api/v1/events?room=a&live=b").status_code == 503
    monkeypatch.setenv("PORTAL_EVENTS_KEY", uuid4().hex)
    assert client.post("/api/v1/events", json=[]).status_code == 401


def test_private_timeline(monkeypatch):
    if not os.getenv("TEST_MONGO_URI"):
        pytest.skip("TEST_MONGO_URI required")
    key = uuid4().hex
    monkeypatch.setenv("PORTAL_EVENTS_KEY", key)

    async def check():
        mongo = AsyncIOMotorClient(os.environ["TEST_MONGO_URI"])
        db = mongo["test_events_" + uuid4().hex]
        monkeypatch.setattr(db_manager, "mongo_db", db)
        events = [dict(room="r", live="l", timestamp=1700000000000+i,
                       kind=k, event=str(i), text=t, count=n)
                  for i, (k,t,n) in enumerate([
                      ("gift","Rose",3), ("ccv","",10), ("ccv","",0),
                      ("views","",45), ("views","",51), ("reply","Thanks",None)])]
        try:
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                         base_url="http://test/api/v1/",
                                         headers={"Authorization": "Bearer " + key}) as c:
                for bad in [[], events * 42, [dict(events[0], count=-1)], [dict(events[1], count=True)]]:
                    assert (await c.post("events",json=bad)).status_code == 422
                assert (await c.post("events",json=events)).json()["inserted"] == 6
                assert (await c.post("events",json=events)).json()["duplicates"] == 6
                r = await c.get("events?room=r&live=l&limit=1")
                assert r.headers["cache-control"] == "no-store"
                assert r.json() == dict(messages=1,gifts=3,peak_ccv=10,views=51,recent=[events[-1]])
                assert (await c.get("events?room=r&live=other")).json()["recent"] == []
        finally:
            await mongo.drop_database(db.name)
            mongo.close()
    asyncio.run(check())
