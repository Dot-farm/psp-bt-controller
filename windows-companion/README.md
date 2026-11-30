# PSP BT Gamepad — Windows Companion

The Windows Companion is a desktop application for connecting the Android PSP BT Gamepad to a Windows PC. It displays a QR code containing the PC's local IPv4 address, UDP port and temporary pairing PIN.

## Download and run

The project GitHub Actions workflow builds a standalone Windows executable.

1. Open the repository's **Actions** tab.
2. Open the latest successful **Build Android APK and Windows Companion** workflow run for the branch you want.
3. Download the **PSP-BT-Gamepad-Windows** artifact.
4. Extract the ZIP file.
5. Run PSP-BT-Gamepad.exe.
6. Allow it on your trusted **Private** network if Windows Firewall asks.
7. Scan the QR code from the Android app using **Scan Windows QR**.

The executable bundles Python and the Python packages used by the companion. You do not need to install Python, create a virtual environment, run pip, or open Command Prompt to use the desktop app.

## One-time Windows driver requirement

The virtual Xbox 360 controller still requires a compatible Windows virtual gamepad driver. The current vgamepad integration uses ViGEmBus. This is a separate Windows system driver, not a Python package, so it cannot safely be replaced by bundling Python files into the application.

ViGEmBus is an archived and retired upstream project. Treat this integration as a prototype dependency; future Windows compatibility and security fixes are not guaranteed. Only use a driver installation you trust. Do not disable Windows security features or bypass driver-signing warnings.

If the desktop app reports that the virtual gamepad driver is unavailable, the app itself may still open, but Windows cannot create the virtual Xbox controller until the compatible driver is installed.

## Connect your Android phone

1. Connect the Windows PC and Android phone to the same trusted local Wi-Fi network.
2. Open the Windows Companion.
3. Wait for the connection status to show that the receiver is ready.
4. Open PSP BT Gamepad on Android.
5. Tap **Scan Windows QR**.
6. Point the camera at the QR code displayed by the Windows Companion.
7. The Android app reads the address and PIN, fills in the connection details and starts connecting.
8. Keep the Windows Companion open while playing.

The QR code contains connection details only. It does not connect devices by itself; both devices still need to be able to communicate over the local network.

## Use with PPSSPP

After the phone connects:

1. Open PPSSPP on Windows.
2. Open **Settings → Controls → Control mapping**.
3. Select the virtual Xbox 360 controller if PPSSPP has not selected it automatically.
4. Map the PSP controls and test the buttons and analog stick.

## Troubleshooting

- **QR scan works but the phone cannot connect:** confirm both devices are on the same Wi-Fi network and that Windows Firewall allows the app on a trusted Private network.
- **QR code shows 127.0.0.1:** connect the PC to the intended Wi-Fi network and click **Refresh QR Code**.
- **Driver unavailable:** the compatible Windows virtual gamepad driver is a separate requirement; see the driver note above.
- **PPSSPP does not respond:** select the virtual Xbox controller in PPSSPP and map its buttons.
- **Phone disconnects:** keep the desktop app open and check Wi-Fi stability.

## Network and security

- The receiver listens on UDP port 26760.
- The QR code includes a temporary six-digit pairing PIN.
- The PIN is a basic local-network pairing check, not encryption.
- Use the app only on a trusted private network.
- Do not expose UDP port 26760 to the public internet or configure router port forwarding.
- The receiver accepts one active phone at a time and releases controller inputs after 1.5 seconds without a valid state packet.

## Build from source

Requirements: Windows 10/11 and Python 3.11.

Run build_windows.bat from this directory. It creates a build-only virtual environment, installs the packaging dependencies and creates dist/PSP-BT-Gamepad.exe.

The build sets VGAMEPAD_SKIP_VIGEMBUS_INSTALL=true because the Windows driver is a separate prerequisite and should not be silently installed by a packaging script.

For Android setup, project structure and Bluetooth HID mode, see the main project README.
