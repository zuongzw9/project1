import pytest
from app.services.mention_service import MentionRadarService

@pytest.mark.anyio
async def test_mention_radar_detection():
    radar = MentionRadarService()

    # Room of idol Sun Rui (63556), fan mentions Song Xinran ("Nhiễm Nhiễm")
    msg = "Hôm nay Nhiễm Nhiễm ăn nhiều ghê á!"
    alerts = await radar.scan_message(
        room_id="room_sunrui",
        source_owner_id="63556",
        source_owner_name="孙芮",
        sender_id=999,
        sender_name="FanTest",
        message_text=msg
    )

    assert len(alerts) == 1
    alert = alerts[0]
    assert alert["target_member_id"] == 677838
    assert alert["target_member_name"] == "宋昕冉"
    assert alert["matched_alias"] == "Nhiễm Nhiễm"
    assert alert["source_owner_name"] == "孙芮"

@pytest.mark.anyio
async def test_mention_radar_ignore_self_mention():
    radar = MentionRadarService()

    # Room of Song Xinran (677838), someone says "RanRan" -> should NOT trigger cross-room alert
    msg = "RanRan hôm nay diễn bài gì?"
    alerts = await radar.scan_message(
        room_id="room_songxinran",
        source_owner_id="677838",
        source_owner_name="宋昕冉",
        sender_id=888,
        sender_name="FanTest2",
        message_text=msg
    )

    assert len(alerts) == 0
