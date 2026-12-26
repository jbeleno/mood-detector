import numpy as np
import pytest

from mood.measures import balanced, by_face, interval, mixed, sure_limit


def test_the_common_face_does_not_hide_the_rest():
    truth = np.array([0] * 9 + [1])
    assert balanced(np.zeros(10, dtype=int), truth) == 0.5


def test_photos_of_one_author_count_together():
    truth = np.tile([0, 1], 50)
    said = np.where(np.arange(100) < 50, truth, 1 - truth)
    alone = interval(said, truth, np.arange(100).astype(str))
    together = interval(said, truth, np.repeat(np.arange(10), 10).astype(str))
    assert together[1] - together[0] > alone[1] - alone[0]


def test_the_limit_leaves_answers_that_are_right_often_enough():
    generator = np.random.default_rng(1)
    confidence = generator.uniform(0.25, 1, 2000)
    shares = np.column_stack([confidence, *[(1 - confidence) / 3] * 3])
    truth = np.where(generator.uniform(size=2000) < confidence, 0, 1)
    limit = sure_limit(shares, truth)
    assert (truth[confidence >= limit] == 0).mean() == pytest.approx(0.8, abs=0.01)


def test_if_it_is_never_right_it_never_answers():
    shares = np.tile([0.7, 0.1, 0.1, 0.1], (50, 1))
    assert sure_limit(shares, np.ones(50, dtype=int)) == 1.0


def test_a_few_lucky_answers_do_not_set_the_limit():
    shares = np.column_stack([np.linspace(0.9, 0.4, 100), *[np.full(100, 0.1)] * 3])
    assert sure_limit(shares, np.array([0] * 10 + [1] * 90)) == 1.0


def test_every_photo_ends_right_unsure_or_wrong():
    said, sure = np.array([0, 1, 1, 0, 2, 3]), np.array([True, False, True, True, True, True])
    faces = by_face(said, sure, np.array([0, 0, 0, 1, 2, 3]))
    assert faces["happy"] == {"photos": 3, "right": 0.3333, "unsure": 0.3333, "wrong": 0.3333}
    assert faces["sad"]["wrong"] == 1


def test_a_gain_over_itself_is_nothing():
    truth = np.tile([0, 1, 2, 3], 10)
    said = np.roll(truth, 1)
    assert interval(said, truth, np.arange(40).astype(str), against=said) == (0, 0)


def test_the_confusion_has_the_truth_in_rows():
    assert mixed(np.array([0, 1, 1]), np.array([0, 0, 1]))[:2] == [[1, 1, 0, 0], [0, 1, 0, 0]]
