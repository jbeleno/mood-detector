"""The gestures of the largest face of a photo, with the same model and settings as the page."""

from collections.abc import Iterable, Iterator
from contextlib import closing
from pathlib import Path
from typing import Final

import mediapipe as mp
import numpy as np
from PIL import Image, ImageOps

from mood.shape import shape_of

ROOT: Final = Path(__file__).parents[2]
MODEL: Final = ROOT / "web" / "public" / "model" / "face_landmarker.task"
FACES_IN_A_PHOTO: Final = 5
LONGEST_SIDE: Final = 1280

Gestures = dict[str, float]


def together(shapes: Gestures) -> Gestures:
    """Averages the gestures that each side of the face makes on its own."""
    joined: Gestures = {}
    for name, amount in shapes.items():
        if name.endswith("Left"):
            joined[name.removesuffix("Left")] = (amount + shapes[f"{name[:-4]}Right"]) / 2
        elif not name.endswith("Right"):
            joined[name] = amount
    return joined


def gestures_of(paths: Iterable[Path]) -> Iterator[Gestures | None]:
    """What each photo shows, or None where no face is found."""
    vision = mp.tasks.vision
    options = vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=vision.RunningMode.IMAGE,
        num_faces=FACES_IN_A_PHOTO,
        output_face_blendshapes=True,
    )
    with closing(vision.FaceLandmarker.create_from_options(options)) as finder:
        for path in paths:
            with Image.open(path) as opened:
                photo = ImageOps.exif_transpose(opened).convert("RGB")
            photo.thumbnail((LONGEST_SIDE, LONGEST_SIDE))
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(photo))
            result = finder.detect(image)
            if not result.face_landmarks:
                yield None
                continue
            faces = [
                np.array([(point.x, point.y, point.z) for point in points])
                for points in result.face_landmarks
            ]
            largest = int(np.argmax([np.ptp(face[:, 0]) * np.ptp(face[:, 1]) for face in faces]))
            shapes = {shape.category_name: shape.score for shape in result.face_blendshapes[largest]}
            pixels = faces[largest] * (photo.width, photo.height, photo.width)
            yield together(shapes) | shape_of(pixels)
