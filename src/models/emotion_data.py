"""Data structures for emotion detection results and session statistics."""

import time
from dataclasses import dataclass, field
from typing import Dict

EMOTIONS = ("Neutral", "Happy", "Sad", "Angry")


@dataclass
class FacialMetrics:
    """Expression scores (0 to 1), averaged over the left and right side of the face.

    Attributes:
        smile: How much the mouth corners are pulled into a smile.
        frown: How much the mouth corners are pulled down.
        brow_down: How much the eyebrows are lowered.
    """

    smile: float = 0.0
    frown: float = 0.0
    brow_down: float = 0.0

    def to_dict(self) -> Dict[str, float]:
        return {"smile": self.smile, "frown": self.frown, "brow_down": self.brow_down}


@dataclass
class EmotionResult:
    """Result of emotion detection for a single frame.

    Attributes:
        emotion: One of ``EMOTIONS``.
        confidence: Score of that emotion (0 to 1).
        emotion_scores: Score of every emotion.
        metrics: Facial metrics of the current frame.
        timestamp: Time when the emotion was detected.
    """

    emotion: str
    confidence: float
    emotion_scores: Dict[str, float]
    metrics: FacialMetrics
    timestamp: float = field(default_factory=time.time)

    def __post_init__(self):
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be between 0 and 1, got {self.confidence}")

        if self.emotion not in self.emotion_scores:
            raise ValueError(f"Detected emotion '{self.emotion}' not in emotion_scores")


def _empty_counts() -> Dict[str, int]:
    return dict.fromkeys(EMOTIONS, 0)


@dataclass
class SessionStatistics:
    """Statistics of a detection session.

    Attributes:
        emotion_counts: Frames with a face, per emotion.
        session_start_time: Timestamp when the session started.
        total_frames: Total number of frames processed.
    """

    emotion_counts: Dict[str, int] = field(default_factory=_empty_counts)
    session_start_time: float = field(default_factory=time.time)
    total_frames: int = 0

    def increment_emotion(self, emotion: str) -> None:
        if emotion in self.emotion_counts:
            self.emotion_counts[emotion] += 1

    def get_session_duration(self) -> float:
        return time.time() - self.session_start_time

    def get_total_detections(self) -> int:
        return sum(self.emotion_counts.values())

    def get_emotion_percentage(self, emotion: str) -> float:
        total = self.get_total_detections()
        if total == 0:
            return 0.0
        return (self.emotion_counts.get(emotion, 0) / total) * 100

    def get_average_fps(self) -> float:
        duration = self.get_session_duration()
        if duration == 0:
            return 0.0
        return self.total_frames / duration

    def reset(self) -> None:
        self.emotion_counts = _empty_counts()
        self.session_start_time = time.time()
        self.total_frames = 0
