"""
Data models and structures for emotion detection.

This module defines dataclasses and TypedDicts for representing emotion
detection results, facial metrics, and session statistics.
"""

import time
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class FacialMetrics:
    """Facial feature measurements extracted from landmarks.

    Attributes:
        mouth_curve: Normalized mouth curvature value (-1 to 1).
            Positive values indicate smile, negative indicate frown.
        mouth_openness: Normalized mouth opening value (0 to 1).
        eyebrow_position: Normalized eyebrow position (-1 to 1).
            Negative values indicate lowered eyebrows, positive raised.
        eye_openness: Normalized eye opening value (0 to 1).
    """

    mouth_curve: float = 0.0
    mouth_openness: float = 0.0
    eyebrow_position: float = 0.0
    eye_openness: float = 0.0

    def to_dict(self) -> Dict[str, float]:
        """Convert metrics to dictionary format.

        Returns:
            Dictionary containing all facial metrics.
        """
        return {
            "mouth_curve": self.mouth_curve,
            "mouth_openness": self.mouth_openness,
            "eyebrow_position": self.eyebrow_position,
            "eye_openness": self.eye_openness,
        }


@dataclass
class EmotionResult:
    """Result of emotion detection for a single frame.

    Attributes:
        emotion: Detected emotion name (e.g., "Happy", "Sad", "Angry").
        confidence: Confidence score for the detected emotion (0 to 1).
        emotion_scores: Dictionary mapping each emotion to its score.
        metrics: Facial metrics used for emotion detection.
        timestamp: Time when the emotion was detected.
    """

    emotion: str
    confidence: float
    emotion_scores: Dict[str, float]
    metrics: FacialMetrics
    timestamp: float = field(default_factory=time.time)

    def __post_init__(self):
        """Validate emotion result data after initialization."""
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(
                f"Confidence must be between 0 and 1, got {self.confidence}"
            )

        if self.emotion not in self.emotion_scores:
            raise ValueError(
                f"Detected emotion '{self.emotion}' not in emotion_scores"
            )


@dataclass
class SessionStatistics:
    """Statistics for an emotion detection session.

    Tracks emotion counts, session duration, and other metrics
    across the entire detection session.

    Attributes:
        emotion_counts: Dictionary mapping emotions to detection counts.
        session_start_time: Timestamp when session started.
        total_frames: Total number of frames processed.
    """

    emotion_counts: Dict[str, int] = field(
        default_factory=lambda: {"Happy": 0, "Sad": 0, "Angry": 0}
    )
    session_start_time: float = field(default_factory=time.time)
    total_frames: int = 0

    def increment_emotion(self, emotion: str) -> None:
        """Increment count for a specific emotion.

        Args:
            emotion: Name of the emotion to increment.
        """
        if emotion in self.emotion_counts:
            self.emotion_counts[emotion] += 1

    def get_session_duration(self) -> float:
        """Get total session duration in seconds.

        Returns:
            Session duration in seconds.
        """
        return time.time() - self.session_start_time

    def get_total_detections(self) -> int:
        """Get total number of emotion detections.

        Returns:
            Sum of all emotion detection counts.
        """
        return sum(self.emotion_counts.values())

    def get_emotion_percentage(self, emotion: str) -> float:
        """Get percentage for a specific emotion.

        Args:
            emotion: Name of the emotion.

        Returns:
            Percentage of total detections (0 to 100).
        """
        total = self.get_total_detections()
        if total == 0:
            return 0.0
        return (self.emotion_counts.get(emotion, 0) / total) * 100

    def get_average_fps(self) -> float:
        """Calculate average frames per second.

        Returns:
            Average FPS for the session.
        """
        duration = self.get_session_duration()
        if duration == 0:
            return 0.0
        return self.total_frames / duration

    def reset(self) -> None:
        """Reset all statistics to initial values."""
        self.emotion_counts = {"Happy": 0, "Sad": 0, "Angry": 0}
        self.session_start_time = time.time()
        self.total_frames = 0

