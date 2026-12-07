# PSP BT Gamepad — Windows companion

The Windows companion is the desktop side of PSP BT Gamepad. It displays a QR code that the Android app scans to connect, then turns the phone's button and joystick input into a virtual Xbox 360 controller for Windows games and emulators such as PPSSPP.

## 1. How the connection works

1. Start the Windows companion.
2. Click **START SESSION**. The window finds the PC's local IPv4 address, starts the controller receiver and displays a QR code.
3. Open PSP BT Gamepad on Android and tap **SCAN WINDOWS QR CODE**.
4. Allow camera access and scan the QR code on the PC screen.
5. Android validates the QR details and temporary token, then connects automatically.
6. The Windows window reports when the phone connects.
7. Open PPSSPP and select/map the virtual Xbox controller.

The phone and PC must be on the same reachable local network. A guest Wi-Fi network or router setting that isolates connected devices can prevent the connection.

    Android phone                           Windows PC
    ┌────────────────────────┐              ┌───────────────────────────┐
    │ PSP BT Gamepad         │              │ PSP BT Gamepad Companion  │
    │ Scan QR code           │              │ Desktop window            │
    │ Validate session token │              │ Display QR code           │
    │ Send controller input  │── local Wi-Fi▶│ Python UDP receiver       │
    └────────────────────────┘              │ UDP port 26760             │
                                            └─────────────┬─────────────┘
                                                          │
                                                          ▼
                                            ┌───────────────────────────┐
                                            │ vgamepad + ViGEmBus       │
                                            │ Virtual Xbox 360 pad      │
                                            └─────────────┬─────────────┘
                                                          │
                                                          ▼
                                            ┌───────────────────────────┐
                                            │ PPSSPP / compatible game  │
                                            └───────────────────────────┘

### Important terms

- **QR code:** A visual code containing the PC's local address, receiver port and temporary session token.
- **IPv4 address:** The PC's address on the local network. The Windows app finds it and places it in the QR code.
- **UDP port 26760:** The network endpoint used for controller messages.
- **Session token:** A random temporary value used to authorise the phone for this session. It expires after 15 minutes.
- **Python:** The language running the desktop window and receiver.
- **vgamepad:** The Python package that sends virtual Xbox controller input.
- **ViGEmBus:** The Windows virtual gamepad driver required by this prototype.

## 2. What you need

- Windows 10 or Windows 11.
- Python 3.10 or newer.
- The windows-companion folder from this repository.
- A compatible ViGEmBus virtual gamepad driver installation.
- PSP BT Gamepad installed on your Android phone.
- Phone and PC connected to the same trusted Wi-Fi network.

You do **not** need Android Studio on the PC. Tkinter is included with most standard Windows Python installations; make sure the Python installer includes the Tcl/Tk component.

### Check Python

1. Open **Command Prompt**.
2. Run:

    py --version

3. Confirm that Python 3.10 or newer is shown.

If py is not recognised, install Python from its official distribution and reopen Command Prompt.

## 3. Install the Windows companion

1. Open the repository folder in File Explorer.
2. Open the windows-companion folder.
3. Click the File Explorer address bar, type cmd and press Enter. Command Prompt should open in the correct folder.
4. Create a project-specific Python environment:

    py -m venv .venv

5. Install the required packages:

    .venv\Scripts\python.exe -m pip install -r requirements.txt

This installs:
- vgamepad for virtual Xbox controller input.
- qrcode[pil] and Pillow for generating and displaying the QR code.

### Virtual gamepad driver

The project uses vgamepad with ViGEmBus. A compatible ViGEmBus driver installation is required for Windows to expose the virtual Xbox controller.

If the package installer tries to install ViGEmBus even though a compatible driver is already installed, the following is an optional package-installer setting:

    set VGAMEPAD_SKIP_VIGEMBUS_INSTALL=true
    .venv\Scripts\python.exe -m pip install -r requirements.txt

This setting skips the package's bundled driver-install step; it does not install the driver. Do not use it as a substitute for a required driver, download drivers from unofficial sites or bypass Windows driver-security controls.

> **Driver note:** ViGEmBus is an archived/retired upstream project. Future compatibility and fixes are not guaranteed. Treat it as a prototype dependency.

## 4. Start the desktop app and display the QR code

After installing the requirements:

1. Double-click **Start-Controller.bat** inside the windows-companion folder.
2. The **PSP BT Gamepad — Windows Companion** window should open.
3. Click **START SESSION**.
4. Wait for the QR code to appear.
5. Keep the Windows window open while playing.

The desktop app selects the local IPv4 address used by the PC's active network route. It starts the receiver on UDP port **26760** and creates a random session token.

### Connect from Android

1. Open PSP BT Gamepad on the phone.
2. Tap **SCAN WINDOWS QR CODE** in the PC connection panel.
3. If Android asks for camera permission, allow it while using the app.
4. Point the camera at the QR code displayed in the Windows window.
5. The Android app validates the code and starts the connection automatically.
6. Look at the Windows status text. It should report that the phone connected.

No manual IP address or PIN entry is needed for QR pairing.

### Session controls

- **START SESSION:** Creates a new session and displays its QR code.
- **NEW QR:** Stops the previous receiver session and creates a new token and QR code. Scan the new code on Android.
- **STOP:** Ends the session and stops accepting controller messages.
- **Close window:** Stops the receiver and closes the desktop app.

