"""
Module 5 — Desktop Controller
Maps classified gestures to OS-level mouse/keyboard actions via PyAutoGUI.
"""

import time
import pyautogui
import pyautogui as pag

from .classifier import Gesture

# Safety: disable pyautogui's fail-safe in production use.
# Users can re-enable it if they want the corner-escape.
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.0  # Remove built-in delay for low latency


class DesktopController:
    """
    Executes desktop actions based on gesture classifications.
    Includes:
      - Coordinate mapping from normalised [0,1] to screen pixels
      - Drag state management
      - Scroll velocity scaling
    """

    SCROLL_SPEED     = 3      # scroll units per gesture frame
    ZOOM_SCROLL_SPEED = 2

    def __init__(self, screen_width: int = None, screen_height: int = None):
        sw, sh = pag.size()
        self.screen_w = screen_width or sw
        self.screen_h = screen_height or sh

        self._is_dragging = False
        self._last_gesture = Gesture.NONE

        # Cooldowns to prevent event flooding
        self._last_click_exec   = 0.0
        self._last_confirm_exec = 0.0
        self._last_cancel_exec  = 0.0
        self._last_switch_exec  = 0.0

    def execute(self, gesture: Gesture, norm_x: float, norm_y: float):
        """
        Execute the desktop action for the given gesture.
        norm_x, norm_y are smoothed normalised cursor coords in [0,1].
        """
        px = int(norm_x * self.screen_w)
        py = int(norm_y * self.screen_h)
        now = time.time()

        if gesture == Gesture.MOVE_CURSOR:
            self._end_drag()
            pag.moveTo(px, py)

        elif gesture == Gesture.LEFT_CLICK:
            if now - self._last_click_exec > 0.25:
                self._end_drag()
                pag.click(px, py)
                self._last_click_exec = now

        elif gesture == Gesture.RIGHT_CLICK:
            if now - self._last_click_exec > 0.35:
                self._end_drag()
                pag.rightClick(px, py)
                self._last_click_exec = now

        elif gesture == Gesture.DOUBLE_CLICK:
            if now - self._last_click_exec > 0.4:
                self._end_drag()
                pag.doubleClick(px, py)
                self._last_click_exec = now

        elif gesture == Gesture.CLICK_DRAG:
            if not self._is_dragging:
                pag.mouseDown()
                self._is_dragging = True
            pag.moveTo(px, py)

        elif gesture == Gesture.SCROLL_UP:
            self._end_drag()
            pag.scroll(self.SCROLL_SPEED)

        elif gesture == Gesture.SCROLL_DOWN:
            self._end_drag()
            pag.scroll(-self.SCROLL_SPEED)

        elif gesture == Gesture.ZOOM_IN:
            self._end_drag()
            pag.hotkey('ctrl', 'equal')

        elif gesture == Gesture.ZOOM_OUT:
            self._end_drag()
            pag.hotkey('ctrl', 'minus')

        elif gesture == Gesture.TASK_CONFIRM:
            if now - self._last_confirm_exec > 1.5:
                self._end_drag()
                pag.press('enter')
                self._last_confirm_exec = now

        elif gesture == Gesture.TASK_CANCEL:
            if now - self._last_cancel_exec > 1.5:
                self._end_drag()
                pag.press('escape')
                self._last_cancel_exec = now

        elif gesture == Gesture.WINDOW_SWITCH_R:
            if now - self._last_switch_exec > 0.8:
                self._end_drag()
                pag.hotkey('alt', 'tab')
                self._last_switch_exec = now

        elif gesture == Gesture.WINDOW_SWITCH_L:
            if now - self._last_switch_exec > 0.8:
                self._end_drag()
                pag.hotkey('alt', 'shift', 'tab')
                self._last_switch_exec = now

        elif gesture == Gesture.NONE:
            self._end_drag()

        self._last_gesture = gesture

    def _end_drag(self):
        if self._is_dragging:
            pag.mouseUp()
            self._is_dragging = False
