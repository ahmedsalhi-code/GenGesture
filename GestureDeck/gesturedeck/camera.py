"""
Module 1 & 2 — Camera Capture and Pre-Processing
"""

import cv2
import numpy as np


class CameraCapture:
    """Handles webcam capture, mirroring, and frame pre-processing."""

    def __init__(self, device: int = 0, width: int = 640, height: int = 480):
        self.device = device
        self.width = width
        self.height = height
        self._cap = None

    def open(self):
        self._cap = cv2.VideoCapture(self.device)
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self._cap.set(cv2.CAP_PROP_FPS, 30)
        if not self._cap.isOpened():
            raise RuntimeError(f"Cannot open camera device {self.device}")

    def read_raw(self):
        """Read a raw BGR frame from the camera."""
        ret, frame = self._cap.read()
        if not ret:
            return None
        return frame

    def preprocess(self, frame):
        """
        Pre-process frame:
          1. Horizontal flip (mirror effect)
          2. BGR → RGB for MediaPipe
        Returns (mirrored_bgr, rgb_frame)
        """
        mirrored = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(mirrored, cv2.COLOR_BGR2RGB)
        return mirrored, rgb

    def draw_overlay(self, frame, landmarks_list, gesture_name: str,
                     active: bool, fps: float, debug: bool = False):
        """Draw all UI overlay elements onto the frame."""
        h, w = frame.shape[:2]

        # Border color: green if active, grey if paused
        border_color = (0, 200, 0) if active else (120, 120, 120)
        cv2.rectangle(frame, (0, 0), (w - 1, h - 1), border_color, 3)

        # Status badge
        status_text = "ACTIVE" if active else "PAUSED"
        status_color = (0, 200, 0) if active else (120, 120, 120)
        cv2.rectangle(frame, (10, 10), (130, 40), (20, 20, 20), -1)
        cv2.putText(frame, status_text, (15, 32), cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, status_color, 2)

        # FPS counter
        cv2.putText(frame, f"FPS: {fps:.1f}", (w - 110, 32),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

        # Current gesture
        if gesture_name and gesture_name != "NONE":
            cv2.rectangle(frame, (0, h - 50), (w, h), (20, 20, 20), -1)
            cv2.putText(frame, f"Gesture: {gesture_name}", (12, h - 16),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 180), 2)

        # Draw landmarks if present
        if landmarks_list:
            for lm_set in landmarks_list:
                self._draw_landmarks(frame, lm_set, debug)

        # Help hint
        cv2.putText(frame, "Thumbs Up = Toggle | Q = Quit",
                    (10, h - 60), cv2.FONT_HERSHEY_SIMPLEX,
                    0.45, (160, 160, 160), 1)

        return frame

    def _draw_landmarks(self, frame, landmarks, debug: bool):
        h, w = frame.shape[:2]
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),   # thumb
            (0, 5), (5, 6), (6, 7), (7, 8),   # index
            (0, 9), (9, 10), (10, 11), (11, 12),  # middle
            (0, 13), (13, 14), (14, 15), (15, 16),  # ring
            (0, 17), (17, 18), (18, 19), (19, 20),  # pinky
            (5, 9), (9, 13), (13, 17),         # palm
        ]
        pts = [(int(lm[0] * w), int(lm[1] * h)) for lm in landmarks]
        for a, b in connections:
            cv2.line(frame, pts[a], pts[b], (80, 180, 255), 1)
        for i, pt in enumerate(pts):
            color = (0, 255, 100) if i in (4, 8, 12, 16, 20) else (255, 255, 255)
            cv2.circle(frame, pt, 4, color, -1)
            if debug:
                cv2.putText(frame, str(i), (pt[0] + 4, pt[1] - 4),
                            cv2.FONT_HERSHEY_PLAIN, 0.7, (220, 220, 0), 1)

    def show(self, frame, window_name: str = "GestureDeck"):
        cv2.imshow(window_name, frame)

    def should_quit(self) -> bool:
        key = cv2.waitKey(1) & 0xFF
        return key in (ord('q'), ord('Q'), 27)  # Q or ESC

    def release(self):
        if self._cap:
            self._cap.release()
        cv2.destroyAllWindows()
