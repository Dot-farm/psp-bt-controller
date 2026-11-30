"""PSP BT Gamepad — Windows desktop companion."""

import json
import secrets
import threading
import tkinter as tk

import qrcode
from PIL import ImageTk

from receiver import PORT, get_local_ipv4, run_receiver

BACKGROUND = "#0B1220"
PANEL = "#121E30"
TEXT = "#F2F5FA"
MUTED = "#8D9BB0"
ACCENT = "#71D8C5"


class CompanionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PSP BT Gamepad — Windows Companion")
        self.root.geometry("720x500")
        self.root.minsize(650, 460)
        self.root.configure(bg=BACKGROUND)
        self.stop_event = threading.Event()
        self.pin = f"{secrets.randbelow(1_000_000):06d}"
        self.ip_address = get_local_ipv4()
        self.qr_photo = None

        self._build_ui()
        self._refresh_qr()

        self.receiver_thread = threading.Thread(
            target=run_receiver,
            args=(self.stop_event, self.pin, self._receiver_status),
            daemon=True,
        )
        self.receiver_thread.start()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _build_ui(self):
        outer = tk.Frame(self.root, bg=BACKGROUND, padx=28, pady=24)
        outer.pack(fill="both", expand=True)

        header = tk.Frame(outer, bg=BACKGROUND)
        header.pack(fill="x", pady=(0, 18))
        tk.Label(
            header, text="PSP BT GAMEPAD", bg=BACKGROUND, fg=TEXT,
            font=("Segoe UI", 20, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header, text="WINDOWS COMPANION  /  WIRELESS PC CONNECTION",
            bg=BACKGROUND, fg=MUTED, font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(4, 0))

        content = tk.Frame(outer, bg=BACKGROUND)
        content.pack(fill="both", expand=True)

        qr_panel = tk.Frame(content, bg=PANEL, padx=18, pady=18)
        qr_panel.pack(side="left", fill="y")
        tk.Label(
            qr_panel, text="SCAN TO CONNECT", bg=PANEL, fg=TEXT,
            font=("Segoe UI", 11, "bold"),
        ).pack(pady=(0, 12))
        self.qr_label = tk.Label(qr_panel, bg="white", width=232, height=232)
        self.qr_label.pack()
        tk.Button(
            qr_panel, text="REFRESH QR CODE", command=self._refresh_qr,
            bg="#20334A", fg=TEXT, activebackground="#2B4562",
            activeforeground=TEXT, relief="flat", padx=12, pady=8,
            font=("Segoe UI", 9, "bold"), cursor="hand2",
        ).pack(fill="x", pady=(12, 0))

        details = tk.Frame(content, bg=BACKGROUND, padx=26)
        details.pack(side="left", fill="both", expand=True)
        self.status_var = tk.StringVar(value="Starting Windows receiver…")
        tk.Label(
            details, text="CONNECTION STATUS", bg=BACKGROUND, fg=MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(6, 7))
        tk.Label(
            details, textvariable=self.status_var, bg=PANEL, fg=ACCENT,
            font=("Segoe UI", 11, "bold"), justify="left",
            wraplength=350, padx=14, pady=14, anchor="w",
        ).pack(fill="x")

        self._detail(details, "PC ADDRESS", self.ip_address)
        self._detail(details, "PAIRING PIN", self.pin)

        tk.Label(
            details,
            text=(
                "1. Connect your phone and PC to the same trusted Wi-Fi.\n"
                "2. Open PSP BT Gamepad on Android.\n"
                "3. Tap Scan Windows QR and point the camera at this code.\n"
                "4. The app fills in the connection details and connects."
            ),
            bg=BACKGROUND, fg=TEXT, justify="left",
            font=("Segoe UI", 10), wraplength=360,
        ).pack(anchor="w", pady=(20, 12))
        tk.Label(
            details,
            text=(
                "Keep this app open while playing. A compatible virtual "
                "gamepad driver is still required by Windows."
            ),
            bg=BACKGROUND, fg=MUTED, justify="left",
            font=("Segoe UI", 9), wraplength=360,
        ).pack(anchor="w")

        tk.Label(
            outer, text="LOCAL NETWORK ONLY  •  UDP 26760",
            bg=BACKGROUND, fg=MUTED, font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(16, 0))

    def _detail(self, parent, title, value):
        tk.Label(
            parent, text=title, bg=BACKGROUND, fg=MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(16, 4))
        tk.Label(
            parent, text=value, bg=BACKGROUND, fg=TEXT,
            font=("Consolas", 14, "bold"),
        ).pack(anchor="w")

    def _refresh_qr(self):
        self.ip_address = get_local_ipv4()
        payload = {
            "type": "pspbt-connect",
            "ip": self.ip_address,
            "port": PORT,
            "pin": self.pin,
        }
        image = qrcode.make(json.dumps(payload)).resize((232, 232))
        self.qr_photo = ImageTk.PhotoImage(image)
        self.qr_label.configure(image=self.qr_photo)

    def _receiver_status(self, message):
        self.root.after(0, self.status_var.set, message)

    def close(self):
        self.stop_event.set()
        self.root.after(150, self.root.destroy)


def main():
    root = tk.Tk()
    CompanionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
