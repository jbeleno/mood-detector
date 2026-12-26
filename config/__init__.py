"""Configuration package for the Mood Detector application."""

from config.settings import (
    APP_CONFIG,
    CameraConfig,
    DetectionThresholds,
    EmotionConfig,
    UIConfig,
)

__all__ = [
    "CameraConfig",
    "DetectionThresholds",
    "EmotionConfig",
    "UIConfig",
    "APP_CONFIG",
]

