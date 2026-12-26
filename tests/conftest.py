import numpy as np
import pytest

from mood import reproduce
from mood.photos import Photo

PUSHED = {"happy": "mouthSmile", "sad": "mouthFrown", "angry": "browDown", "neutral": None}
NAMES = ("_neutral", "browDown", "browInnerUp", "eyeLookUp", "mouthFrown", "mouthSmile", "lipsApart")


def photo(number, face):
    return Photo(
        face=face,
        second_look=face if number % 4 == 0 else "",
        category="Faces",
        author=f"author {number // 2}",
        licence="CC BY 4.0",
        page=f"https://example.org/{number}",
        url=f"https://example.org/{number}.jpg",
        sha256=f"{number:08d}" * 8,
    )


@pytest.fixture
def toy_photos(monkeypatch, tmp_path):
    """A list of photos whose gestures say almost always what face they are."""
    generator = np.random.default_rng(0)
    faces = [*PUSHED, "unclear"]
    photos = [photo(i, faces[i % len(faces)]) for i in range(200)]

    def gestures(one):
        amounts = dict(zip(NAMES, generator.uniform(0, 0.15, len(NAMES)).tolist(), strict=True))
        if name := PUSHED.get(one.face):
            amounts[name] += float(generator.uniform(0.2, 0.7))
        return amounts

    seen = {tmp_path / one.file: gestures(one) for one in photos}
    seen[tmp_path / photos[0].file] = None
    monkeypatch.setattr(reproduce, "listed", lambda: photos)
    monkeypatch.setattr(reproduce, "download", lambda wanted, folder: {p: tmp_path / p.file for p in wanted})
    monkeypatch.setattr(reproduce, "gestures_of", lambda paths: (seen[path] for path in paths))
    return photos
