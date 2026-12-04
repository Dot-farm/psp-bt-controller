# PSP BT Gamepad

**Turn an Android phone into a game controller for a Windows PC.**

PSP BT Gamepad is a two-part controller project:

- An **Android app** displays the gamepad buttons and analog stick.
- A **Windows companion** receives the phone's input and exposes it to Windows as a virtual Xbox 360 controller, so compatible games and emulators such as PPSSPP can use it.

The project also has a separate Bluetooth HID mode for Android devices that support it.

> **Important project direction — QR pairing:** The intended finished experience is to open a Windows desktop companion, have it display a QR code, and scan that code from the Android app to connect automatically. **That QR-code workflow is not implemented yet.** The current Wi-Fi prototype still requires the PC's IPv4 address and a six-digit PIN to be entered manually. The current Windows companion is a Python receiver/launcher, not yet the finished graphical desktop application.

## Table of contents

- [What the finished experience should feel like](#what-the-finished-experience-should-feel-like)
- [What works today](#what-works-today)
- [How the current Wi-Fi prototype works](#how-the-current-wi-fi-prototype-works)
- [Understand the important terms](#understand-the-important-terms)
- [Choose a connection method](#choose-a-connection-method)
- [Requirements](#requirements)
- [Build and install the Android app](#build-and-install-the-android-app)
- [Run the current Windows receiver](#run-the-current-windows-receiver)
- [Connect the current prototype to PPSSPP](#connect-the-current-prototype-to-ppsspp)
- [Customise the controller layout](#customise-the-controller-layout)
- [Bluetooth HID mode](#bluetooth-hid-mode)
- [Troubleshooting](#troubleshooting)
- [Security and limitations](#security-and-limitations)
- [Project structure](#project-structure)
- [Development and testing](#development-and-testing)

## What the finished experience should feel like

The target user experience is deliberately simple:

1. Start the PSP BT Gamepad desktop application on Windows.
2. The Windows app starts its controller service and displays a QR code.
3. Open PSP BT Gamepad on Android.
4. Tap **Scan to connect** and point the phone camera at the QR code.
5. The Android app reads the connection information and pairs with that Windows PC.
6. The Windows app shows that the phone is connected.
7. Open PPSSPP or another supported game and play.

The QR code should contain the information needed for a local connection, such as the PC's reachable network address, receiver port and a short-lived pairing token. The app should validate the data before attempting to connect. The code should not contain a permanent password or sensitive information.

**This is the product goal, not the current implementation.** The current branch has the Wi-Fi transport and manual address/PIN connection. QR generation, QR scanning, automatic discovery and the polished Windows desktop interface remain development work.

## What works today

| Feature | Current status |
|---|---|
| Android on-screen controller | Implemented |
| Windows Wi-Fi receiver | Implemented as a Python program |
| Virtual Xbox 360 controller output | Implemented through vgamepad / ViGEmBus |
| Manual PC IPv4 + six-digit PIN pairing | Implemented |
| QR code displayed by Windows | Not implemented |
| QR scanner in Android app | Not implemented |
| Automatic connection from QR scan | Not implemented |
| Full graphical Windows desktop app | Not implemented yet |
| Move, resize, save and reset Android controls | Implemented |
| Bluetooth HID mode | Implemented where Android device support is available |
| PPSSPP testing | User has reported testing the Wi-Fi prototype with PPSSPP; broader compatibility still needs testing |

A successful GitHub Actions build means the code compiled and the Python syntax check passed. It does not prove that every phone, PC, driver, network or game works correctly.

## How the current Wi-Fi prototype works

The Android phone and Windows PC communicate over the same local Wi-Fi network.

```text
CURRENT PROTOTYPE

Android phone                         Windows PC
┌──────────────────────┐             ┌─────────────────────────┐
│ PSP BT Gamepad       │             │ Python receiver         │
│                      │   Local     │ receiver.py             │
│ Buttons + D-pad      │── Wi-Fi ───▶│ UDP port 26760          │
│ Analog stick         │             │ Checks PIN and input    │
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

The current prototype uses UDP port **26760**. The Windows receiver prints a six-digit PIN when it starts. You currently enter the PC's IPv4 address and that PIN in the Android app.

### How the planned QR connection changes this

The QR code is intended to replace manual address and PIN entry. It does not replace the local Wi-Fi connection itself: the phone and PC will still need to be able to communicate over a reachable network.

```text
PLANNED EXPERIENCE

Windows desktop app                     Android app
┌─────────────────────────┐             ┌──────────────────────┐
│ Start receiver          │             │ Open scanner         │
│ Find local network      │             │ Scan QR code         │
│ Create temporary token  │             │ Validate QR data     │
│ Display QR code         │◀── scan ────│ Connect automatically│
└────────────┬────────────┘             └──────────┬───────────┘
             │                                     │
             └──────────── local Wi-Fi ────────────┘
```

The QR code should be generated dynamically when the Windows app starts. A stale code should stop working when its session expires or the receiver closes. The Windows app should also show connection state and provide a clear way to stop the session.

## Understand the important terms

- **Android app:** The application installed on the phone. It displays the buttons and reads touches.
- **Windows companion:** The program on the PC that receives controller input and creates a virtual gamepad. The current version is a Python receiver; the future goal is a proper desktop window with a QR code.
- **Local Wi-Fi network:** The network that allows the phone and PC to communicate. Both devices need to be on a network that permits device-to-device traffic.
- **IPv4 address:** A local network address that identifies the PC. The current prototype needs this address entered manually.
- **Port:** A numbered endpoint used by a program to receive network traffic. This project currently uses UDP port 26760.
- **UDP:** A network protocol used to send small controller-state messages with low overhead.
- **Python:** The programming language used by the current Windows receiver.
- **Virtual controller:** A software-created gamepad that Windows applications can detect as if a physical controller were connected.
- **vgamepad:** The Python library used to send virtual Xbox controller input.
- **ViGEmBus:** The Windows driver used by this prototype to expose the virtual controller.
- **Pairing PIN:** A temporary six-digit code printed by the current receiver. The future QR workflow should make manual typing unnecessary.

## Choose a connection method

| Goal | Connection method |
|---|---|
| Use the phone with a Windows PC over Wi-Fi | Windows Wi-Fi mode |
| Use a virtual Xbox controller in PPSSPP on Windows | Windows Wi-Fi mode |
| Connect directly to a compatible host over Bluetooth | Bluetooth HID mode |
| Use the planned scan-a-QR-code setup | Not available yet; planned Windows companion feature |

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
- The Python package in `windows-companion/requirements.txt`.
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

## Run the current Windows receiver

The current Windows component is a Python receiver, not yet a graphical desktop application. The detailed walkthrough is in **[Windows companion setup](windows-companion/README.md)**.

In short:

1. Open the `windows-companion` folder in File Explorer.
2. Open Command Prompt in that folder.
3. Create a virtual environment:

   ```cmd
   py -m venv .venv
   ```

4. Install the Python requirements:

   ```cmd
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

5. Start the receiver:

   ```cmd
   .venv\Scripts\python.exe receiver.py
   ```

6. Keep the terminal open. It displays the six-digit PIN.
7. Run `ipconfig` in another Command Prompt window and find the IPv4 address of the active Wi-Fi adapter.
8. In the Android app, enter that IPv4 address and the current PIN, then tap **Connect to PC**.

Do not enter the Default Gateway in place of the PC's IPv4 address. The Windows guide explains how to identify the correct adapter and what to do if the connection fails.

## Connect the current prototype to PPSSPP

This section is for Windows Wi-Fi mode.

1. Start the Python receiver on Windows.
2. Connect the Android app using the PC's IPv4 address and current PIN.
3. Open PPSSPP on Windows.
4. Open **Settings → Controls → Control mapping**. Menu wording can vary between versions.
5. Select the virtual Xbox 360 controller if PPSSPP has not selected it automatically.
6. Map the PSP controls to the corresponding controller buttons and analog stick.
7. Test each control.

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
| Phone cannot connect | Confirm the receiver is running, both devices are on the same reachable Wi-Fi network, the IPv4 address is correct and Windows Firewall permits Python on the trusted Private network. |
| PIN rejected | Use the PIN printed by the currently running receiver. Restarting the receiver creates a new PIN. |
| Receiver will not start | Check Python, the virtual environment, installed requirements and the virtual gamepad driver. |
| Windows does not show a virtual controller | Check the ViGEmBus installation and restart the receiver. A successful Python import alone does not prove the driver works. |
| PPSSPP does not respond | Select the virtual Xbox controller in PPSSPP and map the controls manually. |
| Controls stop responding | Keep the receiver running, check Wi-Fi stability and reconnect. The receiver releases all controls after 1.5 seconds without a valid state packet. |
| PC address changed | Run `ipconfig` again and use the IPv4 address of the active Wi-Fi adapter. |
| Bluetooth pairing is unavailable | The Android device may not support the Bluetooth HID Device profile. |

## Security and limitations

- The current receiver listens on UDP port **26760** and binds to `0.0.0.0`.
- The current six-digit PIN is a basic local-network pairing check, not encryption or strong authentication.
- Use the prototype only on a trusted private network.
- Do not expose UDP port 26760 to the public internet or configure router port forwarding for it.
- If Windows Firewall asks, allow Python on Private networks only, and only when you trust that network.
- The receiver accepts one active phone at a time and releases all controls after 1.5 seconds without a valid state packet.
- The current Wi-Fi implementation does not provide encrypted controller traffic.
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
│   ├── receiver.py               # Current UDP receiver / virtual gamepad
│   ├── requirements.txt
│   ├── Start-Controller.bat      # Windows receiver launcher
│   └── README.md                 # Detailed Windows setup
├── .github/workflows/build.yml   # Python check and Android build
├── build.gradle
├── settings.gradle
└── gradle.properties
```

## Development and testing

The GitHub Actions workflow checks the Python receiver's syntax, builds the Android debug APK and uploads the APK artifact.

Run the Python syntax check from the repository root:

```powershell
python -m py_compile windows-companion/receiver.py
```

After installing the Windows requirements, check that vgamepad can be imported:

```powershell
python -c "import vgamepad; print('vgamepad import OK')"
```

These checks do not replace end-to-end testing on the actual Android phone, Windows PC, network and target emulator.

### Next major development milestone: QR pairing and Windows desktop UI

The next major feature should turn the current receiver into a user-friendly Windows desktop companion:

- A normal application window with Start / Stop controls.
- Automatic detection of a usable local network address.
- A dynamically generated QR code containing the current connection details and temporary pairing token.
- Android QR scanning and validation.
- Automatic connection after scanning, with no manual IP or PIN typing.
- Clear connected / disconnected status on both devices.
- Expiration and invalidation of old QR sessions.
- A safe way to handle network changes and reconnect.

Until those features are implemented and tested, use the manual connection steps documented above.

## License

No license file is currently included. Unless a license is added, all rights remain with the copyright holder and reuse/redistribution permissions are not explicitly granted.
