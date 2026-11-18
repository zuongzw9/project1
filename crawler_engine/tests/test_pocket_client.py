import pytest
from crawler_engine.core.pocket_client import Pocket48Client

@pytest.mark.anyio
async def test_pocket_client_mock_live_list():
    client = Pocket48Client(mock_mode=True)
    live_list = await client.get_open_live_list()

    assert len(live_list) > 0
    first_live = live_list[0]
    assert "liveId" in first_live
    assert "streamPath" in first_live
    assert first_live["streamPath"].endswith(".m3u8")
    assert first_live["userInfo"]["nickname"] == "宋昕冉"

@pytest.mark.anyio
async def test_pocket_client_mock_messages():
    client = Pocket48Client(mock_mode=True)
    messages = await client.get_chatroom_messages(owner_id="677838", room_id="room_01")

    assert len(messages) >= 3
    types = [m["msgType"] for m in messages]
    assert "TEXT" in types
    assert "GIFT_REWARD" in types
    assert "ROOM_ENTER" in types
