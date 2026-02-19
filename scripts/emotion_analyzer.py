"""
Emotion and expression analyzer for video frames.
"""
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from collections import defaultdict

from .doubao_client import DoubaoClient


class EmotionAnalyzer:
    """Analyze emotions and expressions in video frames."""

    def __init__(self, client: DoubaoClient):
        """
        Initialize emotion analyzer.

        Args:
            client: Doubao API client
        """
        self.client = client

    def analyze_emotions(self, frame_paths: List[Path],
                        characters: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze emotional journey of each character.

        Args:
            frame_paths: List of frame paths
            characters: List of character definitions

        Returns:
            Emotion analysis data
        """
        print(f"😊 Analyzing emotions...")

        # Sample frames for emotion analysis
        sample_frames = self._sample_key_frames(frame_paths, max_frames=15)

        # Analyze emotions
        prompt = self.client._get_predefined_prompts()["emotion"]
        results = self.client.analyze_images_batch(sample_frames, prompt)

        # Aggregate emotion data
        emotion_data = self._aggregate_emotions(results, characters)

        print(f"✅ Analyzed emotions for {len(characters)} characters")
        return emotion_data

    def _sample_key_frames(self, frame_paths: List[Path],
                          max_frames: int = 15) -> List[Path]:
        """
        Sample key frames for emotion analysis.

        Args:
            frame_paths: All frame paths
            max_frames: Maximum frames to sample

        Returns:
            Sampled frame paths
        """
        if len(frame_paths) <= max_frames:
            return frame_paths

        # Sample evenly, focusing on beginning, middle, end
        third = len(frame_paths) // 3
        samples = (
            frame_paths[:max_frames//3] +
            frame_paths[third:third+max_frames//3] +
            frame_paths[2*third:2*third+max_frames//3]
        )
        return samples[:max_frames]

    def _aggregate_emotions(self,
                           results: List[Dict[str, Any]],
                           characters: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate emotion data from multiple frames.

        Args:
            results: Analysis results
            characters: Character definitions

        Returns:
            Aggregated emotion data
        """
        psychology_data = {}

        for char in characters:
            char_id = char["id"]
            psychology_data[char_id] = {
                "emotional_journey": [],
                "personality_traits": char.get("personality", []),
                "inner_conflicts": [],
                "motivations": "",
                "defense_mechanisms": []
            }

        # Process analysis results
        for result in results:
            if "error" in result:
                continue

            response_text = self.client.extract_text_response(result["analysis"])
            frame_path = result.get("frame", "")

            try:
                # Parse JSON response
                if "```json" in response_text:
                    json_str = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    json_str = response_text.split("```")[1].split("```")[0].strip()
                else:
                    json_str = response_text.strip()

                data = json.loads(json_str)

                # Extract psychology data
                for char_id, psych_data in data.get("psychology", {}).items():
                    if char_id in psychology_data:
                        # Add emotional journey entries
                        for journey in psych_data.get("emotional_journey", []):
                            journey["frame"] = frame_path
                            psychology_data[char_id]["emotional_journey"].append(journey)

                        # Add personality traits
                        for trait in psych_data.get("personality_traits", []):
                            if trait not in psychology_data[char_id]["personality_traits"]:
                                psychology_data[char_id]["personality_traits"].append(trait)

                        # Add inner conflicts
                        for conflict in psych_data.get("inner_conflicts", []):
                            if conflict not in psychology_data[char_id]["inner_conflicts"]:
                                psychology_data[char_id]["inner_conflicts"].append(conflict)

                        # Set motivation
                        if psych_data.get("motivations"):
                            psychology_data[char_id]["motivations"] = psych_data["motivations"]

                        # Add defense mechanisms
                        for mechanism in psych_data.get("defense_mechanisms", []):
                            if mechanism not in psychology_data[char_id]["defense_mechanisms"]:
                                psychology_data[char_id]["defense_mechanisms"].append(mechanism)

            except (json.JSONDecodeError, KeyError):
                continue

        return psychology_data

    def analyze_expressions(self, frame_paths: List[Path],
                          characters: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze facial expressions in detail.

        Args:
            frame_paths: List of frame paths
            characters: List of character definitions

        Returns:
            Expression analysis data
        """
        print(f"😮 Analyzing facial expressions...")

        # Sample frames for expression analysis
        sample_frames = self._sample_key_frames(frame_paths, max_frames=10)

        # Analyze expressions
        prompt = self.client._get_predefined_prompts()["expression"]
        results = self.client.analyze_images_batch(sample_frames, prompt)

        # Aggregate expression data
        expression_data = self._aggregate_expressions(results, characters)

        print(f"✅ Analyzed expressions")
        return expression_data

    def _aggregate_expressions(self,
                             results: List[Dict[str, Any]],
                             characters: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate expression data from multiple frames.

        Args:
            results: Analysis results
            characters: Character definitions

        Returns:
            Aggregated expression data
        """
        frame_analyses = {}

        for result in results:
            if "error" in result:
                continue

            response_text = self.client.extract_text_response(result["analysis"])
            frame_path = Path(result.get("frame", "")).name

            try:
                # Parse JSON response
                if "```json" in response_text:
                    json_str = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    json_str = response_text.split("```")[1].split("```")[0].strip()
                else:
                    json_str = response_text.strip()

                data = json.loads(json_str)

                frame_analyses[frame_path] = {
                    "expressions": data.get("expressions", {}),
                    "frame_path": result.get("frame", "")
                }

            except (json.JSONDecodeError, KeyError):
                frame_analyses[frame_path] = {
                    "expressions": {},
                    "frame_path": result.get("frame", "")
                }

        return {"frame_analyses": frame_analyses}


def analyze_emotions(frame_paths: List[Path],
                   characters: List[Dict[str, Any]],
                   work_dir: Path,
                   client: Optional[DoubaoClient] = None) -> Dict[str, Any]:
    """
    Convenience function to analyze emotions in video.

    Args:
        frame_paths: List of frame paths
        characters: List of character definitions
        work_dir: Working directory
        client: Doubao client (default: create new)

    Returns:
        Emotion analysis data
    """
    if client is None:
        client = DoubaoClient()

    analyzer = EmotionAnalyzer(client)

    # Analyze emotions
    emotion_data = analyzer.analyze_emotions(frame_paths, characters)

    # Analyze expressions
    expression_data = analyzer.analyze_expressions(frame_paths, characters)

    result = {
        "psychology": emotion_data,
        "expressions": expression_data
    }

    # Save to file
    output_path = work_dir / "analysis" / "emotions.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"💾 Saved emotion data to {output_path}")

    return result
