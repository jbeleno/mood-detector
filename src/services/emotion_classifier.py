"""
Emotion classification service.

This module implements the emotion detection logic using facial metrics
and temporal smoothing algorithms.
"""

import numpy as np
from collections import deque
from typing import Dict, Tuple, List, Optional

from src.models.emotion_data import EmotionResult, FacialMetrics
from config.settings import APP_CONFIG


class EmotionClassifier:
    """Classifies emotions based on facial metrics.

    Uses a weighted scoring system to determine the most likely emotion
    from facial feature measurements. Implements temporal smoothing to
    reduce detection fluctuations.

    Attributes:
        thresholds: Detection threshold configuration.
        history: Recent emotion detection history for smoothing.
    """

    def __init__(self):
        """Initialize the EmotionClassifier with configuration."""
        self.thresholds = APP_CONFIG["thresholds"]
        self.history_config = APP_CONFIG["history"]

        # Emotion detection history for temporal smoothing
        self.emotion_history: deque = deque(
            maxlen=self.history_config.emotion_history_length
        )

    def classify_emotion(self, metrics: FacialMetrics) -> EmotionResult:
        """Classify emotion from facial metrics.

        Uses a multi-criteria weighted scoring system to determine the
        most probable emotion from the provided facial measurements.

        Args:
            metrics: Facial metrics measurements.

        Returns:
            EmotionResult containing detected emotion and confidence.
        """
        # Calculate scores for each emotion
        emotion_scores = self._calculate_emotion_scores(metrics)

        # Get emotion with highest score
        detected_emotion = max(emotion_scores, key=emotion_scores.get)
        confidence = emotion_scores[detected_emotion]

        # Apply temporal smoothing if history exists
        if len(self.emotion_history) > 0:
            confidence = self._apply_temporal_smoothing(
                detected_emotion, confidence
            )

        # Create result object
        result = EmotionResult(
            emotion=detected_emotion,
            confidence=confidence,
            emotion_scores=emotion_scores,
            metrics=metrics,
        )

        # Update history
        self._update_history(detected_emotion, confidence)

        return result

    def _calculate_emotion_scores(
        self, metrics: FacialMetrics
    ) -> Dict[str, float]:
        """Calculate weighted scores for all emotions.

        Args:
            metrics: Facial metrics to analyze.

        Returns:
            Dictionary mapping emotion names to their scores (0 to 1).
        """
        scores = {"Happy": 0.0, "Sad": 0.0, "Angry": 0.0}

        # ===== HAPPINESS DETECTION =====
        if metrics.mouth_curve > self.thresholds.smile_threshold:
            smile_score = min(
                1.0, metrics.mouth_curve / self.thresholds.smile_threshold
            )
            # Bonus for slightly open mouth (broad smile)
            if 0.1 < metrics.mouth_openness < 0.3:
                smile_score *= 1.2
            # Ensure score doesn't exceed 1.0
            scores["Happy"] = min(1.0, smile_score)

        # ===== SADNESS DETECTION =====
        if metrics.mouth_curve < self.thresholds.frown_threshold:
            frown_score = min(
                1.0, abs(metrics.mouth_curve) / abs(self.thresholds.frown_threshold)
            )
            # Bonus for lowered eyebrows
            if metrics.eyebrow_position < 0:
                frown_score *= 1.1
            # Ensure score doesn't exceed 1.0
            scores["Sad"] = min(1.0, frown_score)

        # ===== ANGER DETECTION =====
        if metrics.eyebrow_position < -self.thresholds.eyebrow_raise_threshold:
            anger_score = min(
                1.0,
                abs(metrics.eyebrow_position)
                / abs(self.thresholds.eyebrow_raise_threshold),
            )
            # Bonus for closed mouth (frown)
            if metrics.mouth_openness < 0.1:
                anger_score *= 1.1
            # Bonus for slight negative mouth curve
            if metrics.mouth_curve < 0:
                anger_score *= 1.05
            # Ensure score doesn't exceed 1.0
            scores["Angry"] = min(1.0, anger_score)

        # ===== FALLBACK FOR LOW CONFIDENCE =====
        max_score = max(scores.values())
        if max_score < self.thresholds.min_confidence_score:
            # Assign most probable base emotion
            if metrics.mouth_curve > 0:
                scores["Happy"] = 0.4
            elif metrics.eyebrow_position < 0:
                scores["Sad"] = 0.4
            else:
                scores["Angry"] = 0.4

        return scores

    def _apply_temporal_smoothing(
        self, current_emotion: str, current_confidence: float
    ) -> float:
        """Apply temporal smoothing to reduce fluctuations.

        Uses recent history to stabilize confidence values and reduce
        rapid switching between emotions.

        Args:
            current_emotion: Currently detected emotion.
            current_confidence: Confidence score for current emotion.

        Returns:
            Smoothed confidence value.
        """
        if len(self.emotion_history) < self.history_config.temporal_smoothing_frames:
            return current_confidence

        # Get recent detections
        recent_window = list(self.emotion_history)[
            -self.history_config.temporal_smoothing_frames :
        ]
        recent_emotions = [e[0] for e in recent_window]
        recent_confidences = [e[1] for e in recent_window]

        # Reduce confidence if current emotion differs from recent ones
        if current_emotion not in recent_emotions:
            current_confidence *= 0.7

        # Weighted average with recent history
        avg_recent_confidence = np.mean(recent_confidences)
        smoothed_confidence = current_confidence * 0.6 + avg_recent_confidence * 0.4

        return float(smoothed_confidence)

    def _update_history(self, emotion: str, confidence: float) -> None:
        """Update emotion detection history.

        Args:
            emotion: Detected emotion name.
            confidence: Confidence score.
        """
        import time

        self.emotion_history.append((emotion, confidence, time.time()))

    def get_dominant_emotion(self) -> Optional[Tuple[str, int]]:
        """Get the most frequent emotion from recent history.

        Analyzes recent detection history to determine the dominant emotion
        based on frequency.

        Returns:
            Tuple of (emotion_name, count) or None if insufficient history.
        """
        if len(self.emotion_history) < self.history_config.dominant_emotion_frames:
            return None

        # Get recent emotions
        recent_emotions = [
            e[0]
            for e in list(self.emotion_history)[
                -self.history_config.dominant_emotion_frames :
            ]
        ]

        # Count occurrences
        emotion_counts: Dict[str, int] = {}
        for emotion in recent_emotions:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1

        # Find most frequent
        dominant = max(emotion_counts, key=emotion_counts.get)
        return (dominant, emotion_counts[dominant])

    def reset_history(self) -> None:
        """Clear all emotion detection history."""
        self.emotion_history.clear()

