import pytest
from crawler_engine.workers.auto_triage import AutoTriageService

@pytest.mark.anyio
async def test_auto_triage_deleted_stream():
    service = AutoTriageService()
    result = await service.triage_live(
        live_id="live_del_01",
        member_id=677838,
        member_name="宋昕冉",
        mock_is_deleted=True
    )

    assert result["is_deleted_on_pocket"] is True
    assert result["visibility"] == "admin_only"
    assert "triaged_at" in result

@pytest.mark.anyio
async def test_auto_triage_public_stream():
    service = AutoTriageService()
    result = await service.triage_live(
        live_id="live_pub_01",
        member_id=63556,
        member_name="孙芮",
        mock_is_deleted=False
    )

    assert result["is_deleted_on_pocket"] is False
    assert result["visibility"] == "public"
