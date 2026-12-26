"""Downloads the photos, chooses, measures and writes the reader of the page and the report."""

import argparse
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Final

import numpy as np

from mood import report
from mood.choose import choose
from mood.exam import Exam, read_unseen
from mood.faces import ROOT, Gestures, gestures_of
from mood.measures import balanced, by_face, interval, mixed, summary
from mood.photos import Photo, download, listed
from mood.reader import (
    ANSWERS,
    FACES,
    UNCLEAR,
    FaceReader,
    Labels,
    Table,
    first_version,
    learn,
    names_in,
    table_of,
)

CASES: Final = 15
OPEN_MOUTH: Final = 0.03
"""Distance between the lips, in heights of the face."""

Seen = list[tuple[Photo, Gestures]]


def label_of(photo: Photo) -> int:
    return ANSWERS.index(photo.face)


def look(photos: dict[Photo, Path]) -> Seen:
    """The photos with their gestures. One where no face is found any more is left out, and said."""
    seen = []
    for photo, gestures in zip(photos, gestures_of(photos.values()), strict=True):
        if gestures is None:
            print(f"no face found: {photo.page}")
        else:
            seen.append((photo, gestures))
    return seen


def by_mouth(exam: Exam, labels: Labels, lips: Table) -> dict[str, dict[str, float]]:
    """How much an answer of anger depends on an open mouth."""
    angry = FACES.index("angry")
    says_angry = exam.sure & (exam.said == angry)
    groups = {
        "angry_open": (labels == angry) & (lips >= OPEN_MOUTH),
        "angry_closed": (labels == angry) & (lips < OPEN_MOUTH),
        "unclear_open": (labels == UNCLEAR) & (lips >= OPEN_MOUTH),
    }
    return {
        name: {"photos": int(group.sum()), "says_angry": round(float(says_angry[group].mean()), 4)}
        for name, group in groups.items()
    }


def looked_at_twice(photos: Sequence[Photo]) -> dict[str, dict[str, int]]:
    """How many labels were the same when the same face was looked at again."""
    twice = [photo for photo in photos if photo.second_look]
    groups = {"all": twice} | {face: [photo for photo in twice if photo.face == face] for face in ANSWERS}
    return {
        name: {"photos": len(group), "same": sum(photo.face == photo.second_look for photo in group)}
        for name, group in groups.items()
    }


def measure(seen: Seen, table: Table, labels: Labels) -> dict[str, Any]:
    authors = np.array([photo.author for photo, _ in seen])
    exam = read_unseen(table, labels, authors)
    clear = labels != UNCLEAR
    truth, theirs, said, sure = labels[clear], authors[clear], exam.said[clear], exam.sure[clear]
    before = np.array([FACES.index(first_version(gestures)) for _, gestures in seen])[clear]
    usual = np.full_like(truth, np.bincount(truth).argmax())
    low, high = interval(said, truth, theirs, against=before)
    return {
        "photos": len(truth),
        "authors": len(set(theirs)),
        "labels": looked_at_twice([photo for photo, _ in seen]),
        "ways": {
            "usual": summary(usual, truth, theirs),
            "first_version": summary(before, truth, theirs),
            "reader": summary(said, truth, theirs),
        },
        "gain": {
            "value": round(balanced(said, truth) - balanced(before, truth), 4),
            "low": round(low, 4),
            "high": round(high, 4),
        },
        "sure": {
            "share": round(float(sure.mean()), 4),
            "right": round(float((said == truth)[sure].mean()), 4),
        },
        "faces": by_face(said, sure, truth),
        "first_version_by_face": {
            name: round(float((before[truth == face] == face).mean()), 4) for face, name in enumerate(FACES)
        },
        "mixed": mixed(said, truth),
        "mouth": by_mouth(exam, labels, np.array([gestures["lipsApart"] for _, gestures in seen])),
        "unclear": {
            "photos": int((~clear).sum()),
            "unsure": round(float((~exam.sure[~clear]).mean()), 4),
        },
    }


def cases(reader: FaceReader) -> list[dict[str, Any]]:
    """Made-up gestures, of nobody, with what must come out: a test checks that the page computes the same."""
    generator = np.random.default_rng(0)
    table = generator.normal(reader.middle, reader.spread, (CASES, len(reader.names))).round(6)
    return [
        {
            "gestures": dict(zip(reader.names, map(float, row), strict=True)),
            "shares": dict(zip(FACES, map(float, share.round(4)), strict=True)),
        }
        for row, share in zip(table, reader.shares(table), strict=True)
    ]


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m mood.reproduce", description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--out", type=Path, default=ROOT, help="where to write, to compare")
    options = parser.parse_args(arguments)

    photos = listed()
    seen = look(download(photos, options.data))
    names = names_in(seen[0][1])
    table = table_of([gestures for _, gestures in seen], names)
    labels = np.array([label_of(photo) for photo, _ in seen], dtype=np.int64)
    found = measure(seen, table, labels)

    held, limit = choose(table, labels, np.array([photo.author for photo, _ in seen]))
    reader = learn(table, labels, names, held)
    found["gestures"] = len(names)

    page, docs = options.out / "web" / "src" / "reading", options.out / "docs"
    page.mkdir(parents=True, exist_ok=True)
    docs.mkdir(exist_ok=True)
    reader.save(page / "reader.json", sure_from=limit)
    for name, content in (("measures", found), ("cases", cases(reader))):
        text = json.dumps(content, indent=1, ensure_ascii=False)
        (page / f"{name}.json").write_text(text + "\n", encoding="utf-8")
    (docs / "evaluacion.md").write_text(report.write(found), encoding="utf-8")
    print(f"{found['ways']['reader']['balanced']:.1%} per face on {found['photos']} photos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
