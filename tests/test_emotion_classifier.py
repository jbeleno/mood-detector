import pytest

from src.models.emotion_data import FacialMetrics
from src.services.emotion_classifier import EmotionClassifier


@pytest.mark.parametrize(
    ("metrics", "expected"),
    [
        (FacialMetrics(mouth_curve=0.4), "Happy"),
        (FacialMetrics(mouth_curve=-0.4), "Sad"),
        (FacialMetrics(eyebrow_position=-0.5), "Angry"),
    ],
)
def test_dominant_metric_decides_the_emotion(metrics, expected):
    result = EmotionClassifier().classify_emotion(metrics)

    assert result.emotion == expected
    assert result.confidence == 1.0


def test_face_without_any_signal_gets_the_low_confidence_fallback():
    result = EmotionClassifier().classify_emotion(FacialMetrics())

    assert result.emotion == "Angry"
    assert result.confidence == pytest.approx(0.4)


def test_confidence_is_damped_when_the_emotion_changes():
    classifier = EmotionClassifier()
    for _ in range(3):
        classifier.classify_emotion(FacialMetrics(mouth_curve=0.4))

    changed = classifier.classify_emotion(FacialMetrics(mouth_curve=-0.4))

    assert changed.emotion == "Sad"
    assert changed.confidence == pytest.approx(0.7 * 0.6 + 1.0 * 0.4)


def test_reset_history_drops_the_smoothing():
    classifier = EmotionClassifier()
    for _ in range(5):
        classifier.classify_emotion(FacialMetrics(mouth_curve=0.4))
    classifier.reset_history()

    assert classifier.get_dominant_emotion() is None
    assert classifier.classify_emotion(FacialMetrics(mouth_curve=-0.4)).confidence == 1.0
