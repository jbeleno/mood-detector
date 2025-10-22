#!/usr/bin/env python3
"""
Advanced Mood State Detector - Main Entry Point

This is the main entry point for the emotion detection application.
It initializes and runs the MoodDetector with proper error handling.

Usage:
    python main.py

Requirements:
    - Python 3.8+
    - OpenCV
    - MediaPipe
    - NumPy
    - Connected webcam

Author: Your Name
Version: 2.0.0
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core import MoodDetector


def main() -> int:
    """Main application entry point.

    Initializes the MoodDetector and runs the detection loop.
    Handles exceptions gracefully and returns appropriate exit codes.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    try:
        print("🚀 Initializing Advanced Mood State Detector...")
        detector = MoodDetector()
        detector.run()
        return 0

    except KeyboardInterrupt:
        print("\n⚠️  Application interrupted by user")
        return 0

    except RuntimeError as e:
        print(f"\n❌ Runtime error: {e}")
        print("💡 Make sure your camera is connected and working")
        return 1

    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        print("💡 Please check your installation and dependencies")
        return 1

    finally:
        print("👋 Program finished")


if __name__ == "__main__":
    sys.exit(main())

