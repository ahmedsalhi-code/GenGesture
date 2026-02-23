"""
GestureDeck GUI Launcher
Run this script to open the full config panel alongside the gesture control window.
"""

from gesturedeck.app import GestureDeckApp
from gesturedeck.config_gui import ConfigGUI


def main():
    app = GestureDeckApp(
        camera_index=0,
        capture_width=640,
        capture_height=480,
        smoothing_alpha=0.2,
        detection_confidence=0.85,
        show_gui=True,
        debug=False,
    )
    gui = ConfigGUI(app)
    gui.run_with_app()


if __name__ == "__main__":
    main()
