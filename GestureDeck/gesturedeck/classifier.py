"""
Module 4 — Gesture Classifier
Uses geometric analysis of MediaPipe landmarks to classify hand gestures.
"""

import time
import numpy as np
from enum import Enum, auto


class Gesture(Enum):
    NONE            = auto()
    MOVE_CURSOR     = auto()
    LEFT_CLICK      = auto()
    RIGHT_CLICK     = auto()
    DOUBLE_CLICK    = auto()
    CLICK_DRAG      = auto()
    SCROLL_UP       = auto()
    SCROLL_DOWN     = auto()
    ZOOM_IN         = auto()
    ZOOM_OUT        = auto()
    TASK_CONFIRM    = auto()  # open palm hold
    TASK_CANCEL     = auto()  # fist hold
    WINDOW_SWITCH_L = auto()
    WINDOW_SWITCH_R = auto()
    PAUSE_CONTROL   = auto()  # thumbs up


# MediaPipe landmark indices
WRIST       = 0
THUMB_CMC   = 1; THUMB_MCP = 2; THUMB_IP = 3; THUMB_TIP = 4
INDEX_MCP   = 5; INDEX_PIP = 6; INDEX_DIP = 7; INDEX_TIP = 8
MIDDLE_MCP  = 9; MIDDLE_PIP = 10; MIDDLE_DIP = 11; MIDDLE_TIP = 12
RING_MCP    = 13; RING_PIP = 14; RING_DIP = 15; RING_TIP = 16
PINKY_MCP   = 17; PINKY_PIP = 18; PINKY_DIP = 19; PINKY_TIP = 20


def _dist(a, b):
    return float(np.linalg.norm(a[:2] - b[:2]))


def _angle_3pts(a, b, c):
    """Angle at point b formed by a-b-c (2D)."""
    ba = a[:2] - b[:2]
    bc = c[:2] - b[:2]
    cos_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-9)
    return float(np.degrees(np.arccos(np.clip(cos_angle, -1, 1))))


