# PSP BT Gamepad — Windows companion

This guide explains how to run the **current Windows Wi-Fi receiver** and connect the Android controller app.

> **Read this first — QR pairing is the planned experience, but is not available yet.** The finished product should be a Windows desktop app that displays a QR code. The Android app will scan that code and connect automatically. The current implementation is still a Python receiver in a terminal window. You must enter the PC's IPv4 address and the six-digit PIN manually in the Android app.

## 1. What the Windows companion does

The Android app reads touches on the on-screen gamepad. It sends the button and analog-stick state over your local Wi-Fi network to the Windows receiver.

The receiver is `receiver.py`. It receives those messages and uses `vgamepad` to send input to a virtual Xbox 360 controller. Windows games and emulators that support this controller input can then use it.

```text
Android phone                         Windows PC
┌──────────────────────┐             ┌─────────────────────────┐
│ PSP BT Gamepad       │             │ receiver.py             │
│ Buttons + D-pad      │── Wi-Fi ───▶│ Python UDP receiver     │
│ Analog stick         │             │ Port 26760              │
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

### A few terms

- **Python:** The programming language used by the receiver.
- **Virtual environment (`.venv`):** A separate Python setup for this project, keeping its packages separate from other projects.
- **vgamepad:** The Python package that sends input to a virtual Xbox controller.
- **ViGEmBus:** The Windows virtual gamepad driver used by this prototype.
- **IPv4 address:** The PC's local network address. The phone needs it to contact the PC.
- **UDP port 26760:** The network endpoint where the receiver listens for controller messages.
- **Pairing PIN:** A six-digit code printed by the receiver. The phone must send the current code to pair.

## 2. What you need

- Windows 10 or Windows 11.
- Python 3.10 or newer.
- The `windows-companion` folder from this repository.
- A compatible ViGEmBus virtual gamepad driver installation.
- The PSP BT Gamepad Android app installed on your phone.
- Phone and PC connected to the same trusted Wi-Fi network, with device-to-device traffic allowed.

You do **not** need Android Studio on the Windows PC just to run the receiver.

### Check Python

1. Open **Command Prompt**.
2. Run:

   ```cmd
   py --version
   ```

3. You should see a Python version.

If Windows says `py` is not recognised, install Python from its official distribution, then reopen Command Prompt.

## 3. Open Command Prompt in the right folder

The commands below must run from the `windows-companion` directory, where `receiver.py` and `requirements.txt` are located.

1. Open the repository folder in File Explorer.
2. Open the `windows-companion` folder.
3. Click the File Explorer address bar.
4. Type `cmd` and press Enter.
5. Run `dir` and check that `receiver.py` and `requirements.txt` appear.

## 4. Create the Python environment and install requirements

Create the environment once:

```cmd
py -m venv .venv
```

Install the project's Python requirement:

```cmd
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

This installs the `vgamepad` package into the project's local environment.

### If the installer tries to install ViGEmBus

Only if a compatible ViGEmBus driver is already installed and you need to skip the package's bundled driver-install step, run:

```cmd
set VGAMEPAD_SKIP_VIGEMBUS_INSTALL=true
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

This environment variable skips the package's bundled driver-install step; it does not install the driver for you. Do not use it as a substitute for a required driver, and do not bypass Windows driver-security controls.

> **Driver note:** ViGEmBus is archived/retired upstream. Future compatibility and fixes are not guaranteed. Treat this as a prototype dependency.

## 5. Start the receiver

Run this command from the `windows-companion` directory:

```cmd
.venv\Scripts\python.exe receiver.py
```

You can also double-click `Start-Controller.bat` after setup.

The terminal should display a message similar to:

```text
PSP BT Gamepad receiver listening on UDP 26760
Enter this pairing PIN in the Android app: 123456
Keep this window open. Press Ctrl+C to stop.
```

The PIN above is only an example. Your receiver generates its own six-digit PIN. Use the one shown in your terminal.

Keep this window open while playing. Closing it or pressing Ctrl+C stops the receiver.

## 6. Find the PC's IPv4 address

The current Android app needs the PC's local IPv4 address.

1. Open a **second** Command Prompt window.
2. Run:

   ```cmd
   ipconfig
   ```

3. Find the section for the network adapter connected to your Wi-Fi.
4. Find the line labelled **IPv4 Address**.

Example:

```text
Wireless LAN adapter Wi-Fi:

   IPv4 Address. . . . . . . . . . . : 192.168.1.25
   Default Gateway . . . . . . . . . : 192.168.1.1
