import os
import subprocess
import logging
import asyncio
from typing import Dict, Optional, Any
from pathlib import Path
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# Base directory for storing captured VOD streams
DEFAULT_VOD_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "vods"

class LiveStreamRipper:
    """
    Real-time stream ripper for Pocket48 HLS (.m3u8) streams using FFmpeg.
    Starts downloading video chunks immediately when broadcast begins,
    guaranteeing stream retention even if the idol deletes the VOD right after live.
    """
    def __init__(self, vod_dir: Optional[Path] = None):
        self.vod_dir = vod_dir or DEFAULT_VOD_DIR
        self.vod_dir.mkdir(parents=True, exist_ok=True)
        self.active_processes: Dict[str, subprocess.Popen] = {}

    def build_ffmpeg_cmd(self, stream_url: str, output_path: str, duration: Optional[int] = None) -> list:
        """
        Builds optimized FFmpeg command line arguments for stream capture.
        """
        cmd = [
            "ffmpeg",
            "-y",
            "-reconnect", "1",
            "-reconnect_at_eof", "1",
            "-reconnect_streamed", "1",
            "-reconnect_delay_max", "5",
            "-i", stream_url,
            "-c", "copy",
            "-bsf:a", "aac_adtstoasc",
        ]
        if duration:
            cmd.extend(["-t", str(duration)])
        cmd.append(output_path)
        return cmd

    def start_ripping(
        self,
        live_id: str,
        stream_url: str,
        member_name: str = "Idol",
        duration: Optional[int] = None,
        mock_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Launches background FFmpeg process to rip the .m3u8 stream.
        """
        safe_name = member_name.replace(" ", "_").replace("/", "_")
        date_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"{safe_name}_{live_id}_{date_str}.mp4"
        output_file = str(self.vod_dir / filename)

        if mock_mode:
            logger.info(f"[MOCK] Simulating stream rip for {live_id} -> {output_file}")
            return {
                "live_id": live_id,
                "status": "recording_mock",
                "output_path": output_file,
                "started_at": datetime.now(timezone.utc).isoformat()
            }

        cmd = self.build_ffmpeg_cmd(stream_url, output_file, duration)
        logger.info(f"Starting real-time FFmpeg rip: {' '.join(cmd)}")

        try:
            # Run FFmpeg in the background
            process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE
            )
            self.active_processes[live_id] = process

            return {
                "live_id": live_id,
                "status": "recording",
                "pid": process.pid,
                "output_path": output_file,
                "started_at": datetime.now(timezone.utc).isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to start FFmpeg for {live_id}: {e}")
            return {
                "live_id": live_id,
                "status": "error",
                "error": str(e)
            }

    def stop_ripping(self, live_id: str) -> bool:
        """
        Gracefully terminates the FFmpeg recording process.
        """
        if live_id not in self.active_processes:
            logger.warning(f"No active ripping process found for live: {live_id}")
            return False

        process = self.active_processes.pop(live_id)
        try:
            # Send 'q' to FFmpeg stdin to close MP4 container cleanly
            if process.stdin:
                process.stdin.write(b"q")
                process.stdin.flush()
            process.wait(timeout=5)
            logger.info(f"Gracefully finalized VOD for live: {live_id}")
            return True
        except Exception:
            process.kill()
            logger.warning(f"Force killed FFmpeg process for live: {live_id}")
            return True

live_ripper = LiveStreamRipper()
