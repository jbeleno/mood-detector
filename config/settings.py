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
    """Blendshape score (0 to 1) an expression must reach; below all of them is Neutral."""

    smile_threshold: float = 0.4
    frown_threshold: float = 0.4
    brow_down_threshold: float = 0.4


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
                    # BGR, the order OpenCV draws in
                    "Neutral": (160, 160, 160),
                    "Happy": (94, 197, 34),  # Modern green
                    "Sad": (246, 130, 59),  # Soft blue
                    "Angry": (68, 68, 239),  # Vibrant red
                },
            )

        if self.bg_colors is None:
            object.__setattr__(
                self,
                "bg_colors",
                {
                    "Neutral": (160, 160, 160, 30),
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
                    "Neutral": "😐",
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
    stats_panel_height: int = 230
    confidence_bar_width: int = 200
    confidence_bar_height: int = 20
    overlay_alpha: float = 0.8
    stats_alpha: float = 0.9


@dataclass(frozen=True)
class MediaPipeConfig:
    """MediaPipe Face Landmarker configuration."""

    max_num_faces: int = 1
    min_detection_confidence: float = 0.7
    min_tracking_confidence: float = 0.7


@dataclass(frozen=True)
class HistoryConfig:
    """Temporal smoothing, in frames."""

    smoothing_window: int = 10
    label_hold_frames: int = 5
    confidence_history_length: int = 100


# Global application configuration instance
APP_CONFIG = {
    "camera": CameraConfig(),
    "thresholds": DetectionThresholds(),
    "emotions": EmotionConfig(),
    "ui": UIConfig(),
    "mediapipe": MediaPipeConfig(),
    "history": HistoryConfig(),
}

