"""Reads every photo with a reader that saw nothing of its author, neither to learn nor to choose."""

from dataclasses import dataclass
from typing import Final

import numpy as np
from numpy.typing import NDArray
from sklearn.model_selection import StratifiedGroupKFold

from mood.choose import choose
from mood.measures import Groups
from mood.reader import FACES, Labels, Table, learn

FOLDS: Final = 10


@dataclass(frozen=True)
class Exam:
    shares: Table
    sure: NDArray[np.bool_]

    @property
    def said(self) -> Labels:
        best: Labels = self.shares.argmax(axis=1)
        return best


def read_unseen(table: Table, labels: Labels, authors: Groups) -> Exam:
    shares = np.zeros((len(labels), len(FACES)))
    sure = np.zeros(len(labels), dtype=np.bool_)
    folds = StratifiedGroupKFold(FOLDS, shuffle=True, random_state=0)
    for known, new in folds.split(table, labels, authors):
        held, limit = choose(table[known], labels[known], authors[known])
        shares[new] = learn(table[known], labels[known], [], held).shares(table[new])
        sure[new] = shares[new].max(axis=1) >= limit
    return Exam(shares, sure)
