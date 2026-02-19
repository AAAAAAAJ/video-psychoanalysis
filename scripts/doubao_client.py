"""
Doubao API client for multimodal video analysis.
"""
import base64
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

from .config import Config


class DoubaoClient:
    """Client for Doubao-Seed-2.0 Pro multimodal API."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Doubao client.

        Args:
            api_key: API key (default: from Config)
        """
        self.api_key = api_key or Config.DOUBAO_API_KEY
        self.base_url = Config.DOUBAO_BASE_URL
        self.model = Config.DOUBAO_MODEL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        if not self.api_key:
            raise ValueError("Doubao API key not configured")

    def _encode_image(self, image_path: Path) -> str:
        """Encode image to base64."""
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode()

    def analyze_image(self, image_path: Path, prompt: str,
                     temperature: float = 0.3,
                     max_tokens: int = 2000) -> Dict[str, Any]:
        """
        Analyze a single image.

        Args:
            image_path: Path to image file
            prompt: Analysis prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response

        Returns:
            API response as dictionary
        """
        image_base64 = self._encode_image(image_path)

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_base64}"
                            }
                        },
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                }
            ],
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ API error for {image_path.name}: {e}")
            return {"error": str(e)}

    def analyze_images_batch(self, image_paths: List[Path], prompt: str,
                           max_workers: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Analyze multiple images in parallel.

        Args:
            image_paths: List of image paths
            prompt: Analysis prompt
            max_workers: Maximum parallel workers (default: from Config)

        Returns:
            List of analysis results
        """
        max_workers = max_workers or Config.MAX_CONCURRENT_REQUESTS
        results = []

        print(f"🤖 Analyzing {len(image_paths)} images with {max_workers} workers...")

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_path = {
                executor.submit(self.analyze_image, path, prompt): path
                for path in image_paths
            }

            for i, future in enumerate(as_completed(future_to_path), 1):
                path = future_to_path[future]
                try:
                    result = future.result()
                    results.append({
                        "frame": str(path),
                        "analysis": result
                    })
                    if i % 10 == 0:
                        print(f"   Progress: {i}/{len(image_paths)}")
                except Exception as e:
                    print(f"❌ Error analyzing {path.name}: {e}")
                    results.append({
                        "frame": str(path),
                        "error": str(e)
                    })

        print(f"✅ Analysis complete: {len(results)} results")
        return results

    def extract_text_response(self, response: Dict[str, Any]) -> str:
        """
        Extract text content from API response.

        Args:
            response: API response dictionary

        Returns:
            Extracted text content
        """
        if "error" in response:
            return f"Error: {response['error']}"

        try:
            return response["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return "Could not extract response"

    def analyze_with_json_response(self, image_path: Path, prompt: str) -> Dict[str, Any]:
        """
        Analyze image and parse JSON response.

        Args:
            image_path: Path to image file
            prompt: Analysis prompt (should request JSON output)

        Returns:
            Parsed JSON response
        """
        # Modify prompt to request JSON format
        json_prompt = f"{prompt}\n\nPlease respond in JSON format only."

        response = self.analyze_image(image_path, json_prompt)
        text_response = self.extract_text_response(response)

        try:
            # Try to extract JSON from response
            if "```json" in text_response:
                json_str = text_response.split("```json")[1].split("```")[0].strip()
            elif "```" in text_response:
                json_str = text_response.split("```")[1].split("```")[0].strip()
            else:
                json_str = text_response.strip()

            return json.loads(json_str)
        except json.JSONDecodeError:
            print(f"⚠️  Could not parse JSON response for {image_path.name}")
            return {"raw_response": text_response}

    def batch_analyze_frames(self, frame_paths: List[Path],
                           analysis_type: str) -> List[Dict[str, Any]]:
        """
        Batch analyze frames with predefined prompts.

        Args:
            frame_paths: List of frame paths
            analysis_type: Type of analysis (character/emotion/shot/etc)

        Returns:
            List of analysis results
        """
        prompts = self._get_predefined_prompts()
        prompt = prompts.get(analysis_type, prompts["general"])

        return self.analyze_images_batch(frame_paths, prompt)

    @staticmethod
    def _get_predefined_prompts() -> Dict[str, str]:
        """Get predefined prompts for different analysis types."""
        return {
            "character": """
分析这个视频中出现的所有角色，对每个角色提供：
1. 外貌特征（年龄、性别、穿着、发型）
2. 性格特征（通过表情、姿态、语言推断）
3. 角色定位（主角/配角/反派/旁观者）
4. 标志性动作或道具

请以JSON格式回复，格式如下：
{
  "characters": [
    {
      "id": "char_001",
      "name": "角色描述",
      "appearance": "外貌描述",
      "personality": ["特质1", "特质2"],
      "role": "角色定位",
      "signature": "标志性特征"
    }
  ]
}
""",

            "emotion": """
对视频中的每个角色进行深度心理分析：
1. 情感轨迹：标注情感变化的时间点和触发事件
2. 性格特质：基于行为推断5-8个核心特质
3. 内心冲突：识别矛盾的欲望或信念
4. 动机分析：表层动机和深层动机
5. 心理防御机制：投射、否认、升华等

请以JSON格式回复，格式如下：
{
  "psychology": {
    "char_001": {
      "emotional_journey": [{"timestamp": "00:12", "emotion": "好奇", "intensity": 0.7}],
      "personality_traits": ["谨慎", "果断"],
      "inner_conflicts": ["想要成功 vs 害怕失败"],
      "motivations": "渴望获得认可",
      "defense_mechanisms": ["投射", "升华"]
    }
  }
}
""",

            "expression": """
逐帧分析表情：
1. 主要情绪（快乐/悲伤/愤怒/恐惧/惊讶/厌恶/轻蔑）
2. 微表情（肌肉群的细微变化）
3. 眼神方向和焦点
4. 情绪真实性判断（区分真实情绪和表演）
5. 身体语言线索（姿态、手势、距离）

请以JSON格式回复，格式如下：
{
  "expressions": {
    "char_001": {
      "primary": "惊讶",
      "micro_expressions": ["眉毛上挑", "瞳孔放大"],
      "intensity": 0.9,
      "gaze_direction": "看向另一角色",
      "authenticity": "真实",
      "body_language": "身体前倾，表现出兴趣"
    }
  }
}
""",

            "shot": """
从电影摄影学角度分析这个镜头：
1. 景别（远景/全景/中景/近景/特写）
2. 拍摄角度（平视/仰视/俯视/荷兰角）
3. 运镜方式（固定/推拉/摇移/跟/升降）
4. 构图原则（三分法/黄金分割/对称/引导线）
5. 光线设计（光位/光质/光比/光影叙事）
6. 色彩方案（主色/辅色/色彩对比/色彩象征）
7. 镜头符号学意义（暗示了什么/强化了什么）

请以JSON格式回复，格式如下：
{
  "shot_analysis": {
    "type": "特写镜头",
    "angle": "平视",
    "movement": "缓慢推近",
    "composition": "三分法",
    "lighting": "侧光，营造戏剧性",
    "colors": ["深蓝", "暗红"],
    "symbolic_meaning": "突出角色的主导地位"
  }
}
""",

            "plot": """
基于以上分析，提供下一集的创作建议：
1. 预测当前剧情的核心主题和未解之谜
2. 设计3个可能的剧情反转（预期违背）
3. 规划每个角色的成长弧光
4. 建议情感节奏点（每5分钟一个情绪高峰）
5. 从电影语言角度给出具体拍摄建议
6. 确保符合类型片惯例，同时有创新点

请以JSON格式回复，格式如下：
{
  "plot_analysis": {
    "genre": "科幻悬疑",
    "central_conflict": "人类 vs AI的信任危机",
    "themes": ["身份认同", "技术伦理"],
    "unresolved_questions": ["问题1", "问题2"],
    "foreshadowing": ["伏笔1", "伏笔2"]
  },
  "next_episode": {
    "title_ideas": ["标题1", "标题2"],
    "plot_twists": ["反转1", "反转2"],
    "character_arcs": {
      "char_001": "从怀疑到接受"
    },
    "emotional_beats": ["00-10min: 铺垫", "10-20min: 发展"],
    "cinematography_suggestions": ["建议1", "建议2"]
  }
}
""",

            "general": """
请详细分析这个视频画面，包括：
1. 视觉元素（人物、场景、道具）
2. 情感氛围
3. 构图和色彩
4. 可能的叙事意义
"""
        }