class GestureClassifier:
    """
    Stateful gesture classifier with:
      - Finger state detection
      - Pinch distance analysis
      - Exponential Moving Average (EMA) smoothing for cursor
      - Finite-state machine for debounce & hold gestures
    """

    # Pinch threshold: fraction of hand span
    PINCH_THRESHOLD   = 0.07
    # Hold durations
    CONFIRM_HOLD_SEC  = 1.0
    CANCEL_HOLD_SEC   = 1.0
    # Click debounce
    CLICK_DEBOUNCE_MS = 200
    # Double-click window
    DCLICK_WINDOW_MS  = 400
    # Scroll/swipe velocity thresholds (normalised coords per frame)
    SCROLL_VEL_THRESH = 0.008
    SWIPE_VEL_THRESH  = 0.015
    # Smoothing
    DEFAULT_ALPHA = 0.2

    def __init__(self, smoothing_alpha: float = 0.2):
        self.alpha = smoothing_alpha

        # Smoothed cursor position
        self._smooth_x: float = 0.5
        self._smooth_y: float = 0.5

        # Click state machine
        self._last_click_time: float = 0.0
        self._last_click_type: str = ""
        self._pinch_active: bool = False  # left pinch
        self._rpinch_active: bool = False  # right pinch
        self._drag_active: bool = False

        # Hold timers
        self._confirm_start: float = 0.0
        self._cancel_start: float = 0.0

        # Scroll / swipe tracking
        self._prev_two_finger_y: float | None = None
        self._prev_four_finger_x: float | None = None
        self._swipe_cooldown: float = 0.0
        self._scroll_last_gesture: Gesture = Gesture.NONE

        # Double click tracking
        self._pending_dclick: bool = False
        self._first_click_time: float = 0.0

    # ------------------------------------------------------------------ #
    #  Public API
    # ------------------------------------------------------------------ #

    def classify(self, landmarks: np.ndarray) -> tuple[Gesture, float, float]:
        """
        Classify gesture from a single hand's 21 landmarks.
        Returns (gesture, smooth_x, smooth_y).
        """
        lm = landmarks  # shape (21,3)
        fingers = self._finger_states(lm)
        hand_span = _dist(lm[WRIST], lm[MIDDLE_MCP])

        # --- Thumbs up (pause toggle) ---
        if self._is_thumbs_up(lm, fingers):
            return Gesture.PAUSE_CONTROL, self._smooth_x, self._smooth_y

        # --- Open palm (all 5 extended) → confirm ---
        if all(fingers):
            now = time.time()
            if self._confirm_start == 0.0:
                self._confirm_start = now
            elif now - self._confirm_start >= self.CONFIRM_HOLD_SEC:
                self._confirm_start = 0.0
                return Gesture.TASK_CONFIRM, self._smooth_x, self._smooth_y
        else:
            self._confirm_start = 0.0

        # --- Fist (all 5 folded) → cancel ---
        if not any(fingers):
            now = time.time()
            if self._cancel_start == 0.0:
                self._cancel_start = now
            elif now - self._cancel_start >= self.CANCEL_HOLD_SEC:
                self._cancel_start = 0.0
                return Gesture.TASK_CANCEL, self._smooth_x, self._smooth_y
        else:
            self._cancel_start = 0.0

        # --- Four fingers extended → window switch ---
        if sum(fingers[1:]) == 4 and not fingers[0]:  # index+middle+ring+pinky
            now = time.time()
            if now > self._swipe_cooldown:
                cur_x = lm[INDEX_MCP][0]
                if self._prev_four_finger_x is not None:
                    dx = cur_x - self._prev_four_finger_x
                    if abs(dx) > self.SWIPE_VEL_THRESH:
                        self._prev_four_finger_x = cur_x
                        self._swipe_cooldown = now + 0.8
                        gesture = Gesture.WINDOW_SWITCH_R if dx > 0 else Gesture.WINDOW_SWITCH_L
                        return gesture, self._smooth_x, self._smooth_y
                self._prev_four_finger_x = cur_x
            return Gesture.NONE, self._smooth_x, self._smooth_y
        else:
            self._prev_four_finger_x = None

        # --- Two fingers (index + middle) extended → scroll ---
        if fingers[1] and fingers[2] and not fingers[3] and not fingers[4]:
            mid_y = (lm[INDEX_TIP][1] + lm[MIDDLE_TIP][1]) / 2.0
            if self._prev_two_finger_y is not None:
                dy = mid_y - self._prev_two_finger_y
                if dy < -self.SCROLL_VEL_THRESH:
                    gesture = Gesture.SCROLL_UP
                    self._scroll_last_gesture = gesture
                elif dy > self.SCROLL_VEL_THRESH:
                    gesture = Gesture.SCROLL_DOWN
                    self._scroll_last_gesture = gesture
                else:
                    gesture = self._scroll_last_gesture  # keep momentum
            else:
                gesture = Gesture.NONE
            self._prev_two_finger_y = mid_y
            self._update_smooth(lm[INDEX_TIP][0], lm[INDEX_TIP][1])
            return gesture, self._smooth_x, self._smooth_y
        else:
            self._prev_two_finger_y = None
            self._scroll_last_gesture = Gesture.NONE

        # --- Zoom gestures: thumb + index only ---
        if fingers[0] and fingers[1] and not fingers[2] and not fingers[3] and not fingers[4]:
            spread = _dist(lm[THUMB_TIP], lm[INDEX_TIP]) / (hand_span + 1e-9)
            if spread > 0.55:
                return Gesture.ZOOM_IN, self._smooth_x, self._smooth_y
            elif spread < 0.25:
                return Gesture.ZOOM_OUT, self._smooth_x, self._smooth_y

        # --- Pinch gestures (left click / right click / drag) ---
        thumb_index_dist = _dist(lm[THUMB_TIP], lm[INDEX_TIP]) / (hand_span + 1e-9)
        thumb_mid_dist   = _dist(lm[THUMB_TIP], lm[MIDDLE_TIP]) / (hand_span + 1e-9)

        li_pinch = thumb_index_dist < self.PINCH_THRESHOLD
        rm_pinch = thumb_mid_dist   < self.PINCH_THRESHOLD
        now = time.time()

        # Right click (middle+thumb pinch)
        if rm_pinch and not li_pinch:
            if not self._rpinch_active:
                self._rpinch_active = True
                return Gesture.RIGHT_CLICK, self._smooth_x, self._smooth_y
            return Gesture.NONE, self._smooth_x, self._smooth_y
        else:
            self._rpinch_active = False

        # Left click / double click / drag
        if li_pinch:
            if not self._pinch_active:
                self._pinch_active = True
                # Check double click
                if self._pending_dclick and (now - self._first_click_time) < (self.DCLICK_WINDOW_MS / 1000.0):
                    self._pending_dclick = False
                    return Gesture.DOUBLE_CLICK, self._smooth_x, self._smooth_y
                else:
                    self._first_click_time = now
                    self._pending_dclick = True
                    self._last_click_time = now
                    return Gesture.LEFT_CLICK, self._smooth_x, self._smooth_y
            else:
                # Pinch held → drag
                if (now - self._last_click_time) > 0.3:
                    self._drag_active = True
                    self._update_smooth(lm[INDEX_TIP][0], lm[INDEX_TIP][1])
                    return Gesture.CLICK_DRAG, self._smooth_x, self._smooth_y
                return Gesture.NONE, self._smooth_x, self._smooth_y
        else:
            if self._pending_dclick and (now - self._first_click_time) > (self.DCLICK_WINDOW_MS / 1000.0):
                self._pending_dclick = False
            self._pinch_active = False
            self._drag_active = False

        # --- Move cursor: index finger only ---
        if fingers[1] and not fingers[2] and not fingers[3] and not fingers[4]:
            self._update_smooth(lm[INDEX_TIP][0], lm[INDEX_TIP][1])
            return Gesture.MOVE_CURSOR, self._smooth_x, self._smooth_y

        return Gesture.NONE, self._smooth_x, self._smooth_y

    # ------------------------------------------------------------------ #
    #  Helpers
    # ------------------------------------------------------------------ #

    def _update_smooth(self, x: float, y: float):
        self._smooth_x = self.alpha * x + (1 - self.alpha) * self._smooth_x
        self._smooth_y = self.alpha * y + (1 - self.alpha) * self._smooth_y

    def _finger_states(self, lm: np.ndarray) -> list[bool]:
        """
        Returns [thumb, index, middle, ring, pinky] — True if extended.
        Thumb uses x-axis comparison; others use y-axis (tip vs PIP).
        """
        # Thumb: compare tip x to IP x (mirrored image)
        thumb_ext = lm[THUMB_TIP][0] < lm[THUMB_IP][0]

        index_ext  = lm[INDEX_TIP][1]  < lm[INDEX_PIP][1]
        middle_ext = lm[MIDDLE_TIP][1] < lm[MIDDLE_PIP][1]
        ring_ext   = lm[RING_TIP][1]   < lm[RING_PIP][1]
        pinky_ext  = lm[PINKY_TIP][1]  < lm[PINKY_PIP][1]

        return [thumb_ext, index_ext, middle_ext, ring_ext, pinky_ext]

    def _is_thumbs_up(self, lm: np.ndarray, fingers: list[bool]) -> bool:
        """Thumb extended upward, all other fingers folded."""
        if fingers[1] or fingers[2] or fingers[3] or fingers[4]:
            return False
        # Thumb tip significantly above wrist
        thumb_above_wrist = lm[THUMB_TIP][1] < lm[WRIST][1] - 0.10
        return thumb_above_wrist and fingers[0]
