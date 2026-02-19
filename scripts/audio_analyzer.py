"""
Audio analysis using Whisper for transcription and emotion detection.
"""
import json
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional, List

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

from .config import Config


class AudioAnalyzer:
    """Analyze audio from video using Whisper."""

    def __init__(self, audio_path: Path):
        """
        Initialize audio analyzer.

        Args:
            audio_path: Path to audio file
        """
        self.audio_path = audio_path

        if not WHISPER_AVAILABLE:
            print("⚠️  Whisper not available. Install with: pip install openai-whisper")

        if not Config.ENABLE_AUDIO_TRANSCRIPTION:
            print("ℹ️  Audio transcription is disabled")

    def transcribe(self, model_size: str = "base") -> Dict[str, Any]:
        """
        Transcribe audio using Whisper.

        Args:
            model_size: Whisper model size (tiny/base/small/medium/large)

        Returns:
            Transcription data with segments and timing
        """
        if not WHISPER_AVAILABLE:
            return {"error": "Whisper not available"}

        if not Config.ENABLE_AUDIO_TRANSCRIPTION:
            return {"error": "Audio transcription disabled"}

        print(f"🎙️  Transcribing audio with Whisper ({model_size} model)...")

        try:
            # Load Whisper model
            model = whisper.load_model(model_size)

            # Transcribe
            result = model.transcribe(
                str(self.audio_path),
                language="zh",  # Chinese by default
                task="transcribe",
                word_timestamps=True
            )

            # Extract segments
            segments = []
            for segment in result["segments"]:
                segments.append({
                    "start": segment["start"],
                    "end": segment["end"],
                    "text": segment["text"].strip(),
                    "words": segment.get("words", [])
                })

            transcription_data = {
                "text": result["text"],
                "language": result.get("language", "zh"),
                "duration": result.get("duration", 0),
                "segments": segments
            }

            print(f"✅ Transcription complete: {len(segments)} segments")
            return transcription_data

        except Exception as e:
            print(f"❌ Error transcribing audio: {e}")
            return {"error": str(e)}

    def detect_speakers(self, transcription: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Detect different speakers (simplified).

        Note: This is a simplified version. For production, use
        a dedicated speaker diarization model like pyannote.audio.

        Args:
            transcription: Transcription data

        Returns:
            List of speaker segments
        """
        print(f"👤 Detecting speakers...")

        # Simplified: assume one speaker
        # In production, would use speaker diarization
        speakers = []

        for segment in transcription.get("segments", []):
            speakers.append({
                "speaker": "speaker_1",
                "start": segment["start"],
                "end": segment["end"],
                "text": segment["text"]
            })

        print(f"✅ Detected 1 speaker (simplified)")
        return speakers

    def analyze_emotions_in_speech(self, transcription: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze emotions in speech (simplified).

        Args:
            transcription: Transcription data

        Returns:
            Emotion analysis data
        """
        print(f"😊 Analyzing emotions in speech...")

        # Simplified emotion detection based on keywords
        # In production, would use audio feature analysis
        emotion_keywords = {
            "joy": ["开心", "快乐", "高兴", "哈哈", "棒", "好"],
            "sadness": ["难过", "悲伤", "哭", "伤心", "痛苦"],
            "anger": ["生气", "愤怒", "火", "讨厌"],
            "fear": ["害怕", "恐惧", "吓", "恐慌"],
            "surprise": ["惊讶", "意外", "哇", "天哪"]
        }

        segments = transcription.get("segments", [])
        emotion_timeline = []

        for segment in segments:
            text = segment["text"]
            segment_emotions = []

            for emotion, keywords in emotion_keywords.items():
                if any(keyword in text for keyword in keywords):
                    segment_emotions.append(emotion)

            emotion_timeline.append({
                "start": segment["start"],
                "end": segment["end"],
                "emotions": segment_emotions if segment_emotions else ["neutral"],
                "text": text
            })

        return {
            "emotion_timeline": emotion_timeline
        }

    def analyze_audio_features(self) -> Dict[str, Any]:
        """
        Analyze audio features using FFmpeg.

        Returns:
            Audio feature data
        """
        print(f"🎼 Analyzing audio features...")

        # Use FFmpeg to extract audio stats
        cmd = [
            "ffmpeg",
            "-i", str(self.audio_path),
            "-af", "astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-",
            "-f", "null",
            "-"
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True)

            # Simplified feature extraction
            # In production, would parse actual FFmpeg output
            features = {
                "has_audio": True,
                "estimated_quality": "medium",
                "channels": 2,
                "notes": "Audio feature analysis is simplified"
            }

            print(f"✅ Audio features analyzed")
            return features

        except Exception as e:
            print(f"❌ Error analyzing audio features: {e}")
            return {"error": str(e)}


def analyze_audio(audio_path: Path,
                work_dir: Path,
                transcribe: bool = True) -> Dict[str, Any]:
    """
    Convenience function to analyze audio.

    Args:
        audio_path: Path to audio file
        work_dir: Working directory
        transcribe: Whether to transcribe audio

    Returns:
        Audio analysis data
    """
    analyzer = AudioAnalyzer(audio_path)

    result = {}

    # Transcribe if enabled
    if transcribe:
        transcription = analyzer.transcribe()
        result["transcription"] = transcription

        # Detect speakers
        if "error" not in transcription:
            speakers = analyzer.detect_speakers(transcription)
            result["speakers"] = speakers

            # Analyze emotions
            emotions = analyzer.analyze_emotions_in_speech(transcription)
            result["speech_emotions"] = emotions

    # Analyze audio features
    features = analyzer.analyze_audio_features()
    result["audio_features"] = features

    # Save to file
    output_path = work_dir / "transcripts" / "audio_analysis.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    # Also save plain text transcript
    if "transcription" in result and "error" not in result["transcription"]:
        text_path = work_dir / "transcripts" / "dialogue.txt"
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(result["transcription"]["text"])
        print(f"💾 Saved dialogue to {text_path}")

    print(f"💾 Saved audio analysis to {output_path}")

    return result
