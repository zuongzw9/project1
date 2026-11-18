import os
import subprocess
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

DEFAULT_HIGHLIGHT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "highlights"

class AutoHighlightCutter:
    """
    Auto-Highlight Engine:
    Detects chat & gift density spikes during livestream broadcasts and
    automatically clips 30-second video highlights using FFmpeg.
    """
    def __init__(self, output_dir: Optional[Path] = None):
        self.output_dir = output_dir or DEFAULT_HIGHLIGHT_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def detect_spikes(
        self,
        timeline_buckets: List[Dict[str, Any]],
        multiplier: float = 2.5
    ) -> List[Dict[str, Any]]:
        """
        Detects highlight moments where chat/gift velocity exceeds `multiplier` times the mean.
        Each bucket: {"time_sec": int, "chat_count": int, "gift_count": int}
        """
        if not timeline_buckets:
            return []

        counts = [b.get("chat_count", 0) + b.get("gift_count", 0) * 2 for b in timeline_buckets]
        avg_velocity = sum(counts) / len(counts) if counts else 0
        threshold = max(avg_velocity * multiplier, 10)  # Minimum threshold 10 events/min

        highlights = []
        for i, b in enumerate(timeline_buckets):
            velocity = counts[i]
            if velocity >= threshold:
                highlights.append({
                    "start_sec": max(0, b["time_sec"] - 5),
                    "duration_sec": 30,
                    "peak_velocity": velocity,
                    "avg_velocity": round(avg_velocity, 1)
                })

        return highlights

    def cut_clip(
        self,
        source_video: str,
        start_sec: int,
        duration_sec: int = 30,
        clip_name: Optional[str] = None,
        mock_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Uses FFmpeg to cut a 30s snippet without re-encoding (-c copy).
        """
        name = clip_name or f"highlight_{start_sec}s_{int(datetime.now(timezone.utc).timestamp())}.mp4"
        output_path = str(self.output_dir / name)

        if mock_mode:
            logger.info(f"[MOCK] Simulating highlight clip cut: {start_sec}s (30s) -> {output_path}")
            return {
                "status": "success_mock",
                "output_path": output_path,
                "start_sec": start_sec,
                "duration_sec": duration_sec
            }

        cmd = [
            "ffmpeg",
            "-y",
            "-ss", str(start_sec),
            "-i", source_video,
            "-t", str(duration_sec),
            "-c", "copy",
            output_path
        ]

        logger.info(f"Cutting highlight clip: {' '.join(cmd)}")
        try:
            res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)
            return {
                "status": "success",
                "output_path": output_path,
                "start_sec": start_sec,
                "duration_sec": duration_sec
            }
        except Exception as e:
            logger.error(f"Failed to cut highlight clip: {e}")
            return {
                "status": "error",
                "error": str(e)
            }

auto_highlighter = AutoHighlightCutter()
