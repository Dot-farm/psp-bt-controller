# Android Phone Gamepad for PC

**Use an Android phone as a wireless game controller for a Windows PC.**

This open-source project turns your Android phone into an on-screen gamepad. It is designed for PC games and emulators such as **PPSSPP**, with two separate connection options:

- **Wi-Fi to Windows:** the Android app sends controller input to a Windows companion, which exposes it as a virtual Xbox 360 controller.
- **Bluetooth HID:** the phone can act as a Bluetooth gamepad for compatible host devices, where the Android phone supports the HID Device profile.

> **Project status:** This is an experimental prototype. The Wi-Fi connection currently uses a manually entered PC IPv4 address and temporary PIN. QR-based Windows pairing and a packaged desktop app are being developed on a feature branch and are not part of this main-branch setup yet. Physical-device compatibility varies and still needs testing.

## Features

- Android on-screen gamepad with face buttons, D-pad and analog stick.
- Customisable controller layout: move, resize, save and reset controls.
- Windows Wi-Fi receiver using UDP on port `26760`.
- Virtual Xbox 360 controller output through `vgamepad` and ViGEmBus.
- Bluetooth HID mode on supported Android devices and compatible hosts.
- Button mapping intended for PPSSPP and other applications that accept an Xbox-style controller.

## How it works

### Wi-Fi mode (Android to Windows)

```text
Android phone                 Windows PC
┌───────────────────┐         ┌─────────────────────────┐
│ On-screen gamepad │  Wi-Fi  │ Python UDP receiver     │
│ Buttons + stick   │────────▶│ Port 26760              │
└───────────────────┘         └────────────┬────────────┘
                                           │
                                           ▼
                                ┌─────────────────────────┐
                                │ vgamepad + ViGEmBus     │
                                │ Virtual Xbox controller │
                                └────────────┬────────────┘
                                             │
                                             ▼
                                    PPSSPP / PC games
```

The phone and PC must be on the same reachable local network. The receiver checks a temporary six-digit PIN and translates controller states into virtual Xbox input.

### Bluetooth HID mode

Bluetooth HID is a separate connection path. It does not use the Windows Python receiver, UDP port `26760`, `vgamepad` or ViGEmBus. Availability depends on the phone's Bluetooth HID Device support and the host device.

## Quick start: Windows Wi-Fi mode

### Requirements

- Windows 10 or Windows 11.
- Python 3.10 or newer.
- A compatible ViGEmBus driver installation.
- Android phone with the PSP BT Gamepad app installed.
- Phone and PC connected to the same trusted Wi-Fi network.

### Start the Windows receiver

1. Download or clone this repository.
2. Open the `windows-companion` folder in File Explorer.
3. Type `cmd` in the address bar and press Enter.
4. Create a Python virtual environment:

   ```cmd
   py -m venv .venv
   ```

5. Install the requirements:

   ```cmd
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

6. Start the receiver:

   ```cmd
   .venv\Scripts\python.exe receiver.py
   ```

7. Keep the terminal open. It displays the temporary six-digit PIN.

### Connect the Android app

1. Find the PC's active Wi-Fi IPv4 address by running `ipconfig` in another Command Prompt window.
2. Open PSP BT Gamepad on Android.
3. Enter the PC's IPv4 address and the PIN shown by the receiver.
4. Tap **Connect to PC**.

Use the IPv4 address, not the Default Gateway address. If the receiver restarts, use its newly generated PIN.

## Use with PPSSPP

1. Start the Windows receiver and connect the Android app.
2. Open PPSSPP on Windows.
3. Go to **Settings → Controls → Control mapping**.
4. Select the virtual Xbox 360 controller if it is not selected automatically.
5. Map the controls and test them.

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

## Customise the Android controller

1. Tap **Edit Layout** on the controller screen.
2. Drag a control to move it.
3. Select a control and use **− / +** to resize it.
4. Tap **Done** to save the layout.
5. Tap **Reset** to restore the default arrangement.

## Build the Android app

Open the project in Android Studio and allow Gradle to sync. The project uses JDK 17 and Android SDK Platform 34.

There is currently no Gradle wrapper in the repository. With a compatible local Gradle installation and Android SDK configured, run:

```bash
gradle assembleDebug
```

The debug APK is normally generated at:

```text
app/build/outputs/apk/debug/app-debug.apk
```

GitHub Actions also builds an Android debug APK. Open the **Actions** tab, select a successful **Build Android APK** run, and download the `PSP-Controller-APK` artifact.

## Windows companion documentation

See **[windows-companion/README.md](windows-companion/README.md)** for detailed Windows setup, network troubleshooting, driver notes and developer checks.

## Troubleshooting

| Problem | What to check |
|---|---|
| Phone cannot connect | Confirm both devices are on the same reachable Wi-Fi network, the receiver is running, and the PC IPv4 address and current PIN are correct. |
| PIN is rejected | Use the PIN from the currently running receiver. Restarting it generates a new PIN. |
| Receiver cannot create a virtual controller | Check the Python requirements and compatible ViGEmBus driver installation. |
| PPSSPP does not respond | Select the virtual Xbox controller and map the controls manually. |
| Bluetooth option is unavailable | The Android device may not support the Bluetooth HID Device profile. |

## Security, limitations and project status

- The Wi-Fi receiver listens on UDP port **26760** and binds to `0.0.0.0`.
- The six-digit PIN is a basic local-network pairing check. It is not encryption or strong authentication.
- Use Wi-Fi mode only on a trusted private network. Do not expose port 26760 to the public internet or configure router port forwarding.
- Allow the receiver through Windows Firewall on Private networks only, and only when you trust the network.
- The receiver accepts one active phone at a time and releases controls after 1.5 seconds without a valid state packet.
- Bluetooth HID support depends on the phone's hardware and firmware.
- ViGEmBus is an archived/retired upstream project; long-term compatibility is not guaranteed.
- CI builds and syntax checks do not replace testing on the actual phone, PC, network, driver and game.

## Project structure

```text
.
├── app/                         # Android controller app
├── windows-companion/
│   ├── receiver.py              # Windows UDP / virtual gamepad receiver
│   ├── requirements.txt
│   └── README.md                # Windows setup guide
├── .github/workflows/           # Android and Python CI
├── build.gradle
├── settings.gradle
└── gradle.properties
```

## Contributing and licensing

Issues and practical test reports are welcome. Include your Android version, Windows version, connection method and the exact error or behaviour observed.

No license file is currently included. Until a license is added, reuse and redistribution permissions are not explicitly granted.
