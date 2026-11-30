"""Shared PSP BT Gamepad Windows receiver."""

import json
import socket
import threading
import time

import vgamepad as vg

HOST = "0.0.0.0"
PORT = 26760
STALE_AFTER_SECONDS = 1.5

BUTTON_MAP = {
    0: vg.XUSB_BUTTON.XUSB_GAMEPAD_A,
    1: vg.XUSB_BUTTON.XUSB_GAMEPAD_B,
    2: vg.XUSB_BUTTON.XUSB_GAMEPAD_X,
    3: vg.XUSB_BUTTON.XUSB_GAMEPAD_Y,
    4: vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER,
    5: vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER,
    6: vg.XUSB_BUTTON.XUSB_GAMEPAD_BACK,
    7: vg.XUSB_BUTTON.XUSB_GAMEPAD_START,
    8: vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_UP,
    9: vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_DOWN,
    10: vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_LEFT,
    11: vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_RIGHT,
}


def get_local_ipv4():
    """Return the IPv4 address Windows will use for LAN traffic."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("192.0.2.1", 80))
        address = probe.getsockname()[0]
        if not address.startswith("127."):
            return address
    except OSError:
        pass
    finally:
        probe.close()

    try:
        for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            address = item[4][0]
            if not address.startswith("127."):
                return address
    except OSError:
        pass
    return "127.0.0.1"


def apply_state(gamepad, buttons, x_axis, y_axis):
    gamepad.reset()
    for bit, button in BUTTON_MAP.items():
        if buttons & (1 << bit):
            gamepad.press_button(button=button)

    x_value = max(-32768, min(32767, int(x_axis * 32767 / 127)))
    y_value = max(-32768, min(32767, int(-y_axis * 32767 / 127)))
    gamepad.left_joystick(x_value=x_value, y_value=y_value)
    gamepad.update()


def run_receiver(stop_event, pairing_pin, on_status=None):
    """Run the UDP receiver until stop_event is set."""
    report = on_status or print
    gamepad = None
    sock = None
    active_client = None
    last_packet_at = 0.0

    try:
        try:
            gamepad = vg.VX360Gamepad()
        except Exception as error:
            report(
                "Virtual gamepad driver unavailable. Install a compatible "
                f"ViGEmBus driver, then restart this app. Details: {error}"
            )
            return

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((HOST, PORT))
        sock.settimeout(0.25)
        report(f"Ready — listening on UDP port {PORT}")

        while not stop_event.is_set():
            try:
                raw, client = sock.recvfrom(2048)
                message = json.loads(raw.decode("utf-8"))
                if message.get("pin") != pairing_pin:
                    continue

                client_ip = client[0]
                if message.get("type") == "hello":
                    if active_client is None or active_client == client_ip:
                        active_client = client_ip
                        last_packet_at = time.monotonic()
                        report(f"Connected to Android device at {client_ip}")
                    continue

                if message.get("type") == "state":
                    if active_client is None:
                        active_client = client_ip
                        report(f"Connected to Android device at {client_ip}")
                    if client_ip != active_client:
                        continue
                    last_packet_at = time.monotonic()
                    apply_state(
                        gamepad,
                        int(message.get("buttons", 0)),
                        int(message.get("x", 0)),
                        int(message.get("y", 0)),
                    )

            except socket.timeout:
                if last_packet_at and time.monotonic() - last_packet_at > STALE_AFTER_SECONDS:
                    gamepad.reset()
                    active_client = None
                    last_packet_at = 0.0
                    report("Phone disconnected — controller inputs released.")
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError) as error:
                report(f"Ignored invalid controller packet: {error}")

    except OSError as error:
        report(f"Could not start the receiver: {error}")
    finally:
        if gamepad is not None:
            try:
                gamepad.reset()
                gamepad.update()
            except Exception:
                pass
        if sock is not None:
            sock.close()
        report("Receiver stopped.")


def main():
    import secrets

    pin = f"{secrets.randbelow(1_000_000):06d}"
    stop_event = threading.Event()
    print(f"PSP BT Gamepad receiver — UDP {PORT}")
    print(f"Pairing PIN: {pin}")
    print("Press Ctrl+C to stop.")
    try:
        run_receiver(stop_event, pin)
    except KeyboardInterrupt:
        stop_event.set()


if __name__ == "__main__":
    main()
