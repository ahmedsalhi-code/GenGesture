"""
GestureDeck - Vision-Based Desktop Control System
Main entry point
"""

import sys
import argparse
from gesturedeck.app import GestureDeckApp


def parse_args():
    parser = argparse.ArgumentParser(
        description="GestureDeck - Control your desktop with hand gestures"
    )
    parser.add_argument("--camera", type=int, default=0, help="Camera device index (default: 0)")
    parser.add_argument("--width", type=int, default=640, help="Camera capture width (default: 640)")
    parser.add_argument("--height", type=int, default=480, help="Camera capture height (default: 480)")
    parser.add_argument("--smoothing", type=float, default=0.2,
                        help="EMA smoothing factor 0.0-1.0 (default: 0.2, lower=smoother)")
    parser.add_argument("--confidence", type=float, default=0.85,
                        help="Hand detection confidence threshold (default: 0.85)")
    parser.add_argument("--no-gui", action="store_true", help="Run without overlay window")
    parser.add_argument("--debug", action="store_true", help="Show debug landmark info")
    return parser.parse_args()


def main():
    args = parse_args()
    print("=" * 55)
    print("  GestureDeck v1.0 — Vision-Based Desktop Control")
    print("=" * 55)
    print(f"  Camera : device {args.camera} @ {args.width}x{args.height}")
    print(f"  Smoothing alpha : {args.smoothing}")
    print(f"  Detection confidence : {args.confidence}")
    print()
    print("  CONTROLS:")
    print("   👍 Thumbs Up        → Toggle gesture control ON/OFF")
    print("   ☝️  Index finger     → Move cursor")
    print("   🤏 Thumb+Index pinch → Left click")
    print("   🤏 Thumb+Middle pinch→ Right click")
    print("   ✌️  Two fingers up    → Scroll")
    print("   🖐️  Open palm (1s)   → Confirm / Enter")
    print("   ✊ Fist (1s)         → Cancel / Escape")
    print("   4️⃣  4 fingers swipe  → Switch window (Alt+Tab)")
    print()
    print("  Press Q or ESC in the overlay window to quit.")
    print("=" * 55)

    app = GestureDeckApp(
        camera_index=args.camera,
        capture_width=args.width,
        capture_height=args.height,
        smoothing_alpha=args.smoothing,
        detection_confidence=args.confidence,
        show_gui=not args.no_gui,
        debug=args.debug,
    )
    app.run()


if __name__ == "__main__":
    main()
