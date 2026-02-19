"""
Frame extractor with scene detection and face detection.
"""
import subprocess
import re
from pathlib import Path
from typing import List, Optional
import cv2
import numpy as np

from .config import Config


class FrameExtractor:
    """Extract key frames from video with scene and face detection."""

    def __init__(self, video_path: Path, work_dir: Path):
        """
        Initialize frame extractor.

        Args:
            video_path: Path to video file
            work_dir: Working directory for output
        """
        self.video_path = video_path
        self.work_dir = work_dir
        self.frames_dir = work_dir / "frames"
        self.frames_dir.mkdir(parents=True, exist_ok=True)

    def get_video_info(self) -> dict:
        """
        Get video information using ffprobe.

        Returns:
            Dictionary with duration, fps, width, height
        """
        cmd = [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate",
            "-show_entries", "format=duration",
            "-of", "json",
            str(self.video_path)
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            import json
            info = json.loads(result.stdout)

            stream = info.get('streams', [{}])[0]
            format_info = info.get('format', {})

            fps_str = stream.get('r_frame_rate', '25/1')
            num, den = map(int, fps_str.split('/'))
            fps = num / den

            return {
                'duration': float(format_info.get('duration', 0)),
                'fps': fps,
                'width': int(stream.get('width', 0)),
                'height': int(stream.get('height', 0))
            }
        except (subprocess.CalledProcessError, json.JSONDecodeError, KeyError) as e:
            print(f"❌ Error getting video info: {e}")
            return {'duration': 0, 'fps': 25, 'width': 1920, 'height': 1080}

    def extract_frames_scene_detection(self) -> List[Path]:
        """
        Extract frames using scene detection.

        This method extracts frames at scene changes and at regular intervals.

        Returns:
            List of extracted frame paths
        """
        print(f"🖼️  Extracting key frames...")
        video_info = self.get_video_info()
        duration = video_info['duration']

        # Scene detection filter for FFmpeg
        output_pattern = str(self.frames_dir / "frame_%04d.png")

        # Scene detection: detect scene changes + sample every second
        filter_complex = f"""
        select='gt(scene,{Config.SCENE_THRESHOLD})+eq(n\\,0)*or(eq(n\\,0),eq(mod(n\\,{int(Config.FRAME_EXTRACTION_FPS * video_info['fps'])}),0))',
        scale=1280:-2
        """

        cmd = [
            "ffmpeg",
            "-i", str(self.video_path),
            "-vf", filter_complex,
            "-vsync", "vfr",
            "-frame_pts", "1",
            "-y",
            output_pattern
        ]

        try:
            subprocess.run(cmd, capture_output=True, check=True)
        except subprocess.CalledProcessError as e:
            print(f"❌ Error extracting frames: {e.stderr}")
            raise

        # Get list of extracted frames
        frame_paths = sorted(self.frames_dir.glob("frame_*.png"))

        print(f"✅ Extracted {len(frame_paths)} frames")
        return frame_paths

    def filter_by_brightness(self, frames: List[Path],
                           min_brightness: float = 20,
                           max_brightness: float = 240) -> List[Path]:
        """
        Filter out frames that are too dark or too bright.

        Args:
            frames: List of frame paths
            min_brightness: Minimum average brightness (0-255)
            max_brightness: Maximum average brightness (0-255)

        Returns:
            Filtered list of frame paths
        """
        print(f"🔍 Filtering frames by brightness...")
        filtered = []

        for frame_path in frames:
            img = cv2.imread(str(frame_path))
            if img is None:
                continue

            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            avg_brightness = gray.mean()

            if min_brightness <= avg_brightness <= max_brightness:
                filtered.append(frame_path)

        removed = len(frames) - len(filtered)
        if removed > 0:
            print(f"   Removed {removed} dark/bright frames")

        return filtered

    def filter_by_face_detection(self, frames: List[Path]) -> List[Path]:
        """
        Prioritize frames that contain faces.

        Args:
            frames: List of frame paths

        Returns:
            Prioritized list of frame paths (faces first, then others)
        """
        if not Config.ENABLE_FACE_DETECTION:
            return frames

        print(f"👤 Detecting faces in frames...")

        # Load face detector (use Haar cascade for simplicity)
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

        frames_with_faces = []
        frames_without_faces = []

        for frame_path in frames:
            img = cv2.imread(str(frame_path))
            if img is None:
                continue

            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )

            if len(faces) > 0:
                frames_with_faces.append((frame_path, len(faces)))
            else:
                frames_without_faces.append(frame_path)

        # Sort by number of faces
        frames_with_faces.sort(key=lambda x: x[1], reverse=True)
        prioritized = [f[0] for f in frames_with_faces] + frames_without_faces

        print(f"   Found faces in {len(frames_with_faces)} frames")
        return prioritized

    def extract(self) -> List[Path]:
        """
        Extract and filter key frames.

        Returns:
            List of filtered frame paths
        """
        # Extract frames with scene detection
        frames = self.extract_frames_scene_detection()

        # Filter by brightness
        frames = self.filter_by_brightness(frames)

        # Prioritize frames with faces
        frames = self.filter_by_face_detection(frames)

        return frames

    def get_frame_timestamp(self, frame_path: Path) -> float:
        """
        Extract timestamp from frame filename.

        Args:
            frame_path: Path to frame file

        Returns:
            Timestamp in seconds
        """
        # Extract frame number from filename (e.g., frame_0001.png)
        match = re.search(r'frame_(\d+)\.png', frame_path.name)
        if match:
            frame_num = int(match.group(1))
            # Assuming 1 fps extraction
            return float(frame_num)
        return 0.0


def extract_frames(video_path: Path, work_dir: Path) -> List[Path]:
    """
    Convenience function to extract frames from video.

    Args:
        video_path: Path to video file
        work_dir: Working directory

    Returns:
        List of extracted frame paths
    """
    extractor = FrameExtractor(video_path, work_dir)
    return extractor.extract()
