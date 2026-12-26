import numpy as np

from mood import choose
from mood.measures import sure_limit
from mood.reader import ANSWERS, UNCLEAR


class Told:
    """A reader that gives every face the same share."""

    def shares(self, table):
        return np.full((len(table), 4), 0.25)


def test_it_chooses_with_readers_that_know_nobody_they_read(monkeypatch):
    authors = np.repeat([f"author {i}" for i in range(30)], 5)
    labels = np.tile(np.arange(len(ANSWERS)), 30)
    table = np.arange(150.0)[:, None]
    known = []

    def learn(rows, *_):
        known.append(set(rows[:, 0].astype(int)))
        return Told()

    monkeypatch.setattr(choose, "learn", learn)
    shares = choose.unseen_shares(table, labels, authors, 1.0)

    assert (shares == 0.25).all()
    assert len(known) == choose.FOLDS * choose.REPEATS
    for rows in known:
        new = set(range(150)) - rows
        assert not set(authors[list(rows)]) & set(authors[list(new)])


def test_it_keeps_what_surprises_least_and_its_limit_forgets_the_unclear_faces(monkeypatch):
    generator = np.random.default_rng(5)
    labels = np.tile(np.arange(len(ANSWERS)), 60)
    good = generator.dirichlet(np.ones(len(ANSWERS)), 300)
    good[np.arange(300), labels] += 1
    tried = {held: np.full((300, 4), 0.2) for held in choose.HELD}
    tried[30.0] = (good / 2)[:, :4]
    monkeypatch.setattr(choose, "unseen_shares", lambda table, labels, authors, held: tried[held])

    held, limit = choose.choose(np.zeros((300, 1)), labels, np.arange(300).astype(str))

    clear = labels != UNCLEAR
    assert held == 30.0
    assert limit == sure_limit(tried[30.0][clear], labels[clear])
