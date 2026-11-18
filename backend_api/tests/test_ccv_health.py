import pytest
from app.services.ccv_service import CCVAnalyticsService
from app.services.health_service import HealthContextService

@pytest.mark.anyio
async def test_ccv_service_record_and_read():
    service = CCVAnalyticsService(mongo_db=None)

    snapshot = await service.record_snapshot(live_id="live_test_01", ccv_count=3500)
    assert snapshot["live_id"] == "live_test_01"
    assert snapshot["ccv"] == 3500
    assert "time_str" in snapshot

    audience = await service.record_audience_entry(live_id="live_test_01", user_id=101, nickname="FanA")
    assert audience["user_id"] == 101
    assert audience["nickname"] == "FanA"

@pytest.mark.anyio
async def test_health_context_service_detection():
    service = HealthContextService(mongo_db=None)

    # Message with health distress keywords
    msg = "Hôm nay em hơi sốt và đau dạ dày nhiều..."
    alert = await service.scan_message(
        member_id=677838,
        member_name="宋昕冉",
        room_id="room_song",
        message_text=msg
    )

    assert alert is not None
    assert alert["member_id"] == 677838
    assert "sốt" in alert["matched_keywords"] or "đau dạ dày" in alert["matched_keywords"]
    assert alert["status_label"] == "Cần nghỉ ngơi"

    # Normal message -> no alert
    normal_msg = "Mọi người đã ăn tối chưa?"
    no_alert = await service.scan_message(
        member_id=677838,
        member_name="宋昕冉",
        room_id="room_song",
        message_text=normal_msg
    )
    assert no_alert is None
