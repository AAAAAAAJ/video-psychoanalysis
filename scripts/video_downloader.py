"""
Video downloader supporting multiple platforms (Bilibili, YouTube, etc.).
"""
import subprocess
import re
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse, parse_qs

from .config import Config


class VideoDownloader:
    """Download videos from various platforms using yt-dlp."""

    @staticmethod
    def get_video_id(url: str) -> str:
        """Extract video ID from URL."""
        # Bilibili
        if "bilibili.com" in url:
            match = re.search(r'BV[\w]+', url)
            if match:
                return match.group(0)
            match = re.search(r'av(\d+)', url)
            if match:
                return f"av{match.group(1)}"

        # YouTube
        if "youtube.com" in url or "youtu.be" in url:
            if "youtu.be" in url:
                return url.split("/")[-1].split("?")[0]
            parsed = urlparse(url)
            if parsed.hostname == 'www.youtube.com':
                if parsed.path == '/watch':
                    return parse_qs(parsed.query)['v'][0]
                elif parsed.path.startswith('/embed/'):
                    return parsed.path.split('/')[2]
                elif parsed.path.startswith('/v/'):
                    return parsed.path.split('/')[2]

        # Default: use filename or hash
        return url.split("/")[-1][:20]

    def __init__(self, url: str, output_dir: Optional[Path] = None):
        """
        Initialize video downloader.

        Args:
            url: Video URL
            output_dir: Output directory (default: Config.VIDEO_WORK_DIR)
        """
        self.url = url
        self.video_id = self.get_video_id(url)
        self.output_dir = output_dir or Config.get_work_dir(self.video_id)
        Config.ensure_directories(self.output_dir)
        self.source_dir = self.output_dir / "source"

    def download(self) -> Path:
        """
        Download video using yt-dlp.

        Returns:
            Path to downloaded video file
        """
        output_template = str(self.source_dir / "%(title)s.%(ext)s")

        cmd = [
            "yt-dlp",
            "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "-o", output_template,
            "--no-playlist",
            self.url
        ]

        print(f"📥 Downloading video from: {self.url}")
        print(f"   Video ID: {self.video_id}")

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            # Extract filename from output
            output = result.stderr
            match = re.search(r'\[download\] Destination: (.+)', output)
            if match:
                video_path = Path(match.group(1))
            else:
                # Fallback: find the video file in source directory
                video_files = list(self.source_dir.glob("*.mp4"))
                if video_files:
                    video_path = video_files[0]
                else:
                    raise FileNotFoundError("Could not find downloaded video file")

            print(f"✅ Video downloaded: {video_path}")
            return video_path

        except subprocess.CalledProcessError as e:
            print(f"❌ Error downloading video:")
            print(f"   {e.stderr}")
            raise
        except FileNotFoundError:
            print("❌ yt-dlp not found. Install with: brew install yt-dlp")
            raise

    def extract_audio(self, video_path: Optional[Path] = None) -> Path:
        """
        Extract audio from video file.

        Args:
            video_path: Path to video file (default: auto-detect)

        Returns:
            Path to extracted audio file
        """
        if video_path is None:
            video_files = list(self.source_dir.glob("*.mp4"))
            if not video_files:
                raise FileNotFoundError("No video file found in source directory")
            video_path = video_files[0]

        audio_path = self.source_dir / "audio.mp3"

        cmd = [
            "ffmpeg",
            "-i", str(video_path),
            "-vn",  # No video
            "-acodec", "libmp3lame",
            "-q:a", "2",  # High quality
            "-y",  # Overwrite
            str(audio_path)
        ]

        print(f"🎵 Extracting audio...")
        try:
            subprocess.run(cmd, capture_output=True, check=True)
            print(f"✅ Audio extracted: {audio_path}")
            return audio_path
        except subprocess.CalledProcessError as e:
            print(f"❌ Error extracting audio: {e.stderr}")
            raise


def download_video(url: str, output_dir: Optional[Path] = None) -> tuple[Path, str]:
    """
    Convenience function to download a video.

    Args:
        url: Video URL
        output_dir: Output directory (optional)

    Returns:
        Tuple of (video_path, video_id)
    """
    downloader = VideoDownloader(url, output_dir)
    video_path = downloader.download()
    return video_path, downloader.video_id
