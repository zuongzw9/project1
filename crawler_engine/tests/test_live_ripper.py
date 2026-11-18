import pytest
from crawler_engine.workers.live_ripper import LiveStreamRipper

def test_live_ripper_build_cmd(tmp_path):
    ripper = LiveStreamRipper(vod_dir=tmp_path)
    cmd = ripper.build_ffmpeg_cmd(
        stream_url="https://alcdn.hls.48.cn/live/test.m3u8",
        output_path="test_out.mp4",
        duration=60
    )

    assert "ffmpeg" in cmd
    assert "https://alcdn.hls.48.cn/live/test.m3u8" in cmd
    assert "copy" in cmd
    assert "-bsf:a" in cmd
    assert "test_out.mp4" in cmd
    assert "-t" in cmd

def test_live_ripper_mock_start_stop(tmp_path):
    ripper = LiveStreamRipper(vod_dir=tmp_path)
    res = ripper.start_ripping(
        live_id="live_test_01",
        stream_url="https://alcdn.hls.48.cn/live/test.m3u8",
        member_name="SongXinran",
        mock_mode=True
    )

    assert res["status"] == "recording_mock"
    assert "live_test_01" in res["output_path"]
