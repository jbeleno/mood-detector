import pytest

from src.models.emotion_data import FacialMetrics, SessionStatistics
from src.services.emotion_classifier import EmotionClassifier

SMILING = FacialMetrics(smile=0.8)
FROWNING = FacialMetrics(frown=0.7)
BROWS_DOWN = FacialMetrics(brow_down=0.6)


@pytest.mark.parametrize(
    ("metrics", "expected"),
    [
        (SMILING, "Happy"),
        (FROWNING, "Sad"),
        (BROWS_DOWN, "Angry"),
        (FacialMetrics(), "Neutral"),
        (FacialMetrics(smile=0.39, frown=0.39, brow_down=0.39), "Neutral"),
    ],
)
def test_expression_over_its_threshold_decides_the_emotion(metrics, expected):
    assert EmotionClassifier().classify_emotion(metrics).emotion == expected


def test_strongest_expression_wins():
    result = EmotionClassifier().classify_emotion(FacialMetrics(frown=0.5, brow_down=0.9))

    assert result.emotion == "Angry"
    assert result.confidence == pytest.approx(0.9)


def test_a_smile_with_lowered_brows_is_not_anger():
    result = EmotionClassifier().classify_emotion(FacialMetrics(smile=0.5, brow_down=0.9))

    assert result.emotion == "Happy"


def test_neutral_confidence_drops_as_an_expression_grows():
    result = EmotionClassifier().classify_emotion(FacialMetrics(smile=0.1))

    assert result.confidence == pytest.approx(0.9)


def test_one_odd_frame_does_not_change_the_label():
    classifier = EmotionClassifier()
    for _ in range(10):
        classifier.classify_emotion(SMILING)

    assert classifier.classify_emotion(BROWS_DOWN).emotion == "Happy"
    assert classifier.classify_emotion(SMILING).emotion == "Happy"


def test_scores_flickering_around_the_threshold_keep_one_label():
    classifier = EmotionClassifier()
    frames = [FacialMetrics(smile=s) for s in (0.5, 0.3) * 30]

    labels = {classifier.classify_emotion(frame).emotion for frame in frames}

    assert len(labels) == 1


def test_a_held_expression_changes_the_label():
    classifier = EmotionClassifier()
    for _ in range(10):
        classifier.classify_emotion(SMILING)

    labels = [classifier.classify_emotion(FROWNING).emotion for _ in range(20)]

    assert labels[0] == "Happy"
    assert labels[-1] == "Sad"


def test_reset_history_drops_the_smoothing():
    classifier = EmotionClassifier()
    for _ in range(10):
        classifier.classify_emotion(SMILING)
    classifier.reset_history()

    assert classifier.classify_emotion(FROWNING).emotion == "Sad"


def test_statistics_count_frames_per_emotion():
    statistics = SessionStatistics()
    for emotion in ("Happy", "Happy", "Happy", "Neutral"):
        statistics.increment_emotion(emotion)

    assert statistics.get_total_detections() == 4
    assert statistics.get_emotion_percentage("Happy") == 75
