"""
PSP BT Gamepad - Windows controller receiver.

The desktop app supplies a short-lived pairing token. The Android app sends
controller state over the trusted local Wi-Fi network; this receiver exposes
that state as a virtual Xbox 360 controller through vgamepad.
"""

import json
import secrets
import socket
import threading
import time

HOST = "0.0.0.0"
PORT = 26760
STALE_AFTER_SECONDS = 1.5


BUTTON_MAP = {
    0: "XUSB_GAMEPAD_A",                  # Cross
    1: "XUSB_GAMEPAD_B",                  # Circle
    2: "XUSB_GAMEPAD_X",                  # Square
    3: "XUSB_GAMEPAD_Y",                  # Triangle
    4: "XUSB_GAMEPAD_LEFT_SHOULDER",      # L
    5: "XUSB_GAMEPAD_RIGHT_SHOULDER",     # R
    6: "XUSB_GAMEPAD_BACK",               # Select
    7: "XUSB_GAMEPAD_START",              # Start
    8: "XUSB_GAMEPAD_DPAD_UP",
    9: "XUSB_GAMEPAD_DPAD_DOWN",
    10: "XUSB_GAMEPAD_DPAD_LEFT",
    11: "XUSB_GAMEPAD_DPAD_RIGHT",
}


def _notify(callback, message):
    if callback:
        callback(message)


def run_receiver(pairing_token, expires_at, on_status=None, stop_event=None):
    """Run the UDP receiver until stopped or its QR pairing session expires."""
    if stop_event is None:
        stop_event = threading.Event()

    gamepad = None
    sock = None
    try:
        try:
            import vgamepad as vg
        except ImportError:
            _notify(
                on_status,
                "vgamepad is missing. Install the Windows companion requirements, then restart."
            )
            return

        try:
            gamepad = vg.VX360Gamepad()
        except Exception:
            _notify(
                on_status,
                "Virtual controller could not start. Check that a compatible ViGEmBus driver is installed."
            )
            return

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((HOST, PORT))
        sock.settimeout(0.25)
        _notify(on_status, f"Listening on UDP {PORT}. Waiting for phone…")

        active_client = None
        last_packet_at = 0.0

        while not stop_event.is_set():
            if time.time() >= expires_at:
                gamepad.reset()
                _notify(on_status, "Pairing session expired. Create a new QR code.")
                break

            try:
                raw, client = sock.recvfrom(2048)
                message = json.loads(raw.decode("utf-8"))
                supplied_token = message.get("token") or message.get("pin")

                if not isinstance(supplied_token, str) or not secrets.compare_digest(
                    supplied_token, pairing_token
                ):
                    continue

                client_ip = client[0]
                message_type = message.get("type")

                if message_type == "hello":
                    if active_client is None or active_client == client_ip:
                        active_client = client_ip
                        last_packet_at = time.monotonic()
                        acknowledgement = json.dumps({
                            "type": "hello_ack",
                            "app": "PSP BT Gamepad",
                            "status": "connected",
                        }).encode("utf-8")
                        sock.sendto(acknowledgement, client)
                        _notify(on_status, f"Phone connected: {client_ip}")
                    continue

                if message_type == "state":
                    if active_client is None:
                        active_client = client_ip
                        _notify(on_status, f"Phone connected: {client_ip}")
                    if client_ip != active_client:
                        continue

                    last_packet_at = time.monotonic()
                    buttons = int(message.get("buttons", 0))
                    x_axis = int(message.get("x", 0))
                    y_axis = int(message.get("y", 0))

                    gamepad.reset()
                    for bit, name in BUTTON_MAP.items():
                        if buttons & (1 << bit):
                            gamepad.press_button(button=getattr(vg.XUSB_BUTTON, name))

                    x_value = max(-32768, min(32767, int(x_axis * 32767 / 127)))
                    # Android screen coordinates grow downward; XInput Y grows upward.
                    y_value = max(-32768, min(32767, int(-y_axis * 32767 / 127)))
                    gamepad.left_joystick(x_value=x_value, y_value=y_value)
                    gamepad.update()

            except socket.timeout:
                if last_packet_at and time.monotonic() - last_packet_at > STALE_AFTER_SECONDS:
                    gamepad.reset()
                    active_client = None
                    last_packet_at = 0.0
                    _notify(on_status, "Phone disconnected. Waiting for reconnection…")
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError):
                _notify(on_status, "Ignored an invalid controller packet.")

    except OSError as error:
        _notify(on_status, f"Receiver could not start: {error}")
    except Exception as error:
        _notify(on_status, f"Controller receiver error: {error}")
    finally:
        if gamepad:
            gamepad.reset()
        if sock:
            sock.close()
        _notify(on_status, "Receiver stopped.")


def main():
    """Legacy terminal mode, useful for diagnosing the receiver."""
    token = f"{secrets.randbelow(1_000_000):06d}"
    expires_at = time.time() + 15 * 60
    print(f"PSP BT Gamepad receiver listening on UDP {PORT}")
    print(f"Enter this pairing PIN in the Android app: {token}")
    print("This temporary PIN expires in 15 minutes. Press Ctrl+C to stop.")
    stop_event = threading.Event()
    try:
        run_receiver(token, expires_at, print, stop_event)
    except KeyboardInterrupt:
        stop_event.set()
        print("\nStopping receiver...")


if __name__ == "__main__":
    main()
