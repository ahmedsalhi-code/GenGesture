"""
GestureDeck Configuration GUI
Allows users to adjust sensitivity, smoothing, and gesture mappings at runtime.
Built with Tkinter (stdlib, no extra dependencies).
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading


class ConfigGUI:
    """
    Simple Tkinter GUI that wraps a GestureDeckApp and lets users tweak settings.
    Runs the GUI on the main thread and the capture loop in a daemon thread.
    """

    def __init__(self, app):
        self.app = app
        self.root = tk.Tk()
        self.root.title("GestureDeck — Control Panel")
        self.root.resizable(False, False)
        self._build_ui()

    def _build_ui(self):
        root = self.root
        root.configure(bg="#1e1e2e")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", background="#1e1e2e", foreground="#cdd6f4")
        style.configure("TScale", background="#1e1e2e")
        style.configure("TButton", background="#313244", foreground="#cdd6f4",
                        relief="flat", padding=6)
        style.configure("TFrame", background="#1e1e2e")

        # ── Title ────────────────────────────────────────────────────────
        tk.Label(root, text="⚙ GestureDeck Control Panel",
                 bg="#1e1e2e", fg="#89b4fa",
                 font=("Helvetica", 14, "bold")).pack(pady=(14, 6))

        frame = ttk.Frame(root, padding=12)
        frame.pack(fill="both", expand=True)

        # ── Smoothing alpha ──────────────────────────────────────────────
        self._alpha_var = tk.DoubleVar(value=self.app.classifier.alpha)
        ttk.Label(frame, text="Cursor Smoothing (α)").grid(row=0, column=0, sticky="w", pady=4)
        alpha_scale = ttk.Scale(frame, from_=0.05, to=0.95,
                                variable=self._alpha_var, orient="horizontal",
                                length=200,
                                command=lambda v: self._set_alpha(float(v)))
        alpha_scale.grid(row=0, column=1, padx=8)
        self._alpha_lbl = ttk.Label(frame, text=f"{self.app.classifier.alpha:.2f}")
        self._alpha_lbl.grid(row=0, column=2)

        # ── Pinch threshold ──────────────────────────────────────────────
        self._pinch_var = tk.DoubleVar(value=self.app.classifier.PINCH_THRESHOLD)
        ttk.Label(frame, text="Pinch Sensitivity").grid(row=1, column=0, sticky="w", pady=4)
        pinch_scale = ttk.Scale(frame, from_=0.03, to=0.15,
                                variable=self._pinch_var, orient="horizontal",
                                length=200,
                                command=lambda v: self._set_pinch(float(v)))
        pinch_scale.grid(row=1, column=1, padx=8)
        self._pinch_lbl = ttk.Label(frame, text=f"{self.app.classifier.PINCH_THRESHOLD:.3f}")
        self._pinch_lbl.grid(row=1, column=2)

        # ── Scroll speed ─────────────────────────────────────────────────
        self._scroll_var = tk.IntVar(value=self.app.controller.SCROLL_SPEED)
        ttk.Label(frame, text="Scroll Speed").grid(row=2, column=0, sticky="w", pady=4)
        scroll_scale = ttk.Scale(frame, from_=1, to=10,
                                 variable=self._scroll_var, orient="horizontal",
                                 length=200,
                                 command=lambda v: self._set_scroll(int(float(v))))
        scroll_scale.grid(row=2, column=1, padx=8)
        self._scroll_lbl = ttk.Label(frame, text=str(self.app.controller.SCROLL_SPEED))
        self._scroll_lbl.grid(row=2, column=2)

        # ── Status label ─────────────────────────────────────────────────
        self._status_lbl = tk.Label(root, text="● PAUSED — show 👍 to activate",
                                    bg="#1e1e2e", fg="#f38ba8",
                                    font=("Helvetica", 11))
        self._status_lbl.pack(pady=(4, 0))

        # ── Buttons ──────────────────────────────────────────────────────
        btn_frame = ttk.Frame(root, padding=(12, 8))
        btn_frame.pack()
        ttk.Button(btn_frame, text="Reset Defaults",
                   command=self._reset_defaults).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Quit",
                   command=self._quit).pack(side="left", padx=6)

        # Gesture reference
        ref = (
            "  ☝ Index only → Move cursor\n"
            "  🤏 Thumb+Index pinch → Left click\n"
            "  🤏 Thumb+Middle pinch → Right click\n"
            "  ✌ Two fingers → Scroll up/down\n"
            "  🖐 Open palm (1s) → Confirm/Enter\n"
            "  ✊ Fist (1s) → Cancel/Escape\n"
            "  4 fingers swipe → Switch window\n"
            "  👍 Thumbs up → Toggle control"
        )
        tk.Label(root, text=ref, bg="#1e1e2e", fg="#a6e3a1",
                 font=("Courier", 10), justify="left").pack(pady=(4, 12), padx=16)

        # Poll status
        self._poll_status()

    def _set_alpha(self, v):
        self.app.classifier.alpha = round(v, 2)
        self._alpha_lbl.config(text=f"{v:.2f}")

    def _set_pinch(self, v):
        self.app.classifier.PINCH_THRESHOLD = round(v, 3)
        self._pinch_lbl.config(text=f"{v:.3f}")

    def _set_scroll(self, v):
        self.app.controller.SCROLL_SPEED = v
        self._scroll_lbl.config(text=str(v))

    def _reset_defaults(self):
        self._set_alpha(0.2)
        self._alpha_var.set(0.2)
        self._set_pinch(0.07)
        self._pinch_var.set(0.07)
        self._set_scroll(3)
        self._scroll_var.set(3)

    def _poll_status(self):
        active = self.app._control_active
        if active:
            self._status_lbl.config(text="● ACTIVE — gesture control ON", fg="#a6e3a1")
        else:
            self._status_lbl.config(text="● PAUSED — show 👍 to activate", fg="#f38ba8")
        self.root.after(500, self._poll_status)

    def _quit(self):
        self.root.destroy()

    def run_with_app(self):
        """
        Runs the GestureDeck capture loop in a background thread
        and shows the config GUI on the main thread.
        """
        import threading

        def _app_loop():
            try:
                self.app.run()
            finally:
                self.root.after(0, self.root.destroy)

        t = threading.Thread(target=_app_loop, daemon=True)
        t.start()
        self.root.mainloop()
