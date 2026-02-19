"""
Report generator for video analysis results.
"""
import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from jinja2 import Template

from .config import Config


class ReportGenerator:
    """Generate analysis reports in HTML and Markdown formats."""

    def __init__(self, work_dir: Path, video_id: str):
        """
        Initialize report generator.

        Args:
            work_dir: Working directory
            video_id: Video identifier
        """
        self.work_dir = work_dir
        self.video_id = video_id
        self.reports_dir = work_dir / "reports"
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def generate_all(self, analysis_data: Dict[str, Any]) -> Dict[str, Path]:
        """
        Generate all report formats.

        Args:
            analysis_data: Complete analysis data

        Returns:
            Dictionary mapping report type to output path
        """
        reports = {}

        # Generate HTML report
        if Config.GENERATE_HTML_REPORT:
            html_path = self.generate_html_report(analysis_data)
            reports["html"] = html_path

        # Generate Markdown report
        if Config.GENERATE_MARKDOWN_REPORT:
            md_path = self.generate_markdown_report(analysis_data)
            reports["markdown"] = md_path

        return reports

    def generate_html_report(self, analysis_data: Dict[str, Any]) -> Path:
        """
        Generate HTML interactive report.

        Args:
            analysis_data: Complete analysis data

        Returns:
            Path to generated HTML report
        """
        print(f"📊 Generating HTML report...")

        # Load template
        template_path = Path(__file__).parent.parent / "templates" / "analysis_report.html"

        if template_path.exists():
            with open(template_path, "r", encoding="utf-8") as f:
                template = Template(f.read())
        else:
            # Use built-in template
            template = Template(self._get_default_html_template())

        # Prepare template variables
        context = self._prepare_template_context(analysis_data)

        # Render report
        html_content = template.render(**context)

        # Save report
        output_path = self.reports_dir / "analysis_report.html"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"✅ HTML report saved to {output_path}")
        return output_path

    def generate_markdown_report(self, analysis_data: Dict[str, Any]) -> Path:
        """
        Generate Markdown report.

        Args:
            analysis_data: Complete analysis data

        Returns:
            Path to generated Markdown report
        """
        print(f"📝 Generating Markdown report...")

        md_content = self._generate_markdown_content(analysis_data)

        # Save report
        output_path = self.reports_dir / "analysis_report.md"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(md_content)

        print(f"✅ Markdown report saved to {output_path}")
        return output_path

    def _prepare_template_context(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare context variables for template rendering.

        Args:
            analysis_data: Complete analysis data

        Returns:
            Template context
        """
        return {
            "video_id": self.video_id,
            "generation_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": analysis_data
        }

    def _generate_markdown_content(self, analysis_data: Dict[str, Any]) -> str:
        """
        Generate Markdown report content.

        Args:
            analysis_data: Complete analysis data

        Returns:
            Markdown content
        """
        lines = []

        # Title
        lines.append(f"# 《{self.video_id}》深度心理学分析报告\n")

        # Metadata
        lines.append("## 📊 基本信息\n")
        lines.append(f"- 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"- 视频ID：{self.video_id}\n")

        # Characters
        if "characters" in analysis_data:
            lines.append("## 👥 角色立体画像\n")
            for char in analysis_data["characters"].get("characters", []):
                lines.append(f"### {char['name']}")
                lines.append(f"- **外貌特征**: {char.get('appearance', 'N/A')}")
                lines.append(f"- **性格特质**: {', '.join(char.get('personality', []))}")
                lines.append(f"- **角色定位**: {char.get('role', 'N/A')}")
                lines.append(f"- **出场次数**: {char.get('frame_count', 0)}\n")

        # Psychology
        if "psychology" in analysis_data:
            lines.append("## 🧠 心理状态分析\n")
            psychology = analysis_data["psychology"]
            for char_id, psych_data in psychology.items():
                lines.append(f"### 角色 {char_id}")
                lines.append(f"- **性格特质**: {', '.join(psych_data.get('personality_traits', []))}")
                lines.append(f"- **内心冲突**: {', '.join(psych_data.get('inner_conflicts', []))}")
                lines.append(f"- **动机**: {psych_data.get('motivations', 'N/A')}\n")

        # Shots
        if "shots" in analysis_data:
            lines.append("## 🎬 镜头语言分析\n")
            shot_stats = analysis_data["shots"].get("shot_analysis", {}).get("statistics", {})
            lines.append(f"- **镜头类型分布**: {shot_stats.get('shot_types', {})}")
            lines.append(f"- **拍摄角度**: {shot_stats.get('angles', {})}")
            lines.append(f"- **运镜方式**: {shot_stats.get('movements', {})}\n")

        # Plot predictions
        if "plot" in analysis_data:
            lines.append("## 💡 剧情预测与创作建议\n")
            plot = analysis_data["plot"]
            lines.append(f"- **类型**: {plot.get('genre', 'N/A')}")
            lines.append(f"- **核心冲突**: {plot.get('central_conflict', 'N/A')}")
            lines.append(f"- **主题**: {', '.join(plot.get('themes', []))}\n")

        return "\n".join(lines)

    def _get_default_html_template(self) -> str:
        """Get default HTML template."""
        return """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>视频深度分析报告 - {{ video_id }}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: #0f0f1e;
            color: #e0e0e0;
            line-height: 1.6;
        }
        .container { max-width: 1400px; margin: 0 auto; padding: 20px; }
        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 40px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        h1 { font-size: 2.5em; margin-bottom: 10px; }
        .metadata { opacity: 0.9; }
        .section {
            background: #1a1a2e;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        h2 { color: #667eea; margin-bottom: 20px; border-bottom: 2px solid #667eea; padding-bottom: 10px; }
        h3 { color: #764ba2; margin: 20px 0 10px; }
        .card {
            background: #252540;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 15px;
            border-left: 4px solid #667eea;
        }
        .chart-container {
            height: 300px;
            margin: 20px 0;
        }
        .tag {
            display: inline-block;
            background: #667eea;
            padding: 4px 12px;
            border-radius: 15px;
            margin: 4px;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>《{{ video_id }}》深度心理学分析报告</h1>
            <div class="metadata">
                生成时间：{{ generation_time }}
            </div>
        </header>

        {% if data.characters %}
        <section class="section">
            <h2>👥 角色立体画像</h2>
            {% for char in data.characters.get('characters', []) %}
            <div class="card">
                <h3>{{ char.name }}</h3>
                <p><strong>外貌特征:</strong> {{ char.appearance }}</p>
                <p><strong>性格特质:</strong>
                    {% for trait in char.personality %}
                    <span class="tag">{{ trait }}</span>
                    {% endfor %}
                </p>
                <p><strong>角色定位:</strong> {{ char.role }}</p>
                <p><strong>出场次数:</strong> {{ char.frame_count }}</p>
            </div>
            {% endfor %}
        </section>
        {% endif %}

        {% if data.shots %}
        <section class="section">
            <h2>🎬 镜头语言分析</h2>
            <div class="chart-container">
                <canvas id="shotChart"></canvas>
            </div>
        </section>
        {% endif %}

        {% if data.psychology %}
        <section class="section">
            <h2>🧠 心理状态分析</h2>
            {% for char_id, psych in data.psychology.items() %}
            <div class="card">
                <h3>角色 {{ char_id }}</h3>
                <p><strong>性格特质:</strong>
                    {% for trait in psych.personality_traits %}
                    <span class="tag">{{ trait }}</span>
                    {% endfor %}
                </p>
                <p><strong>内心冲突:</strong>
                    {% for conflict in psych.inner_conflicts %}
                    <span class="tag">{{ conflict }}</span>
                    {% endfor %}
                </p>
            </div>
            {% endfor %}
        </section>
        {% endif %}

        {% if data.plot %}
        <section class="section">
            <h2>💡 剧情预测与创作建议</h2>
            <div class="card">
                <h3>类型与主题</h3>
                <p><strong>类型:</strong> {{ data.plot.get('genre', 'N/A') }}</p>
                <p><strong>核心冲突:</strong> {{ data.plot.get('central_conflict', 'N/A') }}</p>
                <p><strong>主题:</strong>
                    {% for theme in data.plot.get('themes', []) %}
                    <span class="tag">{{ theme }}</span>
                    {% endfor %}
                </p>
            </div>
        </section>
        {% endif %}
    </div>

    <script>
        {% if data.shots %}
        const shotData = {{ data.shots.shot_analysis.statistics | tojson }};
        const ctx = document.getElementById('shotChart').getContext('2d');
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: Object.keys(shotData.shot_types || {}),
                datasets: [{
                    label: '镜头类型',
                    data: Object.values(shotData.shot_types || {}),
                    backgroundColor: 'rgba(102, 126, 234, 0.8)'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { labels: { color: '#e0e0e0' } }
                },
                scales: {
                    y: { ticks: { color: '#e0e0e0' } },
                    x: { ticks: { color: '#e0e0e0' } }
                }
            }
        });
        {% endif %}
    </script>
</body>
</html>"""


def generate_reports(analysis_data: Dict[str, Any],
                   work_dir: Path,
                   video_id: str) -> Dict[str, Path]:
    """
    Convenience function to generate all reports.

    Args:
        analysis_data: Complete analysis data
        work_dir: Working directory
        video_id: Video identifier

    Returns:
        Dictionary mapping report type to output path
    """
    generator = ReportGenerator(work_dir, video_id)
    return generator.generate_all(analysis_data)
