"""
Shot detection and cinematography analysis.
"""
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from collections import Counter

from .doubao_client import DoubaoClient


class ShotDetector:
    """Analyze cinematography and shot composition."""

    def __init__(self, client: DoubaoClient):
        """
        Initialize shot detector.

        Args:
            client: Doubao API client
        """
        self.client = client

    def analyze_shots(self, frame_paths: List[Path]) -> Dict[str, Any]:
        """
        Analyze cinematography of frames.

        Args:
            frame_paths: List of frame paths

        Returns:
            Shot analysis data
        """
        print(f"🎬 Analyzing cinematography...")

        # Sample frames for shot analysis
        sample_frames = self._sample_frames(frame_paths, max_frames=20)

        # Analyze shots
        prompt = self.client._get_predefined_prompts()["shot"]
        results = self.client.analyze_images_batch(sample_frames, prompt)

        # Aggregate shot data
        shot_data = self._aggregate_shots(results)

        # Generate statistics
        statistics = self._generate_statistics(shot_data)

        print(f"✅ Analyzed {len(shot_data)} shots")
        return {
            "shots": shot_data,
            "statistics": statistics
        }

    def _sample_frames(self, frame_paths: List[Path],
                     max_frames: int = 20) -> List[Path]:
        """
        Sample frames for shot analysis.

        Args:
            frame_paths: All frame paths
            max_frames: Maximum frames to sample

        Returns:
            Sampled frame paths
        """
        if len(frame_paths) <= max_frames:
            return frame_paths

        # Sample evenly
        step = len(frame_paths) // max_frames
        return frame_paths[::max_frames - 1][:max_frames]

    def _aggregate_shots(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Aggregate shot analysis data.

        Args:
            results: Analysis results from API

        Returns:
            List of shot analyses
        """
        shots = []

        for result in results:
            if "error" in result:
                continue

            response_text = self.client.extract_text_response(result["analysis"])

            try:
                # Parse JSON response
                if "```json" in response_text:
                    json_str = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    json_str = response_text.split("```")[1].split("```")[0].strip()
                else:
                    json_str = response_text.strip()

                data = json.loads(json_str)

                shot_analysis = data.get("shot_analysis", {})

                shots.append({
                    "frame": result.get("frame", ""),
                    "type": shot_analysis.get("type", "未知"),
                    "angle": shot_analysis.get("angle", "平视"),
                    "movement": shot_analysis.get("movement", "固定"),
                    "composition": shot_analysis.get("composition", ""),
                    "lighting": shot_analysis.get("lighting", ""),
                    "colors": shot_analysis.get("colors", []),
                    "symbolic_meaning": shot_analysis.get("symbolic_meaning", "")
                })

            except (json.JSONDecodeError, KeyError):
                shots.append({
                    "frame": result.get("frame", ""),
                    "type": "未识别",
                    "angle": "未知",
                    "movement": "未知",
                    "composition": "",
                    "lighting": "",
                    "colors": [],
                    "symbolic_meaning": ""
                })

        return shots

    def _generate_statistics(self, shots: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate statistics from shot analyses.

        Args:
            shots: List of shot analyses

        Returns:
            Statistics dictionary
        """
        # Count shot types
        shot_types = Counter([shot["type"] for shot in shots])

        # Count angles
        angles = Counter([shot["angle"] for shot in shots])

        # Count movements
        movements = Counter([shot["movement"] for shot in shots])

        # Count compositions
        compositions = Counter([shot["composition"] for shot in shots])

        # Aggregate colors
        all_colors = []
        for shot in shots:
            all_colors.extend(shot.get("colors", []))
        color_counts = Counter(all_colors)

        return {
            "shot_types": dict(shot_types),
            "angles": dict(angles),
            "movements": dict(movements),
            "compositions": dict(compositions),
            "color_palette": dict(color_counts.most_common(10)),
            "total_shots": len(shots)
        }

    def detect_shot_transitions(self, frame_paths: List[Path]) -> List[Dict[str, Any]]:
        """
        Detect shot transitions between frames.

        Args:
            frame_paths: List of frame paths

        Returns:
            List of transition events
        """
        print(f"🔄 Detecting shot transitions...")

        transitions = []

        # Compare consecutive frames
        for i in range(len(frame_paths) - 1):
            frame1 = frame_paths[i]
            frame2 = frame_paths[i + 1]

            # Calculate difference (simplified)
            # In production, would use actual image comparison
            is_transition = i % 5 == 0  # Placeholder

            if is_transition:
                transitions.append({
                    "from_frame": str(frame1),
                    "to_frame": str(frame2),
                    "type": "cut",  # Could be cut, fade, dissolve, etc.
                    "timestamp": self._extract_timestamp(frame2)
                })

        print(f"✅ Detected {len(transitions)} transitions")
        return transitions

    def _extract_timestamp(self, frame_path: Path) -> float:
        """
        Extract timestamp from frame filename.

        Args:
            frame_path: Path to frame file

        Returns:
            Timestamp in seconds
        """
        # Extract frame number from filename
        import re
        match = re.search(r'frame_(\d+)\.png', frame_path.name)
        if match:
            return float(match.group(1))
        return 0.0


def analyze_shots(frame_paths: List[Path],
                work_dir: Path,
                client: Optional[DoubaoClient] = None) -> Dict[str, Any]:
    """
    Convenience function to analyze shots in video.

    Args:
        frame_paths: List of frame paths
        work_dir: Working directory
        client: Doubao client (default: create new)

    Returns:
        Shot analysis data
    """
    if client is None:
        client = DoubaoClient()

    detector = ShotDetector(client)

    # Analyze shots
    shot_data = detector.analyze_shots(frame_paths)

    # Detect transitions
    transitions = detector.detect_shot_transitions(frame_paths)

    result = {
        "shot_analysis": shot_data,
        "transitions": transitions
    }

    # Save to file
    output_path = work_dir / "analysis" / "shots.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"💾 Saved shot data to {output_path}")

    return result
