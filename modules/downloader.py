"""
downloader.py — Video Download from URL

This module downloads a video from a URL (YouTube, direct link, etc.)
and saves it as a temporary file for processing.

Uses yt-dlp for YouTube / social media links, and urllib for direct URLs.
"""

import os
import tempfile
import urllib.request
import subprocess
import shutil


def is_direct_video_url(url):
    """Check if a URL points directly to a video file."""
    video_extensions = [".mp4", ".avi", ".mov", ".mkv", ".webm"]
    lower_url = url.lower().split("?")[0]  # Remove query params
    return any(lower_url.endswith(ext) for ext in video_extensions)


def download_video(url, output_dir=None):
    """
    Download a video from a URL and return the local file path.

    Supports:
        - Direct video URLs (.mp4, .avi, etc.)
        - YouTube links (via yt-dlp)
        - Other sites supported by yt-dlp

    Args:
        url:        The video URL.
        output_dir: Directory to save the file (default: temp directory).

    Returns:
        video_path: Path to the downloaded video file.
    """
    if output_dir is None:
        output_dir = tempfile.mkdtemp()

    if is_direct_video_url(url):
        # --- Direct download for plain video URLs ---
        print(f"Downloading video from direct URL...")
        filename = os.path.basename(url.split("?")[0])
        video_path = os.path.join(output_dir, filename)

        urllib.request.urlretrieve(url, video_path)
        print(f"Downloaded to: {video_path}")
        return video_path

    else:
        # --- Use yt-dlp for YouTube and other sites ---
        print(f"Downloading video using yt-dlp...")

        # Check if yt-dlp is installed
        if shutil.which("yt-dlp") is None:
            raise RuntimeError(
                "yt-dlp is not installed. Install it with: pip install yt-dlp"
            )

        video_path = os.path.join(output_dir, "downloaded_video.mp4")

        # Download the video in mp4 format
        command = [
            "yt-dlp",
            "-f", "best[ext=mp4]/best",      # Prefer mp4 format
            "-o", video_path,                 # Output path
            "--no-playlist",                  # Don't download playlists
            url
        ]

        result = subprocess.run(
            command, capture_output=True, text=True
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"yt-dlp failed:\n{result.stderr}"
            )

        # yt-dlp may add an extension; find the actual file
        if not os.path.exists(video_path):
            # Look for any video file in the output directory
            for f in os.listdir(output_dir):
                if f.startswith("downloaded_video"):
                    video_path = os.path.join(output_dir, f)
                    break

        print(f"Downloaded to: {video_path}")
        return video_path
