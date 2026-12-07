"""
PSP BT Gamepad - Windows desktop companion.

Displays a QR code for the Android app and runs the virtual gamepad receiver.
"""

import json
import os
import sys
import secrets
import socket
import threading
import time
import tkinter as tk
from datetime import datetime

import qrcode
from PIL import Image, ImageTk

from receiver import PORT, run_receiver

DARK = "#050D1E"
PANEL = "#0D1B32"
TEXT = "#F4F8FF"
MUTED = "#A8B8D0"
ACCENT = "#35D5EB"
BUTTON = "#1B3150"
VIOLET = "#8B5CF6"


def get_local_ipv4():
    """Find the local IPv4 address selected for the active network route."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # UDP connect selects a route; it does not send a packet to this address.
        probe.connect(("8.8.8.8", 80))
        address = probe.getsockname()[0]
    finally:
        probe.close()
    if not address or address.startswith("127."):
        raise RuntimeError("No active Wi-Fi/LAN IPv4 address was found.")
    return address


class CompanionWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("PSP BT Gamepad — Windows Companion")
        self.root.geometry("920x620")
        self.root.minsize(820, 560)
        self.root.configure(bg=DARK)
        asset_root = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(asset_root, "assets", "psp_bt_gamepad.png")
        try:
            self.root.iconbitmap(os.path.join(asset_root, "assets", "psp_bt_gamepad.ico"))
        except Exception:
            pass
        self.stop_event = None
        self.receiver_thread = None
        self.qr_photo = None
        self.session_token = None

        header = tk.Frame(root, bg=DARK)
        header.pack(fill="x", padx=30, pady=(22, 8))
        try:
            self.logo_photo = ImageTk.PhotoImage(Image.open(logo_path).convert("RGBA").resize((64, 64)))
            tk.Label(header, image=self.logo_photo, bg=DARK).pack(side="left", padx=(0, 16))
        except Exception:
            self.logo_photo = None
        brand = tk.Frame(header, bg=DARK)
        brand.pack(side="left", fill="y")
        tk.Label(brand, text="PSP BT GAMEPAD", bg=DARK, fg=TEXT,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w")
        tk.Label(brand, text="PLAY  •  CONNECT  •  ENJOY", bg=DARK, fg=ACCENT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(3, 0))
        tk.Label(header, text="WINDOWS COMPANION", bg=DARK, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="right", anchor="center")

        body = tk.Frame(root, bg=DARK)
        body.pack(fill="both", expand=True, padx=28, pady=16)
        qr_panel = tk.Frame(body, bg=PANEL, padx=22, pady=20, highlightthickness=1, highlightbackground="#24466B")
        qr_panel.pack(side="left", fill="y")
        tk.Label(qr_panel, text="SCAN TO CONNECT", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(pady=(0, 12))
        self.qr_label = tk.Label(
            qr_panel, text="Start a session\nto generate your QR code",
            width=34, height=16, bg="#FFFFFF", fg="#536174",
            font=("Segoe UI", 10), justify="center"
        )
        self.qr_label.pack()
        self.address_label = tk.Label(qr_panel, text="No active session",
                                      bg=PANEL, fg=MUTED, font=("Segoe UI", 9))
        self.address_label.pack(pady=(12, 0))

        info = tk.Frame(body, bg=DARK)
        info.pack(side="left", fill="both", expand=True, padx=(24, 0))
        tk.Label(info, text="Connect your phone", bg=DARK, fg=TEXT,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w", pady=(8, 12))
        instructions = (
            "1. Connect the phone and PC to the same trusted Wi-Fi network.\n\n"
            "2. Click Start Session. This window creates a temporary QR code.\n\n"
            "3. Open PSP BT Gamepad on Android and tap Scan Windows QR.\n\n"
            "4. Point the phone camera at the QR code. The app connects automatically.\n\n"
            "5. Keep this window open while playing. Open PPSSPP and select the virtual Xbox controller."
        )
        tk.Label(info, text=instructions, bg=DARK, fg=MUTED,
                 font=("Segoe UI", 11), justify="left", wraplength=360).pack(anchor="w")

        controls = tk.Frame(info, bg=DARK)
        controls.pack(anchor="w", pady=(24, 10))
        self.start_button = tk.Button(
            controls, text="START SESSION", command=self.start_session,
            bg=ACCENT, fg="#07111F", activebackground="#91E6D6",
            relief="flat", padx=16, pady=10, font=("Segoe UI", 9, "bold"))
        self.start_button.pack(side="left")
        self.refresh_button = tk.Button(
            controls, text="NEW QR", command=self.start_session,
            bg=BUTTON, fg=TEXT, activebackground="#2B4564",
            relief="flat", padx=16, pady=10, font=("Segoe UI", 9, "bold"),
            state="disabled")
        self.refresh_button.pack(side="left", padx=(8, 0))
        self.stop_button = tk.Button(
            controls, text="STOP", command=self.stop_session,
            bg=BUTTON, fg=TEXT, activebackground="#2B4564",
            relief="flat", padx=16, pady=10, font=("Segoe UI", 9, "bold"),
            state="disabled")
        self.stop_button.pack(side="left", padx=(8, 0))
        self.status_label = tk.Label(
            info, text="Status: stopped", bg=DARK, fg=ACCENT,
            font=("Segoe UI", 10, "bold"), wraplength=330, justify="left")
        self.status_label.pack(anchor="w", pady=(8, 0))

        tk.Label(root, text="Local network only  •  QR sessions expire after 15 minutes",
                 bg=DARK, fg="#66778E", font=("Segoe UI", 8)).pack(side="bottom", pady=(0, 16))
        self.root.protocol("WM_DELETE_WINDOW", self.close_window)

    def set_status(self, message):
        self.root.after(0, lambda: self.status_label.configure(text=f"Status: {message}"))

    def start_session(self):
        self.stop_receiver_thread()
        try:
            host = get_local_ipv4()
        except Exception as error:
            self.set_status(str(error))
            return

        token = secrets.token_urlsafe(32)
        expires_at = int(time.time() + 15 * 60)
        payload = {
            "type": "psp-bt-gamepad",
            "version": 1,
            "host": host,
            "port": PORT,
            "token": token,
            "expires_at": expires_at,
        }
        qr_image = qrcode.make(json.dumps(payload, separators=(",", ":")))
        self.qr_photo = ImageTk.PhotoImage(qr_image.resize((300, 300)))
        self.qr_label.configure(image=self.qr_photo, text="", width=300, height=300)
        expiry = datetime.fromtimestamp(expires_at).strftime("%H:%M")
        self.address_label.configure(text=f"{host}:{PORT}  •  Expires {expiry}")
        self.session_token = token

        self.stop_event = threading.Event()
        self.receiver_thread = threading.Thread(
            target=run_receiver,
            args=(token, expires_at, self.set_status, self.stop_event),
            daemon=True,
            name="PSP-BT-Receiver")
        self.receiver_thread.start()
        self.set_status(f"Session ready on {host}. Scan the QR code.")
        self.start_button.configure(state="disabled")
        self.refresh_button.configure(state="normal")
        self.stop_button.configure(state="normal")

    def stop_receiver_thread(self):
        if self.stop_event:
            self.stop_event.set()
        if self.receiver_thread and self.receiver_thread.is_alive():
            self.receiver_thread.join(timeout=1.5)
        self.receiver_thread = None
        self.stop_event = None

    def stop_session(self):
        self.stop_receiver_thread()
        self.session_token = None
        self.qr_photo = None
        self.qr_label.configure(image="", text="Session stopped")
        self.address_label.configure(text="No active session")
        self.start_button.configure(state="normal")
        self.refresh_button.configure(state="disabled")
        self.stop_button.configure(state="disabled")
        self.set_status("stopped")

    def close_window(self):
        self.stop_receiver_thread()
        self.root.destroy()


def main():
    root = tk.Tk()
    CompanionWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
