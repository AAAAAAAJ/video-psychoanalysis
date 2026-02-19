"""
Video Psychoanalysis Skill
AI-powered video analysis tool for psychology and cinematography.
"""

__version__ = "1.0.0"

from .config import Config
from .video_downloader import VideoDownloader
from .frame_extractor import FrameExtractor
from .doubao_client import DoubaoClient
from .character_tracker import CharacterTracker
from .emotion_analyzer import EmotionAnalyzer
from .shot_detector import ShotDetector
from .audio_analyzer import AudioAnalyzer
from .report_generator import ReportGenerator
from .batch_analyzer import BatchAnalyzer

__all__ = [
    "Config",
    "VideoDownloader",
    "FrameExtractor",
    "DoubaoClient",
    "CharacterTracker",
    "EmotionAnalyzer",
    "ShotDetector",
    "AudioAnalyzer",
    "ReportGenerator",
    "BatchAnalyzer"
]