```

In this example, use `192.168.1.25`. Do not use the Default Gateway; that is the router's address.

Your PC's address will likely be different. If several adapters appear, choose the active Wi-Fi adapter connected to the same network as your phone.

## 7. Connect the Android app

Before connecting, make sure:

- The receiver is still running.
- The phone and PC are on the same reachable Wi-Fi network.
- You have the PC's current Wi-Fi IPv4 address.
- You have the current six-digit PIN from the receiver terminal.

Then:

1. Open PSP BT Gamepad on Android.
2. Find the Windows / PC connection section.
3. Enter the PC's IPv4 address.
4. Enter the six-digit PIN displayed by the receiver.
5. Tap **Connect to PC**.
6. Test the controller.

The receiver should print a message when the phone pairs. If you restart the receiver, it creates a new PIN. Replace the old PIN in the phone app.

### If Windows Firewall asks

Only allow Python on **Private networks** if you trust the Wi-Fi network you are using. Do not enable public-network access just to make the prototype work.

## 8. Use it with PPSSPP

After the phone connects:

1. Open PPSSPP on Windows.
2. Open **Settings → Controls → Control mapping**. Menu names can vary by version.
3. Select the virtual Xbox 360 controller if PPSSPP has not selected it automatically.
4. Map PSP controls to the virtual controller.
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

## 9. Troubleshooting

### The phone cannot connect

Check these in order:

1. Is the receiver terminal still open?
2. Are the phone and PC on the same reachable Wi-Fi network?
3. Did you enter the PC's Wi-Fi IPv4 address, not the Default Gateway?
4. Did you enter the PIN from the currently running receiver?
5. Did you allow Python on the trusted Private network if Windows Firewall asked?

If the PC reconnects to Wi-Fi or changes networks, its IPv4 address may change. Run `ipconfig` again.

### The PIN is rejected

The receiver generates a new six-digit PIN every time it starts. Use the PIN shown in the current receiver window.

### The receiver reports a vgamepad error

Make sure the Python environment and requirements were installed. From the `windows-companion` folder, run:

```cmd
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If the issue is the virtual gamepad driver, check that a compatible ViGEmBus installation is available. Do not bypass Windows driver-security warnings.

### Windows does not show a virtual controller

The receiver needs both the Python package and a compatible virtual gamepad driver. A successful Python import alone does not prove Windows can create the virtual controller.

### PPSSPP opens but does not respond

The receiver may be running while PPSSPP listens to a different input device. Open PPSSPP's control mapping, select the virtual Xbox controller and map the buttons manually.

### Buttons stop responding

Keep the receiver window open and check Wi-Fi stability. The receiver releases all controls after 1.5 seconds without a valid controller-state packet. Reconnect from the phone if needed.

## 10. Network and security notes

- The receiver listens on UDP port **26760**.
- It binds to `0.0.0.0` so it can receive packets through the PC's network interfaces.
- The phone and PC must be able to reach each other on the local network.
- The receiver accepts one active phone at a time.
- The six-digit PIN is a basic local-network pairing check, not encrypted authentication.
- Use the prototype only on a trusted private network.
- Do not expose UDP port 26760 to the public internet or configure router port forwarding.
- After 1.5 seconds without a valid state packet, the receiver resets the virtual controller and releases all controls.

## 11. Stop the receiver

Return to the receiver's Command Prompt window and press:

```text
Ctrl + C
```

The receiver stops listening, resets the virtual controller state and closes its network socket.

## 12. Developer checks

Run these commands from the `windows-companion` directory.

Check Python syntax:

```powershell
.venv\Scripts\python.exe -m py_compile receiver.py
```

Check that vgamepad can be imported:

```powershell
.venv\Scripts\python.exe -c "import vgamepad; print('vgamepad import OK')"
```

These checks do not replace end-to-end testing on the actual phone, PC, network and emulator.

---

## Planned next milestone: QR-based Windows desktop app

The intended user flow is:

1. Start the Windows desktop application.
2. The application starts the receiver and displays a QR code in its window.
3. Open the Android app and tap **Scan to connect**.
4. Scan the QR code.
5. The Android app validates the connection details and temporary token, then connects automatically.
6. The Windows app shows the phone's connection status.

The implementation should include dynamic QR generation, Android scanning, temporary session tokens, expiry/invalidation, network-address discovery and clear connection status. The current terminal receiver and manual IP/PIN procedure are interim steps until this milestone is built and tested.

For the full project overview and Android instructions, see the [main README](../README.md).
