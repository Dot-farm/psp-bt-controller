# PSP BT Gamepad

**Turn an Android phone into a game controller for a Windows PC.**

PSP BT Gamepad is a two-part controller project:

- An **Android app** displays the gamepad buttons and analog stick.
- A **Windows companion** receives the phone's input and exposes it to Windows as a virtual Xbox 360 controller, so compatible games and emulators such as PPSSPP can use it.

The project also has a separate Bluetooth HID mode for Android devices that support it.

> **Current connection flow:** Start the Windows desktop companion, click **Start Session**, then scan its QR code in the Android app. The app reads the PC address and short-lived pairing token and connects automatically over the local network.

## Table of contents

- [Connect with QR code](#connect-with-qr-code)
- [What works today](#what-works-today)
- [How the current Wi-Fi prototype works](#how-the-current-wi-fi-prototype-works)
- [Understand the important terms](#understand-the-important-terms)
- [Choose a connection method](#choose-a-connection-method)
- [Requirements](#requirements)
- [Build and install the Android app](#build-and-install-the-android-app)
- [Run the Windows desktop companion](#run-the-windows-desktop-companion)
- [Connect to PPSSPP](#connect-to-ppsspp)
- [Customise the controller layout](#customise-the-controller-layout)
- [Bluetooth HID mode](#bluetooth-hid-mode)
- [Troubleshooting](#troubleshooting)
- [Security and limitations](#security-and-limitations)
- [Project structure](#project-structure)
- [Development and testing](#development-and-testing)

## Connect with QR code

The intended one-scan experience is now implemented in this development branch:

1. Start the Windows companion using `Start-Controller.bat`.
2. Click **Start Session**. The desktop window finds the PC's local IPv4 address, starts the receiver and displays a QR code.
3. Open PSP BT Gamepad on Android and tap **SCAN WINDOWS QR CODE**.
4. Allow camera access and scan the code displayed on Windows.
5. The Android app validates the QR payload and expiry, fills the connection details and sends the pairing request automatically.
6. The Windows window updates its status when the phone connects.
7. Open PPSSPP and select/map the virtual Xbox controller.

Both devices must be on the same reachable local network. The QR session contains a temporary token that expires after 15 minutes. Click **NEW QR** to replace the session, or **STOP** to end it.

The old manual IP / PIN fields remain available as a fallback for the terminal receiver mode.

## What works today

| Feature | Current status |
|---|---|
| Android on-screen controller | Implemented |
| Windows desktop companion window | Implemented with Python Tkinter |
| QR code generation on Windows | Implemented; contains local address, port, version and temporary token |
| QR scanner in Android app | Implemented with the camera scanner |
| Automatic connection after scanning | Implemented; still requires both devices to share a reachable network |
| Temporary pairing token | Implemented; expires after 15 minutes |
| Receiver / virtual Xbox 360 controller | Implemented through vgamepad / ViGEmBus |
| Manual IPv4 + PIN fallback | Retained for terminal receiver mode |
| Move, resize, save and reset Android controls | Implemented |
| Bluetooth HID mode | Implemented where Android device support is available |
| PPSSPP testing | User has reported testing the earlier Wi-Fi prototype with PPSSPP; the new QR flow still needs end-to-end testing |

The Windows companion now has a GitHub Actions packaging workflow that produces a Windows setup executable and a separate portable ZIP. Download them from the latest successful **Build Windows Desktop Installer** run on the `feature/windows-installer` branch. The installer/portable packages are still test builds; QR pairing, the virtual driver and PPSSPP input must be tested on the target PC.

A successful GitHub Actions build confirms compilation and Python syntax checks. It does not prove that QR scanning, local network routing, the virtual driver or every game works on every device.

## How the current Wi-Fi prototype works

The Android phone and Windows PC communicate over the same local Wi-Fi network.

```text
CURRENT PROTOTYPE

Android phone                         Windows PC
┌──────────────────────┐             ┌─────────────────────────┐
│ PSP BT Gamepad       │             │ Python receiver         │
│                      │   Local     │ receiver.py             │
│ Buttons + D-pad      │── Wi-Fi ───▶│ UDP port 26760          │
│ Analog stick         │             │ Checks session token    │
└──────────────────────┘             └────────────┬────────────┘
                                                  │
                                                  ▼
                                      ┌─────────────────────────┐
                                      │ vgamepad + ViGEmBus     │
                                      │ Virtual Xbox 360 pad    │
                                      └────────────┬────────────┘
                                                   │
                                                   ▼
                                      ┌─────────────────────────┐
                                      │ PPSSPP / compatible app │
                                      └─────────────────────────┘
```

The phone sends the current state of its controls to the receiver. For example, when Cross is pressed, the Android app sends a message representing that button press. The receiver translates it into the matching Xbox controller button. When the button is released, the next state message tells the receiver to release it.

The receiver uses UDP port **26760**. The desktop app creates a random temporary session token and embeds it with the PC's local IPv4 address and expiry time in the QR code. The Android app scans the code and sends the token automatically.

### QR connection flow

The QR code replaces manual address and PIN entry. It does not replace the local Wi-Fi connection itself: the phone and PC still need to be able to communicate directly over the network.

```text
Windows desktop app                     Android app
┌─────────────────────────┐             ┌──────────────────────┐
│ Start session           │             │ Open QR scanner      │
│ Find local IPv4 address │             │ Scan QR code         │
│ Create temporary token  │◀── scan ────│ Validate + connect   │
│ Display QR code         │             │ Send controller data │
└────────────┬────────────┘             └──────────┬───────────┘
             │                                     │
             └──────────── local Wi-Fi ────────────┘
```

Each session token expires after 15 minutes. **NEW QR** stops the previous receiver session and creates a new token and QR code. **STOP** ends the session. The receiver accepts one active phone at a time.

## Understand the important terms

- **Android app:** The application installed on the phone. It displays the buttons and reads touches.
- **Windows companion:** The program on the PC that receives controller input and creates a virtual gamepad. The current version is a Python/Tkinter desktop window that displays a QR code and runs the receiver.
- **Local Wi-Fi network:** The network that allows the phone and PC to communicate. Both devices need to be on a network that permits device-to-device traffic.
- **IPv4 address:** A local network address that identifies the PC. The Windows companion detects this address and includes it in the QR code.
- **Port:** A numbered endpoint used by a program to receive network traffic. This project currently uses UDP port 26760.
- **UDP:** A network protocol used to send small controller-state messages with low overhead.
- **Python:** The programming language used by the Windows companion.
- **Virtual controller:** A software-created gamepad that Windows applications can detect as if a physical controller were connected.
- **vgamepad:** The Python library used to send virtual Xbox controller input.
- **ViGEmBus:** The Windows driver used by this prototype to expose the virtual controller.
- **Session token:** A random, temporary value embedded in the Windows QR code. The Android app sends it automatically; it expires after 15 minutes.

## Choose a connection method

| Goal | Connection method |
|---|---|
| Use the phone with a Windows PC over Wi-Fi | Windows Wi-Fi mode |
| Use a virtual Xbox controller in PPSSPP on Windows | Windows Wi-Fi mode |
| Connect directly to a compatible host over Bluetooth | Bluetooth HID mode |
| Connect by scanning a Windows QR code | Windows Wi-Fi mode (implemented in this branch) |

Wi-Fi mode and Bluetooth HID mode are separate connection paths. The Windows receiver is only needed for Wi-Fi mode.

## Requirements

### Android app

- Android Studio.
- JDK 17.
- Android SDK Platform 34.
- Android Gradle Plugin 8.2.2 and Kotlin Android plugin 1.9.22, as declared in the project.
- Android 9 (API 28) or newer.
- A physical Android phone is recommended for testing touch input and connectivity.
- Bluetooth HID Device profile support is needed if you want to use Bluetooth mode.

### Windows Wi-Fi mode

- Windows 10 or Windows 11.
- Python 3.10 or newer.
- The files in `windows-companion/`.
- The Python packages in `windows-companion/requirements.txt` (`vgamepad` and `qrcode[pil]`).
- Tkinter, which is included with most standard Windows Python installations.
- A compatible ViGEmBus virtual gamepad driver installation.
- A trusted local Wi-Fi network that allows the phone and PC to communicate.

## Build and install the Android app

1. Clone or download this repository.
2. Open the repository folder in Android Studio.
3. Allow Gradle to sync and install any missing Android SDK components.
4. Select the Android app run configuration.
5. Connect an Android phone with USB debugging enabled, or use an emulator for interface checks.
6. Build and run the app.

There is currently no Gradle wrapper in the repository. You can use Android Studio's Gradle integration or a locally installed compatible Gradle distribution.

To build from a terminal after configuring Gradle and the Android SDK:

```bash
gradle assembleDebug
```

The debug APK is normally created at:

```text
app/build/outputs/apk/debug/app-debug.apk
```

### Download a GitHub Actions APK

1. Open the repository's **Actions** tab.
2. Open a successful **Build Android APK** workflow run for the branch you want.
3. Find the artifact named **PSP-Controller-APK**.
4. Download and extract it.
5. Install the APK on your Android phone. Android may ask you to permit installation from the browser or file manager you used.

A CI artifact is a test build, not necessarily a signed production release.

## Run the Windows desktop companion

The desktop window is launched from the `windows-companion/` directory. The full walkthrough is in **[Windows companion setup](windows-companion/README.md)**.

1. Install Python 3.10 or newer on Windows.
2. Open the `windows-companion` folder in File Explorer.
3. Click the address bar, type `cmd` and press Enter.
4. Create a project environment:

   ```cmd
   py -m venv .venv
   ```

5. Install the requirements:

   ```cmd
   .venv\\Scripts\\python.exe -m pip install -r requirements.txt
   ```

6. Make sure a compatible ViGEmBus driver is installed for virtual Xbox controller output.
7. Double-click `Start-Controller.bat`.
8. In the Windows window, click **START SESSION**. A QR code and local address will appear.
9. Keep the window open while playing. Use **NEW QR** to replace the pairing session or **STOP** to end it.

If Windows Firewall asks, allow Python on **Private networks only**, and only on a network you trust. The phone and PC must be on the same reachable local network.

## Connect to PPSSPP

1. Start the Windows companion and click **START SESSION**.
2. On Android, tap **SCAN WINDOWS QR CODE** and scan the code shown in the desktop window.
3. Wait for the Windows status to show that the phone connected.
4. Open PPSSPP on Windows.
5. Open **Settings → Controls → Control mapping**. Menu wording can vary between versions.
6. Select the virtual Xbox 360 controller if PPSSPP has not selected it automatically.
7. Map the PSP controls to the corresponding controller buttons and analog stick, then test them.

The receiver maps the phone controls as follows:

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

PPSSPP may not automatically select or map the virtual controller. If the game does not respond, check the selected device and map the controls manually.

## Customise the controller layout

The Android app includes a layout editor.

1. Tap **Edit Layout** on the controller screen.
2. Drag a control to move it.
3. Tap a control to select it.
4. Use **−** and **+** in the editor bar to resize the selected control.
5. Tap **Done** to return to normal play.
6. Tap **Reset** to restore the original layout.

The layout is saved on the phone. Moving a control changes its on-screen position; it does not change the button mapping sent to Windows.

The default arrangement places the face buttons on the left, the D-pad on the right and the analog stick between them.

## Bluetooth HID mode

Bluetooth HID is separate from Windows Wi-Fi mode. It does not use the Python receiver, UDP port 26760, vgamepad or ViGEmBus.

1. Enable Bluetooth on the phone and compatible host.
2. In the Android app, tap **Pair Bluetooth**.
3. Follow the Android discoverability prompt.
4. Open Bluetooth settings on the host and pair with the phone/controller.
5. Select the gamepad in the game or emulator.

Not every Android phone supports or exposes the Bluetooth HID Device profile. If the option is unavailable, use the Windows Wi-Fi prototype instead.

## Troubleshooting

| Problem | What to check |
|---|---|
| Phone cannot connect | Confirm the Windows session is running, both devices are on the same reachable Wi-Fi network and Windows Firewall permits Python on the trusted Private network. |
| QR scan is rejected | Click NEW QR on Windows and scan the current code. A QR session expires after 15 minutes. |
| Receiver will not start | Check Python, the virtual environment, installed requirements and the virtual gamepad driver. |
| Windows does not show a virtual controller | Check the ViGEmBus installation and restart the receiver. A successful Python import alone does not prove the driver works. |
| PPSSPP does not respond | Select the virtual Xbox controller in PPSSPP and map the controls manually. |
| Controls stop responding | Keep the receiver running, check Wi-Fi stability and reconnect. The receiver releases all controls after 1.5 seconds without a valid state packet. |
| PC address changed | Stop the old session and click NEW QR so the desktop app can include the current network address. |
| Bluetooth pairing is unavailable | The Android device may not support the Bluetooth HID Device profile. |

## Security and limitations

- The current receiver listens on UDP port **26760** and binds to `0.0.0.0`.
- The QR contains a random temporary session token that expires after 15 minutes. It is a pairing check, not encryption or strong authentication.
- Use the prototype only on a trusted private network.
- Do not expose UDP port 26760 to the public internet or configure router port forwarding for it.
- If Windows Firewall asks, allow Python on Private networks only, and only when you trust that network.
- The receiver accepts one active phone at a time and releases all controls after 1.5 seconds without a valid state packet.
- Bluetooth HID support depends on the Android phone's hardware and firmware.
- Compatibility and latency can vary by device, network, driver and game.
- ViGEmBus is an archived/retired upstream project, so future fixes and compatibility are not guaranteed.

## Project structure

```text
.
├── app/
│   └── src/main/
│       ├── AndroidManifest.xml
│       ├── java/                 # Android controller implementation
│       └── res/                  # Controller layout and graphics
├── windows-companion/
│   ├── receiver.py               # UDP receiver / virtual gamepad
│   ├── desktop_app.py            # Windows desktop QR window
│   ├── requirements.txt
│   ├── Start-Controller.bat      # Windows companion launcher
│   └── README.md                 # Detailed Windows setup
├── .github/workflows/build.yml   # Python check and Android build
├── build.gradle
├── settings.gradle
└── gradle.properties
```

## Development and testing

The GitHub Actions workflow checks the Python receiver and desktop app syntax, builds the Android debug APK and uploads the APK artifact.

Run the Python syntax check from the repository root:

```powershell
python -m py_compile windows-companion/receiver.py windows-companion/desktop_app.py
```

After installing the Windows requirements, check that vgamepad can be imported:

```powershell
python -c "import vgamepad; print('vgamepad import OK')"
```

These checks do not replace end-to-end testing on the actual Android phone, Windows PC, network and target emulator.

### Next development milestones

The first QR pairing implementation is in place. The next work should focus on reliability and distribution:

- Test the full QR scan and connection flow on the actual Android phone and Windows PC.
- Complete end-to-end testing of the Windows installer and portable package on the target PC, including Defender review and the ViGEmBus dependency.
- Improve network selection and explain when the phone and PC are on isolated Wi-Fi networks.
- Add clearer reconnect feedback and a more robust connected-device indicator.
- Evaluate a maintained virtual gamepad driver alternative to the retired ViGEmBus project.

## License

No license file is currently included. Unless a license is added, all rights remain with the copyright holder and reuse/redistribution permissions are not explicitly granted.
