import numpy as np
import pytest

from mood.reader import ANSWERS, FACES, UNCLEAR, first_version, learn, names_in, table_of


@pytest.mark.parametrize(
    ("smile", "frown", "brow", "face"),
    [
        (0.8, 0, 0, "happy"),
        (0, 0.7, 0, "sad"),
        (0, 0, 0.6, "angry"),
        (0.39, 0.39, 0.39, "neutral"),
        (0, 0.5, 0.9, "angry"),
        (0.5, 0, 0.9, "happy"),
    ],
)
def test_the_rules_of_the_first_version(smile, frown, brow, face):
    assert first_version({"mouthSmile": smile, "mouthFrown": frown, "browDown": brow}) == face


def test_where_someone_looks_is_not_used():
    gestures = {"_neutral": 0.0, "browDown": 0.1, "eyeLookUp": 0.9, "jaw": 0.2, "jawOpen": 0.3}
    assert names_in(gestures) == ["browDown", "jawOpen"]


def test_it_learns_which_gesture_goes_with_each_face_and_when_to_doubt():
    names = ["browDown", "jawOpen", "mouthFrown", "mouthSmile"]
    pushed = ({"mouthSmile": 0.7}, {"mouthFrown": 0.5}, {"browDown": 0.6}, {}, {"jawOpen": 0.8})
    table = table_of([{**dict.fromkeys(names, 0.05), **one} for one in pushed] * 10, names)
    labels = np.array([*range(len(ANSWERS))] * 10)
    shares = learn(table, labels, names, held=1.0).shares(table[:5])
    assert shares.shape == (5, len(FACES))
    assert [FACES[i] for i in shares[:4].argmax(axis=1)] == list(FACES)
    assert (shares[:4].sum(axis=1) > 0.6).all()
    assert shares[UNCLEAR].sum() < 0.4


def test_the_most_common_face_does_not_win_for_being_common():
    labels = np.array([0] * 80 + [1, 2, 3, 4] * 5)
    shares = learn(np.zeros((100, 1)), labels, ["still"], held=1.0).shares(np.zeros((1, 1)))
    assert shares == pytest.approx(np.full((1, 4), 0.2), abs=0.01)


def test_a_gesture_that_never_changes_does_not_blow_up():
    table = np.column_stack([np.zeros(10), np.tile([0.1, 0.9], 5)])
    reader = learn(table, np.array([*range(len(ANSWERS))] * 2), ["still", "moves"], held=0.1)
    assert np.isfinite(reader.shares(table)).all()
