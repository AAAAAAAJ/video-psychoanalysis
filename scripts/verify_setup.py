#!/usr/bin/env python3
"""
Setup verification script for video-psychoanalysis skill.
"""
import sys
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed."""
    print("🔍 检查Python依赖...")

    required_modules = [
        ("cv2", "opencv-python"),
        ("numpy", "numpy"),
        ("requests", "requests"),
        ("PIL", "pillow"),
        ("dotenv", "python-dotenv"),
    ]

    optional_modules = [
        ("whisper", "openai-whisper"),
        ("openai", "openai"),
        ("moviepy", "moviepy"),
        ("jinja2", "jinja2"),
        ("pandas", "pandas"),
    ]

    missing_required = []
    missing_optional = []

    for module_name, package_name in required_modules:
        try:
            __import__(module_name)
            print(f"  ✅ {package_name}")
        except ImportError:
            print(f"  ❌ {package_name} (必需)")
            missing_required.append(package_name)

    print("\n可选依赖:")
    for module_name, package_name in optional_modules:
        try:
            __import__(module_name)
            print(f"  ✅ {package_name}")
        except ImportError:
            print(f"  ⚠️  {package_name} (可选)")
            missing_optional.append(package_name)

    if missing_required:
        print(f"\n❌ 缺少必需依赖: {', '.join(missing_required)}")
        print("   请运行: pip install -r requirements.txt")
        return False

    if missing_optional:
        print(f"\n⚠️  缺少可选依赖: {', '.join(missing_optional)}")
        print("   某些功能可能不可用")

    return True

def check_system_tools():
    """Check if required system tools are installed."""
    print("\n🔍 检查系统工具...")

    import subprocess

    tools = [
        ("ffmpeg", "brew install ffmpeg" if sys.platform == "darwin" else "sudo apt install ffmpeg"),
        ("yt-dlp", "brew install yt-dlp" if sys.platform == "darwin" else "pip install yt-dlp"),
    ]

    missing = []

    for tool, install_cmd in tools:
        try:
            subprocess.run([tool, "-version"], capture_output=True, check=True)
            print(f"  ✅ {tool}")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"  ❌ {tool}")
            missing.append((tool, install_cmd))

    if missing:
        print(f"\n❌ 缺少系统工具:")
        for tool, cmd in missing:
            print(f"   {tool}: {cmd}")
        return False

    return True

def check_config():
    """Check if configuration is set up."""
    print("\n🔍 检查配置...")

    from dotenv import load_dotenv
    import os

    load_dotenv()

    if os.getenv("DOUBAO_API_KEY"):
        print("  ✅ DOUBAO_API_KEY 已配置")
        return True
    else:
        print("  ⚠️  DOUBAO_API_KEY 未配置")
        print("     请复制 .env.example 到 .env 并填入API密钥")
        return False

def check_structure():
    """Check if project structure is correct."""
    print("\n🔍 检查项目结构...")

    required_files = [
        "SKILL.md",
        "README.md",
        "VERSION",
        "requirements.txt",
        ".env.example",
        "scripts/__init__.py",
        "scripts/config.py",
        "scripts/main.py",
        "templates/analysis_report.html"
    ]

    all_exist = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path}")
            all_exist = False

    return all_exist

def main():
    """Run all checks."""
    print("="*60)
    print("视频深度分析 Skill - 环境检查")
    print("="*60)

    checks = [
        ("项目结构", check_structure),
        ("Python依赖", check_dependencies),
        ("系统工具", check_system_tools),
        ("配置文件", check_config),
    ]

    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n❌ {name}检查失败: {e}")
            results[name] = False

    print("\n" + "="*60)
    print("检查结果汇总")
    print("="*60)

    all_passed = True
    for name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False

    print("="*60)

    if all_passed:
        print("\n✅ 所有检查通过！可以开始使用了。")
        print("\n快速开始:")
        print("  python -m scripts.main --url 'https://www.bilibili.com/video/BV1xx411c7mD/'")
        return 0
    else:
        print("\n⚠️  部分检查未通过，请按照提示安装缺失的依赖。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
