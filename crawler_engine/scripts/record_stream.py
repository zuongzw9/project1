"""
Script to capture and record live streams from .m3u8 playlists using FFmpeg.
"""
import subprocess
import sys

def record_m3u8(stream_url: str, output_path: str, duration: int = None):
    cmd = [
        "ffmpeg",
        "-y",
        "-i", stream_url,
        "-c", "copy",
        "-bsf:a", "aac_adtstoasc",
    ]
    if duration:
        cmd.extend(["-t", str(duration)])
    cmd.append(output_path)

    print(f"Executing: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python record_stream.py <m3u8_url> <output.mp4>")
        sys.exit(1)
    record_m3u8(sys.argv[1], sys.argv[2])

