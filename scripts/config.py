"""
Configuration management for video psychoanalysis skill.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration class for video analysis."""

    # Doubao API Configuration
    DOUBAO_API_KEY = os.getenv("DOUBAO_API_KEY", "")
    DOUBAO_BASE_URL = os.getenv("DOUBAO_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
    DOUBAO_MODEL = os.getenv("DOUBAO_MODEL", "doubao-seed-2.0-pro")

    # Video Processing Configuration
    VIDEO_WORK_DIR = Path(os.getenv("VIDEO_WORK_DIR", "~/Videos/Analysis")).expanduser()
    FRAME_EXTRACTION_FPS = int(os.getenv("FRAME_EXTRACTION_FPS", "1"))
    MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", "5"))

    # Analysis Configuration
    SCENE_THRESHOLD = float(os.getenv("SCENE_THRESHOLD", "0.4"))
    ENABLE_FACE_DETECTION = os.getenv("ENABLE_FACE_DETECTION", "true").lower() == "true"
    ENABLE_AUDIO_TRANSCRIPTION = os.getenv("ENABLE_AUDIO_TRANSCRIPTION", "true").lower() == "true"

    # Output Configuration
    GENERATE_HTML_REPORT = os.getenv("GENERATE_HTML_REPORT", "true").lower() == "true"
    GENERATE_MARKDOWN_REPORT = os.getenv("GENERATE_MARKDOWN_REPORT", "true").lower() == "true"

    # Directory Structure
    @classmethod
    def get_work_dir(cls, video_id: str) -> Path:
        """Get working directory for a specific video."""
        work_dir = cls.VIDEO_WORK_DIR / video_id
        work_dir.mkdir(parents=True, exist_ok=True)
        return work_dir

    @classmethod
    def ensure_directories(cls, work_dir: Path):
        """Create all necessary subdirectories."""
        directories = [
            work_dir / "source",
            work_dir / "frames",
            work_dir / "analysis",
            work_dir / "transcripts",
            work_dir / "reports"
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def validate(cls):
        """Validate configuration."""
        if not cls.DOUBAO_API_KEY:
            raise ValueError("DOUBAO_API_KEY is not set. Please configure it in .env file.")
