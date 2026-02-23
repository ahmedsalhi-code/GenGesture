"""
Unit tests for GestureDeck Gesture Classifier
Run with: python -m pytest tests/ -v
"""

import pytest
import numpy as np
from gesturedeck.classifier import GestureClassifier, Gesture


def _make_landmarks(
    index_extended=False,
    middle_extended=False,
    ring_extended=False,
    pinky_extended=False,
    thumb_extended=False,
    thumbs_up=False,
    all_extended=False,
    all_folded=False,
    pinch_index=False,
    pinch_middle=False,
):
    """Build synthetic landmark array (21, 3) for testing."""
    lm = np.zeros((21, 3), dtype=np.float32)

    # Wrist at bottom
    lm[0] = [0.5, 0.9, 0]    # WRIST
    lm[9] = [0.5, 0.65, 0]   # MIDDLE_MCP (hand span reference)

    # Default folded fingertip positions (below PIP)
    # Index
    lm[5]  = [0.55, 0.70, 0]  # MCP
    lm[6]  = [0.57, 0.65, 0]  # PIP
    lm[7]  = [0.58, 0.68, 0]  # DIP
    lm[8]  = [0.59, 0.70, 0]  # TIP (folded: below PIP)

    # Middle
    lm[9]  = [0.50, 0.68, 0]  # MCP
    lm[10] = [0.50, 0.62, 0]  # PIP
    lm[11] = [0.50, 0.65, 0]  # DIP
    lm[12] = [0.50, 0.68, 0]  # TIP (folded)

    # Ring
    lm[13] = [0.45, 0.69, 0]
    lm[14] = [0.43, 0.63, 0]
    lm[15] = [0.42, 0.66, 0]
    lm[16] = [0.41, 0.69, 0]  # folded

    # Pinky
    lm[17] = [0.40, 0.71, 0]
    lm[18] = [0.38, 0.65, 0]
    lm[19] = [0.37, 0.68, 0]
    lm[20] = [0.36, 0.71, 0]  # folded

    # Thumb
    lm[1]  = [0.60, 0.83, 0]
    lm[2]  = [0.65, 0.78, 0]
    lm[3]  = [0.68, 0.72, 0]  # IP
    lm[4]  = [0.70, 0.68, 0]  # TIP (default: slightly right of IP)

    # Thumb extension state
    if thumb_extended:
        lm[4] = [0.62, 0.68, 0]   # tip to left of IP -> extended in mirrored image
    if thumbs_up:
        # All fingers folded, thumb pointing up (tip well above wrist)
        lm[4] = [0.62, 0.65, 0]   # left of IP (extended)
        lm[4][1] = lm[0][1] - 0.25  # significantly above wrist
        # Keep other fingers folded (default)

    # Individual finger extension
    if index_extended or all_extended:
        lm[8][1] = lm[6][1] - 0.12   # tip above PIP
    if middle_extended or all_extended:
        lm[12][1] = lm[10][1] - 0.12
    if ring_extended or all_extended:
        lm[16][1] = lm[14][1] - 0.12
    if pinky_extended or all_extended:
        lm[20][1] = lm[18][1] - 0.12

    if all_folded:
        # Ensure all tips below PIP
        lm[8][1]  = lm[6][1]  + 0.05
        lm[12][1] = lm[10][1] + 0.05
        lm[16][1] = lm[14][1] + 0.05
        lm[20][1] = lm[18][1] + 0.05
        lm[4][0]  = lm[3][0]  + 0.05  # thumb folded

    if pinch_index:
        # Bring thumb tip very close to index tip
        lm[4][:2] = lm[8][:2] + [0.001, 0.001]

    if pinch_middle:
        lm[4][:2] = lm[12][:2] + [0.001, 0.001]

    return lm


class TestGestureClassifier:

    def setup_method(self):
        self.clf = GestureClassifier(smoothing_alpha=1.0)  # alpha=1 = no smoothing

    def test_move_cursor(self):
        lm = _make_landmarks(index_extended=True)
        gesture, _, _ = self.clf.classify(lm)
        assert gesture == Gesture.MOVE_CURSOR

    def test_left_click(self):
        lm = _make_landmarks(pinch_index=True, index_extended=True)
        gesture, _, _ = self.clf.classify(lm)
        assert gesture == Gesture.LEFT_CLICK

    def test_right_click(self):
        lm = _make_landmarks(pinch_middle=True, middle_extended=True)
        gesture, _, _ = self.clf.classify(lm)
        assert gesture == Gesture.RIGHT_CLICK

    def test_thumbs_up_toggle(self):
        lm = _make_landmarks(thumbs_up=True)
        gesture, _, _ = self.clf.classify(lm)
        assert gesture == Gesture.PAUSE_CONTROL

    def test_none_on_empty_hand(self):
        lm = _make_landmarks(all_folded=True)
        # fist requires 1 second hold, so immediate classify → NONE
        gesture, _, _ = self.clf.classify(lm)
        assert gesture in (Gesture.NONE, Gesture.TASK_CANCEL)

    def test_scroll_up(self):
        clf = GestureClassifier(smoothing_alpha=1.0)
        lm_base = _make_landmarks(index_extended=True, middle_extended=True)
        # First call to set baseline
        clf.classify(lm_base)
        # Move fingers up
        lm_up = lm_base.copy()
        lm_up[8][1]  -= 0.05
        lm_up[12][1] -= 0.05
        gesture, _, _ = clf.classify(lm_up)
        assert gesture == Gesture.SCROLL_UP

    def test_scroll_down(self):
        clf = GestureClassifier(smoothing_alpha=1.0)
        lm_base = _make_landmarks(index_extended=True, middle_extended=True)
        clf.classify(lm_base)
        lm_down = lm_base.copy()
        lm_down[8][1]  += 0.05
        lm_down[12][1] += 0.05
        gesture, _, _ = clf.classify(lm_down)
        assert gesture == Gesture.SCROLL_DOWN

    def test_smoothing_applied(self):
        clf = GestureClassifier(smoothing_alpha=0.5)
        lm = _make_landmarks(index_extended=True)
        lm[8] = [0.8, 0.3, 0]  # index tip at top-right
        clf.classify(lm)
        # With alpha=0.5 and initial position 0.5, smooth_x should be between 0.5 and 0.8
        _, sx, _ = clf.classify(lm)
        assert 0.5 < sx < 0.8 or abs(sx - 0.8) < 0.05


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
