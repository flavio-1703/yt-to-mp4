#!/usr/bin/env python3
"""Download a YouTube video as an MP4 given its URL.

Usage:
    python download.py <youtube_url> [output_directory]
"""

import sys
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    sys.exit(
        "Missing dependency 'yt-dlp'. Install it with:\n"
        "    pip install -r requirements.txt"
    )


def download(url: str, output_dir: str = ".") -> str:
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        # Best video+audio, merged into mp4
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "outtmpl": str(Path(output_dir) / "%(title)s.%(ext)s"),
        "noplaylist": True,
        "progress_hooks": [_progress_hook],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        # prepare_filename may report the pre-merge extension; force .mp4
        return str(Path(filename).with_suffix(".mp4"))


def _progress_hook(d):
    if d["status"] == "downloading":
        pct = d.get("_percent_str", "").strip()
        speed = d.get("_speed_str", "").strip()
        eta = d.get("_eta_str", "").strip()
        print(f"\r  {pct} at {speed}, ETA {eta}   ", end="", flush=True)
    elif d["status"] == "finished":
        print("\n  Download complete, merging/post-processing...")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    url = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "."

    print(f"Downloading: {url}")
    try:
        path = download(url, output_dir)
    except yt_dlp.utils.DownloadError as e:
        sys.exit(f"Download failed: {e}")

    print(f"Saved to: {path}")


if __name__ == "__main__":
    main()