Each QR session expires after **15 minutes**. If the code expires, click **NEW QR** and scan the replacement.

## 5. Windows Firewall

Windows may ask whether Python can receive network connections.

Only allow Python on **Private networks** when you trust the Wi-Fi network you are using. Do not enable public-network access just to make the prototype work.

Do not expose UDP port 26760 to the public internet or configure router port forwarding for it.

## 6. Use the controller in PPSSPP

After Android connects:

1. Open PPSSPP on Windows.
2. Open **Settings → Controls → Control mapping**. Menu names can vary by PPSSPP version.
3. Select the virtual Xbox 360 controller if PPSSPP has not selected it automatically.
4. Map the PSP controls to the virtual controller.
5. Test the buttons and analog stick.

| Phone control | Virtual Xbox controller |
|---|---|
| Cross | A |
| Circle | B |
| Square | X |
| Triangle | Y |
| L / R | Left / Right shoulder |
| Select / Start | Back / Start |
| D-pad | D-pad |
| Analog stick | Left analog stick |

PPSSPP may not select or map the virtual controller automatically. If the game does not respond, check the selected input device and map the controls manually.

## 7. Troubleshooting

### The Windows app says it cannot find a network address

- Confirm the PC is connected to Wi-Fi or Ethernet.
- Disconnect from VPNs or virtual network adapters temporarily if they are causing the wrong route to be selected.
- Restart the desktop app after the network connection is ready.

### Android cannot scan the QR code

- Make sure the Android app has camera permission.
- Increase the brightness of the Windows display.
- Hold the phone steady and make sure the entire QR code is visible.
- Click **NEW QR** if the session may have expired.

### Android scans the code but cannot connect

- Confirm the phone and PC are on the same reachable Wi-Fi network.
- Check whether the router uses guest-network or client-isolation settings.
- Confirm the Windows session is still running.
- Allow Python on the trusted Private network if Windows Firewall asked.
- Click **NEW QR** and scan the new code if the old session expired.

### The Windows status says the receiver could not start

Another program may already be using UDP port 26760. Close the other receiver instance, then click **NEW QR** or restart the desktop app.

### Windows does not show a virtual controller

The receiver needs both the Python package and a compatible ViGEmBus driver. A successful Python import alone does not prove that Windows can create the virtual controller. Check the driver installation and restart the session.

### PPSSPP opens but does not respond

The receiver may be running while PPSSPP listens to a different input device. Open PPSSPP's control mapping, select the virtual Xbox controller and map the buttons manually.

### Buttons stop responding

Keep the Windows companion open and check Wi-Fi stability. The receiver releases all controls if it has not received a valid controller-state packet for 1.5 seconds. Scan the current QR code again if needed.

## 8. Manual fallback / receiver diagnostics

The desktop QR flow is the normal connection method. A terminal-only receiver mode is also retained for diagnostics and manual fallback.

1. Open Command Prompt in the windows-companion folder.
2. Run:

    .venv\Scripts\python.exe receiver.py

3. The terminal displays a temporary six-digit PIN.
4. Run ipconfig in another Command Prompt and find the PC's active Wi-Fi **IPv4 Address**. Do not use the Default Gateway.
5. In the Android app, enter that IPv4 address and the six-digit PIN in the manual fields, then tap **CONNECT TO PC**.

The terminal PIN expires after 15 minutes. Restart the receiver to create a new one.

## 9. Network and security notes

- The receiver listens on UDP port **26760** and binds to the PC's network interfaces.
- The QR code contains a temporary token that expires after 15 minutes. Anyone who can see the active QR code and reach the receiver on the local network may be able to pair during that session.
- The token is a pairing check, not encryption or strong authentication. Controller packets are not encrypted.
- Use the prototype only on a trusted private network.
- Do not expose UDP port 26760 to the public internet or configure router port forwarding.
- The receiver accepts one active phone at a time.
- After 1.5 seconds without a valid state packet, the receiver resets the virtual controller and releases all controls.

## 10. Windows build downloads

The Windows Actions workflow publishes two separate test packages:

- **PSP-BT-Gamepad-Windows-Installer** — the setup executable and SHA-256 checksum file.
- **PSP-BT-Gamepad-Windows-Portable** — a ZIP containing the standalone desktop app folder. Extract the ZIP, then open `PSP-BT-Gamepad.exe`.

To download either package, open the repository's **Actions** tab, select the latest successful **Build Windows Desktop Installer** run for `feature/windows-installer`, and download the matching artifact.

The portable package avoids the separate Inno Setup installer wrapper, but it still contains a PyInstaller-built executable and may be treated differently by security software. A successful CI build or checksum confirms package integrity, not that an antivirus product has approved it. Do not disable antivirus protection or restore a blocked file to run it.

## 11. Developer checks

Run these commands from the windows-companion directory.

Check Python syntax:

    .venv\Scripts\python.exe -m py_compile receiver.py desktop_app.py

Check that the required packages import:

    .venv\Scripts\python.exe -c "import vgamepad, qrcode; print('Windows companion dependencies OK')"

These checks do not replace end-to-end testing on the actual Android phone, Windows PC, network and emulator.

For the overall Android build instructions, controller layout and Bluetooth HID mode, see the [main project README](../README.md).
