"""Build script for lotto-analyzer exe"""

import subprocess
import shutil
from pathlib import Path

# 프로젝트 루트
ROOT = Path(__file__).parent
DIST_DIR = ROOT / "dist"
BUILD_DIR = ROOT / "build"


def clean():
    """이전 빌드 파일 삭제"""
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    print("Clean complete")


def install_deps():
    """의존성 설치"""
    print("Dependencies already installed (pyinstaller globally)")


def build():
    """exe 빌드"""
    print("Building exe...")

    cmd = [
        "pyinstaller",
        "--onefile",
        "--noconsole",
        "--name",
        "lotto-analyzer",
        "--add-data",
        f"src{';' if __import__('sys').platform == 'win32' else ':'}src",
        "--hidden-import",
        "pandas",
        "--hidden-import",
        "numpy",
        "--hidden-import",
        "matplotlib",
        "--hidden-import",
        "PIL",
        "--hidden-import",
        "requests",
        "--collect-all",
        "matplotlib",
        "--collect-all",
        "PIL",
        "main.py",
    ]

    subprocess.run(cmd, cwd=ROOT)
    print("Build complete!")


def main():
    clean()
    install_deps()
    build()

    # 결과 확인
    exe_path = DIST_DIR / "lotto-analyzer.exe"
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"\n Success! Exe created: {exe_path}")
        print(f"  Size: {size_mb:.1f} MB")
    else:
        print("\n Build failed!")


if __name__ == "__main__":
    main()
