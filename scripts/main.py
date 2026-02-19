"""
Main entry point for video psychoanalysis.
"""
import argparse
import sys
from pathlib import Path

from .config import Config
from .video_downloader import VideoDownloader
from .frame_extractor import FrameExtractor
from .doubao_client import DoubaoClient
from .character_tracker import track_characters
from .emotion_analyzer import analyze_emotions
from .shot_detector import analyze_shots
from .audio_analyzer import analyze_audio
from .report_generator import generate_reports


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Video Psychoanalysis - AI-powered video analysis tool"
    )

    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("--url", help="Video URL to analyze")
    input_group.add_argument("--video", help="Path to local video file")
    input_group.add_argument("--batch", help="Path to file containing URLs (one per line)")

    # Options
    parser.add_argument("--output", help="Output directory", default=None)
    parser.add_argument("--no-audio", help="Skip audio transcription", action="store_true")
    parser.add_argument("--no-html", help="Skip HTML report generation", action="store_true")
    parser.add_argument("--no-markdown", help="Skip Markdown report generation", action="store_true")

    args = parser.parse_args()

    try:
        # Validate configuration
        Config.validate()

        # Batch mode
        if args.batch:
            from .batch_analyzer import batch_analyze
            batch_analyze([args.batch])
            return 0

        # Single video mode
        # Get video path
        if args.url:
            print(f"📥 Downloading video from: {args.url}")
            downloader = VideoDownloader(args.url, args.output)
            video_path = downloader.download()
            video_id = downloader.video_id
            work_dir = downloader.output_dir
        else:
            video_path = Path(args.video)
            video_id = video_path.stem
            work_dir = Path(args.output) if args.output else Config.get_work_dir(video_id)
            work_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n{'='*60}")
        print(f"🎬 Analyzing video: {video_id}")
        print(f"{'='*60}\n")

        # Step 1: Extract audio
        print(f"[1/6] Extracting audio...")
        if args.url:
            audio_path = downloader.extract_audio()
        else:
            audio_path = work_dir / "source" / "audio.mp3"
            # Need to extract audio from local video
            import subprocess
            subprocess.run([
                "ffmpeg", "-i", str(video_path), "-vn",
                "-acodec", "libmp3lame", "-q:a", "2", "-y",
                str(audio_path)
            ], capture_output=True, check=True)

        # Step 2: Extract frames
        print(f"[2/6] Extracting frames...")
        frame_extractor = FrameExtractor(video_path, work_dir)
        frame_paths = frame_extractor.extract()

        # Step 3: Analyze characters
        print(f"[3/6] Analyzing characters...")
        client = DoubaoClient()
        character_data = track_characters(frame_paths, work_dir, client)

        # Step 4: Analyze emotions
        print(f"[4/6] Analyzing emotions...")
        emotion_data = analyze_emotions(
            frame_paths,
            character_data["characters"],
            work_dir,
            client
        )

        # Step 5: Analyze shots
        print(f"[5/6] Analyzing shots...")
        shot_data = analyze_shots(frame_paths, work_dir, client)

        # Step 6: Analyze audio
        if not args.no_audio and Config.ENABLE_AUDIO_TRANSCRIPTION:
            print(f"[6/7] Analyzing audio...")
            audio_data = analyze_audio(audio_path, work_dir)
        else:
            audio_data = {}
            print(f"[6/6] Skipping audio analysis")

        # Step 7: Generate reports
        print(f"Generating reports...")
        analysis_data = {
            "characters": character_data,
            "psychology": emotion_data.get("psychology", {}),
            "expressions": emotion_data.get("expressions", {}),
            "shots": shot_data,
            "audio": audio_data
        }

        # Override report generation settings
        original_html = Config.GENERATE_HTML_REPORT
        original_md = Config.GENERATE_MARKDOWN_REPORT
        if args.no_html:
            Config.GENERATE_HTML_REPORT = False
        if args.no_markdown:
            Config.GENERATE_MARKDOWN_REPORT = False

        reports = generate_reports(analysis_data, work_dir, video_id)

        # Restore settings
        Config.GENERATE_HTML_REPORT = original_html
        Config.GENERATE_MARKDOWN_REPORT = original_md

        # Print summary
        print(f"\n{'='*60}")
        print(f"✅ Analysis complete!")
        print(f"{'='*60}\n")

        print(f"📁 Working directory: {work_dir}")
        print(f"\n📊 Reports:")
        for report_type, report_path in reports.items():
            print(f"   {report_type.upper()}: {report_path}")

        print(f"\n👥 Characters: {len(character_data['characters'])}")
        print(f"🖼️  Frames: {len(frame_paths)}")
        print(f"🎬 Shots: {shot_data['shot_analysis']['statistics']['total_shots']}")

        print(f"\n💡 Tip: Open the HTML report for interactive visualizations")

        return 0

    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        return 1
    except KeyboardInterrupt:
        print(f"\n⚠️  Analysis interrupted by user")
        return 130
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
