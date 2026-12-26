"""Emotion classification from facial metrics, with temporal smoothing."""

from collections import deque
from typing import Dict

from config.settings import APP_CONFIG
from src.models.emotion_data import EmotionResult, FacialMetrics


class EmotionClassifier:
    """Picks the emotion whose blendshape clears its threshold, Neutral otherwise.

    Scores are averaged over the last frames, and the label only changes once
    the new one has held for several frames in a row.
    """

    def __init__(self):
        self.thresholds = APP_CONFIG["thresholds"]
        self.history_config = APP_CONFIG["history"]
        self.history: deque = deque(maxlen=self.history_config.smoothing_window)
        self.reset_history()

    def classify_emotion(self, metrics: FacialMetrics) -> EmotionResult:
        """Classify the face of the current frame, taking recent frames into account."""
        self.history.append(metrics)
        average = FacialMetrics(
            **{
                name: sum(frame.to_dict()[name] for frame in self.history) / len(self.history)
                for name in metrics.to_dict()
            }
        )
        scores = self._calculate_emotion_scores(average)
        self._update_label(self._pick(average))

        return EmotionResult(
            emotion=self.current_emotion,
            confidence=scores[self.current_emotion],
            emotion_scores=scores,
            metrics=metrics,
        )

    def _calculate_emotion_scores(self, metrics: FacialMetrics) -> Dict[str, float]:
        scores = {"Happy": metrics.smile, "Sad": metrics.frown, "Angry": metrics.brow_down}
        scores = {name: min(1.0, max(0.0, score)) for name, score in scores.items()}
        scores["Neutral"] = 1.0 - max(scores.values())
        return scores

    def _pick(self, metrics: FacialMetrics) -> str:
        """Return the emotion that exceeds its threshold by the widest ratio."""
        scores = self._calculate_emotion_scores(metrics)
        thresholds = {
            "Happy": self.thresholds.smile_threshold,
            "Sad": self.thresholds.frown_threshold,
            "Angry": self.thresholds.brow_down_threshold,
        }
        over = {
            name: scores[name] / limit
            for name, limit in thresholds.items()
            if scores[name] >= limit
        }
        # Smiling and laughing lower the brows too, so a smile rules out anger.
        if "Happy" in over:
            over.pop("Angry", None)
        return max(over, key=over.get) if over else "Neutral"

    def _update_label(self, candidate: str) -> None:
        if self.current_emotion is None:
            self.current_emotion = candidate
        if candidate == self.current_emotion:
            self._pending, self._pending_frames = None, 0
            return

        self._pending_frames = self._pending_frames + 1 if candidate == self._pending else 1
        self._pending = candidate
        if self._pending_frames >= self.history_config.label_hold_frames:
            self.current_emotion = candidate
            self._pending, self._pending_frames = None, 0

    def reset_history(self) -> None:
        """Forget previous frames, so the next one is classified on its own."""
        self.history.clear()
        self.current_emotion = None
        self._pending = None
        self._pending_frames = 0
