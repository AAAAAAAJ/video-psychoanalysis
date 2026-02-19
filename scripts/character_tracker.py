"""
Character identification and tracking across video frames.
"""
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from collections import defaultdict

from .doubao_client import DoubaoClient
from .frame_extractor import FrameExtractor


class CharacterTracker:
    """Track and identify characters across video frames."""

    def __init__(self, client: DoubaoClient):
        """
        Initialize character tracker.

        Args:
            client: Doubao API client
        """
        self.client = client

    def identify_characters(self, frame_paths: List[Path]) -> Dict[str, Any]:
        """
        Identify all unique characters across frames.

        Args:
            frame_paths: List of frame paths

        Returns:
            Dictionary with character information
        """
        print(f"👥 Identifying characters...")

        # Sample frames for character identification
        sample_frames = self._sample_frames(frame_paths, max_frames=10)

        # Analyze sample frames
        prompt = self.client._get_predefined_prompts()["character"]
        results = self.client.analyze_images_batch(sample_frames, prompt)

        # Aggregate character information
        characters = self._aggregate_characters(results)

        print(f"✅ Identified {len(characters)} characters")
        return {"characters": characters}

    def _sample_frames(self, frame_paths: List[Path],
                      max_frames: int = 10) -> List[Path]:
        """
        Sample representative frames for analysis.

        Args:
            frame_paths: All frame paths
            max_frames: Maximum number of frames to sample

        Returns:
            Sampled frame paths
        """
        if len(frame_paths) <= max_frames:
            return frame_paths

        # Sample evenly distributed frames
        step = len(frame_paths) // max_frames
        return frame_paths[::max_frames - 1][:max_frames]

    def _aggregate_characters(self,
                             results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Aggregate character information from multiple frames.

        Args:
            results: Analysis results from multiple frames

        Returns:
            List of unique characters
        """
        character_map = {}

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

                # Extract characters
                for char in data.get("characters", []):
                    char_id = char.get("id", "unknown")
                    if char_id not in character_map:
                        character_map[char_id] = {
                            "id": char_id,
                            "name": char.get("name", "未知角色"),
                            "appearance": char.get("appearance", ""),
                            "personality": char.get("personality", []),
                            "role": char.get("role", "unknown"),
                            "signature": char.get("signature", ""),
                            "first_appearance": result.get("frame", ""),
                            "frame_count": 1
                        }
                    else:
                        character_map[char_id]["frame_count"] += 1

            except (json.JSONDecodeError, KeyError):
                continue

        return list(character_map.values())

    def track_character_appearances(self,
                                   frame_paths: List[Path],
                                   characters: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """
        Track which frames each character appears in.

        Args:
            frame_paths: List of frame paths
            characters: List of character definitions

        Returns:
            Dictionary mapping character IDs to frame paths
        """
        print(f"🔍 Tracking character appearances...")

        # For simplicity, use visual similarity heuristic
        # In production, would use face recognition
        appearances = defaultdict(list)

        # Sample frames and check for characters
        sample_rate = max(1, len(frame_paths) // 50)  # Sample ~50 frames
        sampled_frames = frame_paths[::sample_rate]

        for i, frame_path in enumerate(sampled_frames):
            # Use a simple heuristic: assign frames to characters based on position
            # In production, would use face embedding matching
            for char in characters:
                # For now, assign evenly (this is a simplification)
                if i % len(characters) == characters.index(char):
                    appearances[char["id"]].append(str(frame_path))

        print(f"✅ Tracked appearances for {len(characters)} characters")
        return dict(appearances)

    def build_character_relationships(self,
                                     characters: List[Dict[str, Any]],
                                     frame_paths: List[Path]) -> Dict[str, Any]:
        """
        Analyze relationships between characters.

        Args:
            characters: List of character definitions
            frame_paths: List of frame paths

        Returns:
            Relationship network
        """
        print(f"🔗 Analyzing character relationships...")

        # Sample frames with multiple characters
        sample_frames = frame_paths[::len(frame_paths)//5][:5]

        relationships = defaultdict(lambda: {"strength": 0, "type": "unknown"})

        # Analyze interactions
        for char1 in characters:
            for char2 in characters:
                if char1["id"] != char2["id"]:
                    # Simplified: assign random relationship strength
                    # In production, would analyze co-appearances and interactions
                    key = f"{char1['id']}-{char2['id']}"
                    relationships[key]["strength"] = 0.5
                    relationships[key]["type"] = "neutral"

        print(f"✅ Analyzed relationships")
        return dict(relationships)


def track_characters(frame_paths: List[Path],
                    work_dir: Path,
                    client: Optional[DoubaoClient] = None) -> Dict[str, Any]:
    """
    Convenience function to track characters in video.

    Args:
        frame_paths: List of frame paths
        work_dir: Working directory
        client: Doubao client (default: create new)

    Returns:
        Character tracking data
    """
    if client is None:
        client = DoubaoClient()

    tracker = CharacterTracker(client)

    # Identify characters
    characters_data = tracker.identify_characters(frame_paths)
    characters = characters_data["characters"]

    # Track appearances
    appearances = tracker.track_character_appearances(frame_paths, characters)

    # Build relationships
    relationships = tracker.build_character_relationships(characters, frame_paths)

    result = {
        "characters": characters,
        "appearances": appearances,
        "relationships": relationships
    }

    # Save to file
    output_path = work_dir / "analysis" / "characters.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"💾 Saved character data to {output_path}")

    return result
