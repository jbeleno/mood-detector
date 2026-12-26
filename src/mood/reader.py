"""From the gestures of a face to what it looks like: the first rules and the learned weights."""

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import numpy as np
from numpy.typing import NDArray
from sklearn.linear_model import LogisticRegression

Table = NDArray[np.float64]
Labels = NDArray[np.int64]

FACES: Final = ("happy", "sad", "angry", "neutral")
# It also learns from faces that are none of the four, so that it can tell when to doubt.
UNCLEAR: Final = len(FACES)
ANSWERS: Final = (*FACES, "unclear")
# Where someone looks, or moves the mouth to, says nothing of the face they make.
IGNORED: Final = {"_neutral", "eyeLookDown", "eyeLookIn", "eyeLookOut", "eyeLookUp", "jaw", "mouth"}
OLD_LIMIT: Final = 0.4


def names_in(gestures: Mapping[str, float]) -> list[str]:
    return sorted(set(gestures) - IGNORED)


def table_of(rows: Sequence[Mapping[str, float]], names: Sequence[str]) -> Table:
    return np.array([[row[name] for name in names] for row in rows], dtype=np.float64)


def first_version(gestures: Mapping[str, float]) -> str:
    """The rules this project had: a gesture over 0.4, and a smile rules out anger."""
    over = {
        face: gestures[name]
        for face, name in (("happy", "mouthSmile"), ("sad", "mouthFrown"), ("angry", "browDown"))
        if gestures[name] >= OLD_LIMIT
    }
    if "happy" in over:
        over.pop("angry", None)
    return max(over, key=lambda face: over[face]) if over else "neutral"


@dataclass(frozen=True)
class FaceReader:
    """A weight for each gesture and face. The page reads this same file."""

    names: list[str]
    middle: Table
    spread: Table
    weights: Table
    start: Table

    def shares(self, table: Table) -> Table:
        """How much each photo looks like each of the four. What is missing up to one is doubt."""
        scores = (table - self.middle) / self.spread @ self.weights.T + self.start
        parts = np.exp(scores - scores.max(axis=1, keepdims=True))
        shares: Table = (parts / parts.sum(axis=1, keepdims=True))[:, : len(FACES)]
        return shares

    def save(self, path: Path, *, sure_from: float) -> None:
        def short(values: Table) -> list[float]:
            return [round(float(value), 5) for value in values]

        content = {
            "gestures": self.names,
            "middle": short(self.middle),
            "spread": short(self.spread),
            "weights": {face: short(row) for face, row in zip(ANSWERS, self.weights, strict=True)},
            "start": dict(zip(ANSWERS, short(self.start), strict=True)),
            "sureFrom": round(sure_from, 4),
        }
        path.write_text(json.dumps(content, indent=1) + "\n", encoding="utf-8")


def learn(table: Table, labels: Labels, names: Sequence[str], held: float) -> FaceReader:
    """`held` is how much the weights are kept from growing; every answer counts the same."""
    middle, spread = table.mean(axis=0), np.maximum(table.std(axis=0), 0.01)
    model = LogisticRegression(alpha=held, class_weight="balanced", max_iter=5000)
    model.fit((table - middle) / spread, labels)
    return FaceReader(list(names), middle, spread, model.coef_, model.intercept_)
