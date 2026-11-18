import pytest
from crawler_engine.scripts.auto_highlight import AutoHighlightCutter

def test_auto_highlight_detect_spikes(tmp_path):
    highlighter = AutoHighlightCutter(output_dir=tmp_path)

    # 5 minutes of buckets, minute 3 has a huge spike
    buckets = [
        {"time_sec": 60, "chat_count": 5, "gift_count": 0},
        {"time_sec": 120, "chat_count": 8, "gift_count": 1},
        {"time_sec": 180, "chat_count": 95, "gift_count": 20}, # Huge spike
        {"time_sec": 240, "chat_count": 10, "gift_count": 2},
        {"time_sec": 300, "chat_count": 6, "gift_count": 0},
    ]

    spikes = highlighter.detect_spikes(buckets, multiplier=2.0)
    assert len(spikes) >= 1
    first_spike = spikes[0]
    assert first_spike["duration_sec"] == 30
    assert first_spike["start_sec"] == 175  # 180 - 5s buffer

def test_auto_highlight_cut_mock(tmp_path):
    highlighter = AutoHighlightCutter(output_dir=tmp_path)
    res = highlighter.cut_clip(
        source_video="test.mp4",
        start_sec=180,
        duration_sec=30,
        mock_mode=True
    )
    assert res["status"] == "success_mock"
    assert "highlight" in res["output_path"]
