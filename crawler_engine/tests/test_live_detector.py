import pytest
from crawler_engine.core.pocket_client import Pocket48Client
from crawler_engine.workers.live_detector import LiveDetector

@pytest.mark.anyio
async def test_live_detector():
    client = Pocket48Client(mock_mode=True)
    detector = LiveDetector(client=client)

    # First check: detect new live
    result = await detector.check_open_lives()
    assert result["active_count"] == 1
    assert len(result["new_lives"]) == 1
    new_live = result["new_lives"][0]
    assert new_live["member_name"] == "宋昕冉"
    assert new_live["stream_url"].endswith(".m3u8")

    # Second check with same active live: no new lives
    result2 = await detector.check_open_lives()
    assert result2["active_count"] == 1
    assert len(result2["new_lives"]) == 0
