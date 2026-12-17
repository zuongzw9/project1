import pytest
from backend_api.main import app
from app.services.public_live import normalize


def test_empty_list_is_valid():
    assert normalize({"status": 200, "content": {"liveList": []}}) == []


@pytest.mark.parametrize("body", [{"status": 403}, {"status": 200, "content": {}}])
def test_reject_unavailable_source(body):
    with pytest.raises((ValueError, KeyError)):
        normalize(body)


def test_only_public_metadata():
    row = {"liveId": 12, "title": "Concert", "userInfo": {"nickname": "Team"}, "streamPath": "private"}
    body = {"status": 200, "content": {"liveList": [row, row, {"isLive": False}]}}
    assert normalize(body) == [{"id": "12", "title": "Concert", "name": "Team"}]
    assert "/api/v1/live" in app.openapi()["paths"]


def test_snapshot_survives_outage(monkeypatch):
    import asyncio
    import os
    from uuid import uuid4
    import httpx
    from motor.motor_asyncio import AsyncIOMotorClient
    from app.core.database import db_manager
    from app.services.public_live import refresh, live_status

    if not os.getenv("TEST_MONGO_URI"):
        pytest.skip("Set TEST_MONGO_URI to run MongoDB integration test")
    monkeypatch.delenv("LIVE_DISCORD_WEBHOOK", raising=False)

    async def run():
        mongo = AsyncIOMotorClient(os.environ["TEST_MONGO_URI"], serverSelectionTimeoutMS=3000)
        db = mongo["test_live_" + uuid4().hex]
        monkeypatch.setattr(db_manager, "mongo_db", db)
        rows = [{"liveId": "42", "title": "Festival"}]
        responses = iter([httpx.Response(200, json={"status": 200, "content": {"liveList": items}})
                          for items in (rows, rows)] + [httpx.Response(503),
                          httpx.Response(200, json={"status": 200, "content": {"liveList": []}})])
        try:
            async with httpx.AsyncClient(transport=httpx.MockTransport(lambda _: next(responses))) as client:
                assert await refresh(client, db)
                assert await refresh(client, db)
                assert not await refresh(client, db)
                state = await live_status()
                assert state["error"] and state["items"][0]["title"] == "Festival"
                assert len(state["history"]) == 1
                assert await refresh(client, db)
                state = await live_status()
                assert not state["error"] and not state["items"] and state["history"]
        finally:
            await mongo.drop_database(db.name)
            mongo.close()

    asyncio.run(run())


def test_optional_delivery(monkeypatch):
    import asyncio
    from unittest.mock import AsyncMock, MagicMock
    import httpx
    from app.core.database import db_manager
    from app.services.public_live import refresh

    monkeypatch.setenv("LIVE_DISCORD_WEBHOOK", "https://example.invalid/webhook")
    monkeypatch.setenv("LIVE_SUPABASE_SYNC", "1")
    supabase = MagicMock()
    monkeypatch.setattr(db_manager, "supabase_client", supabase)
    db = MagicMock()
    db.monitor.find_one = AsyncMock(return_value={"updated": 1, "items": []})
    db.monitor.replace_one = AsyncMock()
    db.broadcasts.update_one = AsyncMock()
    client = AsyncMock()
    client.post.side_effect = [
        httpx.Response(200, request=httpx.Request("POST", "https://example.invalid"),
                       json={"status": 200, "content": {"liveList": [{"liveId": "12"}]}}),
        httpx.Response(204, request=httpx.Request("POST", "https://example.invalid"))
    ]
    assert asyncio.run(refresh(client, db))
    assert client.post.await_count == 2
    assert client.post.await_args.kwargs["json"]["allowed_mentions"] == {"parse": []}
    supabase.table.return_value.upsert.return_value.execute.assert_called_once()


@pytest.mark.parametrize("code", [401, 403])
def test_denial_pauses_source(code):
    import asyncio
    from unittest.mock import AsyncMock
    import httpx
    from app.services.public_live import refresh

    db = AsyncMock()
    client = AsyncMock()
    client.post.return_value = httpx.Response(code)
    assert asyncio.run(refresh(client, db)) is None
    changes = db.monitor.update_one.await_args.args[1]["$set"]
    assert changes["blocked"] and "items" not in changes
    client.post.assert_awaited_once()
    assert client.post.await_args.kwargs == {"json": {"next": 0, "groupId": 0, "record": False}}
