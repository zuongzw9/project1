from fastapi.testclient import TestClient
try:
    from backend_api.main import app
except ModuleNotFoundError:
    from main import app

client = TestClient(app)

def test_mentions_endpoint():
    res = client.get("/api/v1/analytics/mentions")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert "data" in data

def test_footprints_endpoint():
    res = client.get("/api/v1/analytics/footprints?is_admin=true")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"

    res_vip = client.get("/api/v1/analytics/footprints?pushed_ids=677838,63556")
    assert res_vip.status_code == 200

def test_gifts_endpoint():
    res = client.get("/api/v1/analytics/gifts/summary/room_demo_01")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"

    res_top = client.get("/api/v1/analytics/gifts/leaderboard")
    assert res_top.status_code == 200

def test_ccv_endpoint():
    res = client.get("/api/v1/analytics/ccv/live_demo_01")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"

def test_health_alerts_endpoint():
    res = client.get("/api/v1/analytics/health-alerts")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
