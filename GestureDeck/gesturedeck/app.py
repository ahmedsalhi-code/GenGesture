"""
GestureDeck Application Orchestrator
Ties all modules together in the main processing loop.
"""

import time
import collections
from .camera import CameraCapture
from .detector import HandDetector
from .classifier import GestureClassifier, Gesture
from .controller import DesktopController


class GestureDeckApp:
    """Main application class — runs the gesture recognition pipeline."""

    def __init__(
        self,
        camera_index: int = 0,
        capture_width: int = 640,
        capture_height: int = 480,
        smoothing_alpha: float = 0.2,
        detection_confidence: float = 0.85,
        show_gui: bool = True,
        debug: bool = False,
    ):
        self.show_gui = show_gui
        self.debug = debug

        # Initialise modules
        self.camera = CameraCapture(
            device=camera_index,
            width=capture_width,
            height=capture_height,
        )
        self.detector = HandDetector(
            max_hands=1,
            detection_confidence=detection_confidence,
        )
        self.classifier = GestureClassifier(smoothing_alpha=smoothing_alpha)
        self.controller = DesktopController()

        # State
        self._control_active = False   # starts paused; thumbs-up to activate
        self._toggle_cooldown = 0.0
        self._fps_deque = collections.deque(maxlen=30)

    def run(self):
        """Main loop."""
        self.camera.open()
        print("[GestureDeck] Camera opened. Show 👍 to start gesture control.")

        try:
            while True:
                t0 = time.perf_counter()

                # 1. Capture
                raw_frame = self.camera.read_raw()
                if raw_frame is None:
                    print("[GestureDeck] WARNING: Empty frame received.")
                    continue

                # 2. Pre-process
                bgr_frame, rgb_frame = self.camera.preprocess(raw_frame)

                # 3. Detect hand landmarks
                hands = self.detector.process(rgb_frame)

                # 4. Classify gesture
                gesture = Gesture.NONE
                smooth_x, smooth_y = 0.5, 0.5
                gesture_name = ""

                if hands:
                    gesture, smooth_x, smooth_y = self.classifier.classify(hands[0])
                    gesture_name = gesture.name.replace("_", " ")

                # 5. Handle mode toggle (thumbs up)
                now = time.time()
                if gesture == Gesture.PAUSE_CONTROL and now > self._toggle_cooldown:
                    self._control_active = not self._control_active
                    self._toggle_cooldown = now + 1.2
                    state = "ACTIVE ✅" if self._control_active else "PAUSED ⏸"
                    print(f"[GestureDeck] Control mode: {state}")

                # 6. Execute desktop action (only if active)
                if self._control_active and gesture != Gesture.PAUSE_CONTROL:
                    self.controller.execute(gesture, smooth_x, smooth_y)

                # 7. FPS calculation
                t1 = time.perf_counter()
                self._fps_deque.append(1.0 / max(t1 - t0, 1e-9))
                fps = sum(self._fps_deque) / len(self._fps_deque)

                # 8. Render overlay
                if self.show_gui:
                    overlay = self.camera.draw_overlay(
                        bgr_frame,
                        hands if hands else [],
                        gesture_name if gesture != Gesture.PAUSE_CONTROL else "TOGGLE",
                        self._control_active,
                        fps,
                        self.debug,
                    )
                    self.camera.show(overlay)
                    if self.camera.should_quit():
                        break
                else:
                    # Headless: print gesture name to terminal
                    if gesture != Gesture.NONE:
                        print(f"[Gesture] {gesture_name}")

        except KeyboardInterrupt:
            print("\n[GestureDeck] Interrupted by user.")
        finally:
            self.controller._end_drag()  # safety: release any held mouse button
            self.detector.close()
            self.camera.release()
            print("[GestureDeck] Shutdown complete.")
