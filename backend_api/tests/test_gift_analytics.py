import pytest
from app.services.gift_service import GiftAnalyticsService

@pytest.mark.anyio
async def test_gift_analytics_empty_fallback():
    # Test service without MongoDB connected
    service = GiftAnalyticsService(mongo_db=None)

    summary = await service.get_live_gift_summary(room_id="room_123")
    assert summary["room_id"] == "room_123"
    assert summary["total_chicken_legs"] == 0
    assert summary["total_value"] == 0
    assert len(summary["top_donors"]) == 0

    top = await service.get_top_donors_leaderboard(days=7)
    assert len(top) == 0
