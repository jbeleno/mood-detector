"""Chooses how much the weights are held and the limit, only with the photos it is given."""

from typing import Final

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

from mood.measures import Groups, sure_limit
from mood.reader import FACES, UNCLEAR, Labels, Table, learn

HELD: Final = (1.0, 3.0, 10.0, 30.0, 100.0, 300.0)
FOLDS: Final = 5
REPEATS: Final = 3


def unseen_shares(table: Table, labels: Labels, authors: Groups, held: float) -> Table:
    """What readers that saw no photo of its author say of each photo, averaged over several splits."""
    total = np.zeros((len(labels), len(FACES)))
    for seed in range(REPEATS):
        folds = StratifiedGroupKFold(FOLDS, shuffle=True, random_state=seed)
        for known, new in folds.split(table, labels, authors):
            total[new] += learn(table[known], labels[known], [], held).shares(table[new])
    return total / REPEATS


def loss(shares: Table, labels: Labels) -> float:
    """Mean surprise, with every answer counting the same."""
    every = np.column_stack([shares, 1 - shares.sum(axis=1)])
    surprise = -np.log(np.maximum(every[np.arange(len(labels)), labels], 1e-12))
    return float(np.mean([surprise[labels == answer].mean() for answer in np.unique(labels)]))


def choose(table: Table, labels: Labels, authors: Groups) -> tuple[float, float]:
    tried = {held: unseen_shares(table, labels, authors, held) for held in HELD}
    held = min(tried, key=lambda one: loss(tried[one], labels))
    clear = labels != UNCLEAR
    return held, sure_limit(tried[held][clear], labels[clear])
