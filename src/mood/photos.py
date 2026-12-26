"""The free photos of the measure: only their address, author, licence and label are kept here."""

import csv
import hashlib
import time
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

LIST: Final = Path(__file__).with_name("photos.csv")
AGENT: Final = "photo-evaluation-dataset/1.0 (research)"
PAUSE_SECONDS: Final = 1.2


@dataclass(frozen=True)
class Photo:
    """`face` is what the face looks like, or "unclear".

    `second_look` is what the same labeller said later of some of them, without seeing the first answer.
    """

    face: str
    second_look: str
    category: str
    author: str
    licence: str
    page: str
    url: str
    sha256: str

    @property
    def file(self) -> str:
        return f"{self.sha256[:16]}.jpg"


def listed(path: Path = LIST) -> list[Photo]:
    with path.open(encoding="utf-8", newline="") as rows:
        return [Photo(**row) for row in csv.DictReader(rows)]


def _fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})  # noqa: S310
    with urllib.request.urlopen(request, timeout=40) as answer:  # noqa: S310
        content: bytes = answer.read()
    return content


def download(
    photos: Sequence[Photo],
    folder: Path,
    *,
    fetch: Callable[[str], bytes] = _fetch,
    pause: float = PAUSE_SECONDS,
    say: Callable[[str], None] = print,
) -> dict[Photo, Path]:
    """Brings the missing photos. One that has changed or is gone is left out, and said."""
    folder.mkdir(parents=True, exist_ok=True)
    found: dict[Photo, Path] = {}
    for photo in photos:
        path = folder / photo.file
        if not path.exists():
            try:
                content = fetch(photo.url)
            except OSError as error:
                say(f"not available ({error}): {photo.page}")
                continue
            finally:
                time.sleep(pause)
            if hashlib.sha256(content).hexdigest() != photo.sha256:
                say(f"it is not the same photo any more: {photo.page}")
                continue
            path.write_bytes(content)
        found[photo] = path
    return found
