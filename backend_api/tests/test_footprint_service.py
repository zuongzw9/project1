import pytest
from app.services.footprint_service import FootprintService

@pytest.mark.anyio
async def test_footprint_service_mock_db():
    class MockCursor:
        def __init__(self, data):
            self.data = data
        def sort(self, *args, **kwargs):
            return self
        def limit(self, *args, **kwargs):
            return self
        async def to_list(self, length=100):
            return self.data[:length]

    class MockCollection:
        def __init__(self, sample_data):
            self.sample_data = sample_data
        def find(self, query, projection=None):
            # Simple in-memory mock filter
            return MockCursor(self.sample_data)

    class MockDB:
        def __init__(self):
            self.member_footprints = MockCollection([
                {
                    "msg_id": "fp_01",
                    "visitor_id": 63556,
                    "visitor_name": "孙芮",
                    "visited_room_id": "room_song",
                    "room_owner_id": "677838",
                    "timestamp": 1700000000000
                }
            ])

    mock_db = MockDB()
    service = FootprintService(mongo_db=mock_db)

    # 1. Admin gets all
    all_fps = await service.get_all_footprints()
    assert len(all_fps) == 1
    assert all_fps[0]["visitor_name"] == "孙芮"

    # 2. VIP gets filtered
    vip_fps = await service.get_vip_footprints(pushed_member_ids=[677838])
    assert len(vip_fps) == 1
