"""
Batch analyzer for processing multiple videos.
"""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import List, Dict, Any, Optional
import json

from .video_downloader import VideoDownloader
from .frame_extractor import FrameExtractor
from .doubao_client import DoubaoClient
from .character_tracker import track_characters
from .emotion_analyzer import analyze_emotions
from .shot_detector import analyze_shots
from .audio_analyzer import analyze_audio
from .report_generator import generate_reports
from .config import Config


class BatchAnalyzer:
    """Analyze multiple videos in parallel."""

    def __init__(self, max_workers: int = 3):
        """
        Initialize batch analyzer.

        Args:
            max_workers: Maximum number of parallel videos to process
        """
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.queue = []

    def add_video(self, url: str) -> str:
        """
        Add video to analysis queue.

        Args:
            url: Video URL

        Returns:
            Video ID
        """
        video_id = VideoDownloader.get_video_id(url)
        self.queue.append({
            "url": url,
            "video_id": video_id,
            "status": "pending",
            "progress": 0,
            "result": None
        })
        print(f"➕ Added video {video_id} to queue")
        return video_id

    def add_videos(self, url_list: List[str]) -> List[str]:
        """
        Add multiple videos to queue.

        Args:
            url_list: List of video URLs

        Returns:
            List of video IDs
        """
        video_ids = []
        for url in url_list:
            video_id = self.add_video(url)
            video_ids.append(video_id)
        return video_ids

    def add_videos_from_file(self, file_path: Path) -> List[str]:
        """
        Add videos from a file (one URL per line).

        Args:
            file_path: Path to file containing URLs

        Returns:
            List of video IDs
        """
        with open(file_path, "r", encoding="utf-8") as f:
            urls = [line.strip() for line in f if line.strip()]
        return self.add_videos(urls)

    async def process_all(self) -> List[Dict[str, Any]]:
        """
        Process all videos in the queue.

        Returns:
            List of analysis results
        """
        print(f"🔄 Processing {len(self.queue)} videos with {self.max_workers} workers...")

        loop = asyncio.get_event_loop()

        tasks = [
            loop.run_in_executor(
                self.executor,
                self.analyze_single_video,
                video_data
            )
            for video_data in self.queue
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Update queue with results
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.queue[i]["status"] = "failed"
                self.queue[i]["error"] = str(result)
            else:
                self.queue[i]["status"] = "completed"
                self.queue[i]["result"] = result

        # Print summary
        completed = sum(1 for v in self.queue if v["status"] == "completed")
        failed = sum(1 for v in self.queue if v["status"] == "failed")
        print(f"\n✅ Batch processing complete:")
        print(f"   Completed: {completed}/{len(self.queue)}")
        print(f"   Failed: {failed}/{len(self.queue)}")

        return results

    def analyze_single_video(self, video_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a single video.

        Args:
            video_data: Video data dict with url and video_id

        Returns:
            Analysis result
        """
        url = video_data["url"]
        video_id = video_data["video_id"]

        print(f"\n{'='*60}")
        print(f"🎬 Analyzing video: {video_id}")
        print(f"{'='*60}\n")

        try:
            # Step 1: Download video
            print(f"[1/7] Downloading video...")
            downloader = VideoDownloader(url)
            video_path = downloader.download()
            work_dir = downloader.output_dir
            video_data["progress"] = 14

            # Step 2: Extract audio (optional)
            print(f"[2/7] Extracting audio...")
            audio_path = downloader.extract_audio()
            video_data["progress"] = 28

            # Step 3: Extract frames
            print(f"[3/7] Extracting frames...")
            frame_extractor = FrameExtractor(video_path, work_dir)
            frame_paths = frame_extractor.extract()
            video_data["progress"] = 42

            # Step 4: Analyze characters
            print(f"[4/7] Analyzing characters...")
            client = DoubaoClient()
            character_data = track_characters(frame_paths, work_dir, client)
            video_data["progress"] = 56

            # Step 5: Analyze emotions
            print(f"[5/7] Analyzing emotions...")
            emotion_data = analyze_emotions(
                frame_paths,
                character_data["characters"],
                work_dir,
                client
            )
            video_data["progress"] = 70

            # Step 6: Analyze shots
            print(f"[6/7] Analyzing shots...")
            shot_data = analyze_shots(frame_paths, work_dir, client)
            video_data["progress"] = 84

            # Step 7: Analyze audio (optional)
            if Config.ENABLE_AUDIO_TRANSCRIPTION:
                print(f"[7/8] Analyzing audio...")
                audio_data = analyze_audio(audio_path, work_dir)
            else:
                audio_data = {}
            video_data["progress"] = 92

            # Step 8: Generate reports
            print(f"[8/8] Generating reports...")
            analysis_data = {
                "characters": character_data,
                "psychology": emotion_data.get("psychology", {}),
                "expressions": emotion_data.get("expressions", {}),
                "shots": shot_data,
                "audio": audio_data
            }

            reports = generate_reports(analysis_data, work_dir, video_id)
            video_data["progress"] = 100

            result = {
                "video_id": video_id,
                "url": url,
                "work_dir": str(work_dir),
                "reports": {k: str(v) for k, v in reports.items()},
                "analysis_data": analysis_data
            }

            print(f"\n✅ Analysis complete for {video_id}")
            return result

        except Exception as e:
            print(f"\n❌ Error analyzing {video_id}: {e}")
            raise

    def generate_comparison_report(self, output_path: Optional[Path] = None) -> Path:
        """
        Generate comparison report for all analyzed videos.

        Args:
            output_path: Output path (default: work_dir/comparison_report.html)

        Returns:
            Path to comparison report
        """
        print(f"📊 Generating comparison report...")

        if output_path is None:
            output_path = Config.VIDEO_WORK_DIR / "comparison_report.html"

        # Aggregate data from all completed videos
        completed = [v for v in self.queue if v["status"] == "completed"]

        if not completed:
            print("⚠️  No completed videos to compare")
            return output_path

        # Generate comparison HTML
        html_content = self._generate_comparison_html(completed)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"✅ Comparison report saved to {output_path}")
        return output_path

    def _generate_comparison_html(self, completed: List[Dict[str, Any]]) -> str:
        """Generate HTML for comparison report."""
        lines = []
        lines.append("<!DOCTYPE html>")
        lines.append("<html><head>")
        lines.append("<meta charset='UTF-8'>")
        lines.append("<title>批量分析对比报告</title>")
        lines.append("<style>")
        lines.append("body { font-family: Arial, sans-serif; margin: 20px; background: #1a1a1a; color: #e0e0e0; }")
        lines.append(".video-card { background: #2a2a2a; padding: 20px; margin: 10px 0; border-radius: 8px; }")
        lines.append(".video-id { font-size: 1.5em; color: #667eea; margin-bottom: 10px; }")
        lines.append(".stat { display: inline-block; margin: 5px 15px 5px 0; }")
        lines.append(".label { color: #888; }")
        lines.append("</style>")
        lines.append("</head><body>")
        lines.append("<h1>批量分析对比报告</h1>")
        lines.append(f"<p>分析视频数量: {len(completed)}</p>")

        for video_data in completed:
            result = video_data["result"]
            lines.append("<div class='video-card'>")
            lines.append(f"<div class='video-id'>{result['video_id']}</div>")

            if "analysis_data" in result:
                data = result["analysis_data"]

                # Character count
                char_count = len(data.get("characters", {}).get("characters", []))
                lines.append(f"<div class='stat'><span class='label'>角色数量:</span> {char_count}</div>")

                # Shot count
                shot_count = data.get("shots", {}).get("shot_analysis", {}).get("statistics", {}).get("total_shots", 0)
                lines.append(f"<div class='stat'><span class='label'>镜头数量:</span> {shot_count}</div>")

            lines.append(f"<div><a href='{result['reports'].get('html', '#')}' style='color: #667eea;'>查看详细报告</a></div>")
            lines.append("</div>")

        lines.append("</body></html>")

        return "\n".join(lines)

    def get_queue_status(self) -> List[Dict[str, Any]]:
        """
        Get current queue status.

        Returns:
            List of video data with status
        """
        return self.queue.copy()


def batch_analyze(urls: List[str], max_workers: int = 3) -> List[Dict[str, Any]]:
    """
    Convenience function for batch analysis.

    Args:
        urls: List of video URLs
        max_workers: Maximum parallel workers

    Returns:
        List of analysis results
    """
    analyzer = BatchAnalyzer(max_workers=max_workers)
    analyzer.add_videos(urls)

    # Run async processing
    loop = asyncio.get_event_loop()
    results = loop.run_until_complete(analyzer.process_all())

    # Generate comparison report
    analyzer.generate_comparison_report()

    return results
