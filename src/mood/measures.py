"""How right the answers are, and how much that figure can move by the photos that happened to be in it."""

from typing import Final

import numpy as np
from numpy.typing import NDArray

from mood.reader import FACES, Labels, Table

DRAWS: Final = 2000
SEED: Final = 7
RIGHT_WHEN_SURE: Final = 0.8
FEWEST_SURE: Final = 30
Groups = NDArray[np.str_]


def balanced(said: Labels, truth: Labels) -> float:
    """The average of what is recognised of each face, so that the common ones do not hide the rest."""
    return float(np.mean([(said[truth == face] == face).mean() for face in np.unique(truth)]))


def interval(
    said: Labels, truth: Labels, authors: Groups, *, against: Labels | None = None
) -> tuple[float, float]:
    """95 % interval of the balanced figure, or of what it gains `against` another way to answer.

    It draws whole authors, because one can have several photos.
    """
    generator = np.random.default_rng(SEED)
    names, place = np.unique(authors, return_inverse=True)
    members = [np.flatnonzero(place == i) for i in range(len(names))]
    drawn = []
    for _ in range(DRAWS):
        rows = np.concatenate([members[i] for i in generator.integers(len(names), size=len(names))])
        base = 0.0 if against is None else balanced(against[rows], truth[rows])
        drawn.append(balanced(said[rows], truth[rows]) - base)
    low, high = np.quantile(drawn, [0.025, 0.975])
    return float(low), float(high)


def sure_limit(shares: Table, truth: Labels) -> float:
    """The lowest confidence from which the answers are right often enough."""
    confidence, right = shares.max(axis=1), shares.argmax(axis=1) == truth
    order = np.argsort(-confidence)
    precision = np.cumsum(right[order]) / np.arange(1, len(order) + 1)
    good = np.flatnonzero(precision >= RIGHT_WHEN_SURE)
    good = good[good >= FEWEST_SURE - 1]
    return float(confidence[order[good[-1]]]) if len(good) else 1.0


def summary(said: Labels, truth: Labels, authors: Groups) -> dict[str, float]:
    low, high = interval(said, truth, authors)
    return {
        "right": round(float((said == truth).mean()), 4),
        "balanced": round(balanced(said, truth), 4),
        "low": round(low, 4),
        "high": round(high, 4),
    }


def by_face(said: Labels, sure: NDArray[np.bool_], truth: Labels) -> dict[str, dict[str, float]]:
    """Of the photos of each face: how many it gets right, how many it leaves, how many it gets wrong."""
    found = {}
    for face, name in enumerate(FACES):
        these = truth == face
        found[name] = {
            "photos": int(these.sum()),
            "right": round(float((sure & (said == face))[these].mean()), 4),
            "unsure": round(float((~sure)[these].mean()), 4),
            "wrong": round(float((sure & (said != face))[these].mean()), 4),
        }
    return found


def mixed(said: Labels, truth: Labels) -> list[list[int]]:
    """Rows are what the face looks like; columns, what it answered."""
    table = np.zeros((len(FACES), len(FACES)), dtype=np.int64)
    np.add.at(table, (truth, said), 1)
    rows: list[list[int]] = table.tolist()
    return rows
