"""
Module 3 — Hand Detection using MediaPipe Hands
"""

import os
from pathlib import Path
from urllib.request import urlopen

import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision


class HandDetector:
    """
    Wraps MediaPipe Hands for landmark detection.
    Returns normalised (x, y, z) landmark lists.
    """

    DEFAULT_MODEL_URL = (
        "https://storage.googleapis.com/mediapipe-models/"
        "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
    )

    def __init__(self, max_hands: int = 1, detection_confidence: float = 0.85,
                 tracking_confidence: float = 0.75):
        self.max_hands = max_hands
        self._hands = vision.HandLandmarker.create_from_options(
            vision.HandLandmarkerOptions(
                base_options=mp_tasks.BaseOptions(
                    model_asset_path=self._resolve_model_path()
                ),
                running_mode=vision.RunningMode.IMAGE,
                num_hands=max_hands,
                min_hand_detection_confidence=detection_confidence,
                min_hand_presence_confidence=tracking_confidence,
                min_tracking_confidence=tracking_confidence,
            )
        )

    def _resolve_model_path(self) -> str:
        """
        Resolve model path for HandLandmarker.
        Priority:
          1) MEDIAPIPE_HAND_MODEL env var
          2) project-local ./models/hand_landmarker.task (auto-download if missing)
        """
        env_path = os.environ.get("MEDIAPIPE_HAND_MODEL", "").strip()
        if env_path:
            path = Path(env_path).expanduser().resolve()
            if path.exists():
                return str(path)
            raise FileNotFoundError(
                f"MEDIAPIPE_HAND_MODEL points to missing file: {path}"
            )

        model_path = (Path(__file__).resolve().parent.parent / "models" /
                      "hand_landmarker.task")
        model_path.parent.mkdir(parents=True, exist_ok=True)

        if not model_path.exists():
            with urlopen(self.DEFAULT_MODEL_URL, timeout=20) as response:
                model_path.write_bytes(response.read())

        return str(model_path)

    def process(self, rgb_frame):
        """
        Process an RGB frame.
        Returns a list of hand landmark arrays, each of shape (21, 3).
        Returns empty list if no hands found.
        """
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        results = self._hands.detect(image)
        hands = []
        if results.hand_landmarks:
            for hand_lms in results.hand_landmarks:
                lm_array = np.array(
                    [(lm.x, lm.y, lm.z) for lm in hand_lms],
                    dtype=np.float32
                )
                hands.append(lm_array)
        return hands

    def close(self):
        self._hands.close()
