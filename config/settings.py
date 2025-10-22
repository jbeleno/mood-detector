"""
Application configuration and constants.

This module contains all configuration parameters, thresholds, and constants
used throughout the Mood Detector application. Centralized configuration
allows for easy tuning and maintenance.
"""

from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass(frozen=True)
class CameraConfig:
    """Camera capture configuration parameters."""

    width: int = 1280
    height: int = 720
    fps: int = 30
    device_index: int = 0


@dataclass(frozen=True)
class DetectionThresholds:
    """Emotion detection threshold values.

    These values have been calibrated for optimal precision and are used
    to determine when specific emotions are detected.

    Attributes:
        smile_threshold: Minimum mouth curve value for smile detection.
        frown_threshold: Maximum (negative) mouth curve for sadness detection.
        mouth_open_threshold: Minimum mouth opening for expressions.
        eyebrow_raise_threshold: Eyebrow position threshold for emotion detection.
        min_confidence_score: Minimum score to consider emotion significant.
    """

    smile_threshold: float = 0.015
    frown_threshold: float = -0.012
    mouth_open_threshold: float = 0.025
    eyebrow_raise_threshold: float = 0.008
    min_confidence_score: float = 0.3


@dataclass(frozen=True)
class EmotionConfig:
    """Emotion-related configuration and display settings.

    Defines colors, emojis, and visual representations for each emotion.
    """

    # BGR color format for OpenCV
    colors: Dict[str, Tuple[int, int, int]] = None
    bg_colors: Dict[str, Tuple[int, int, int, int]] = None
    emojis: Dict[str, str] = None

    def __post_init__(self):
        """Initialize default emotion configuration values."""
        if self.colors is None:
            object.__setattr__(
                self,
                "colors",
                {
                    "Happy": (34, 197, 94),  # Modern green
                    "Sad": (59, 130, 246),  # Soft blue
                    "Angry": (239, 68, 68),  # Vibrant red
                },
            )

        if self.bg_colors is None:
            object.__setattr__(
                self,
                "bg_colors",
                {
                    "Happy": (34, 197, 94, 30),
                    "Sad": (59, 130, 246, 30),
                    "Angry": (239, 68, 68, 30),
                },
            )

        if self.emojis is None:
            object.__setattr__(
                self,
                "emojis",
                {
                    "Happy": "😊",
                    "Sad": "😢",
                    "Angry": "😠",
                },
            )


@dataclass(frozen=True)
class UIConfig:
    """User interface configuration parameters."""

    main_panel_width: int = 450
    main_panel_height: int = 280
    stats_panel_width: int = 300
    stats_panel_height: int = 200
    confidence_bar_width: int = 200
    confidence_bar_height: int = 20
    overlay_alpha: float = 0.8
    stats_alpha: float = 0.9


@dataclass(frozen=True)
class MediaPipeConfig:
    """MediaPipe Face Mesh configuration."""

    static_image_mode: bool = False
    max_num_faces: int = 1
    refine_landmarks: bool = True
    min_detection_confidence: float = 0.7
    min_tracking_confidence: float = 0.7


@dataclass(frozen=True)
class HistoryConfig:
    """Configuration for temporal smoothing and history tracking."""

    emotion_history_length: int = 15
    confidence_history_length: int = 100
    emotion_timeline_length: int = 50
    temporal_smoothing_frames: int = 3
    dominant_emotion_frames: int = 5


# Global application configuration instance
APP_CONFIG = {
    "camera": CameraConfig(),
    "thresholds": DetectionThresholds(),
    "emotions": EmotionConfig(),
    "ui": UIConfig(),
    "mediapipe": MediaPipeConfig(),
    "history": HistoryConfig(),
}

