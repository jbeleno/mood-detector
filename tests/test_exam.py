import numpy as np

from mood import exam
from mood.reader import ANSWERS


def test_nobody_reads_a_photo_of_an_author_it_knows(monkeypatch):
    generator = np.random.default_rng(3)
    authors = np.repeat([f"author {i}" for i in range(50)], 4)
    labels = np.tile(np.arange(len(ANSWERS)), 40)
    # The first gesture says which photo it is, so that what each reader learned from can be followed.
    table = np.column_stack([np.arange(200.0), generator.uniform(size=200)])
    known = []

    def choose(rows, truth, theirs):
        known.append((set(rows[:, 0]), set(theirs)))
        return 1.0, 0.5

    monkeypatch.setattr(exam, "choose", choose)
    result = exam.read_unseen(table, labels, authors)

    assert (result.shares.sum(axis=1) > 0).all()
    assert len(known) == exam.FOLDS
    left_out = np.zeros(200)
    for rows, theirs in known:
        for author in set(authors) - theirs:
            assert not rows & set(np.flatnonzero(authors == author).astype(float))
            left_out[authors == author] += 1
    assert (left_out == 1).all()
