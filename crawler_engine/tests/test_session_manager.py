import pytest
import time
from pathlib import Path
from crawler_engine.core.session_manager import SessionManager

@pytest.mark.anyio
async def test_session_manager_token_caching(tmp_path):
    cache_file = tmp_path / "test_session.json"
    sm = SessionManager(token="test_token_123", cache_file=cache_file)

    token = await sm.get_token()
    assert token == "test_token_123"

    # Verify file was written
    assert cache_file.exists()

    # Re-instantiate SessionManager with empty env token, should read from file
    sm2 = SessionManager(token="", cache_file=cache_file)
    cached_token = await sm2.get_token()
    assert cached_token == "test_token_123"

def test_session_manager_headers():
    sm = SessionManager(token="sample_pa_token_abc")
    headers = sm.get_headers()

    assert headers["Host"] == "pocketapi.48.cn"
    assert headers["pa"] == "sample_pa_token_abc"
    assert headers["token"] == "sample_pa_token_abc"
    assert "User-Agent" in headers
    assert "IMEI" in headers
