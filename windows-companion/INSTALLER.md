# PSP BT Gamepad — Windows installer

The Windows installer is built by GitHub Actions from the `feature/windows-installer` branch.

## For users

1. Download **PSP-BT-Gamepad-Setup.exe** from the latest successful **Build Windows Desktop Installer** workflow run.
2. Run the installer and follow the setup wizard.
3. Keep the desktop shortcut selected if you want one.
4. Launch **PSP BT Gamepad** from the Start menu or desktop.
5. Click **START SESSION**, then scan the QR code from the Android app.

Python and Command Prompt are not required on the computer where the packaged application is installed.

## Virtual controller driver prerequisite

The app uses the vgamepad library to expose a virtual Xbox 360 controller to Windows. A compatible ViGEmBus driver must be installed on the PC. The Python package bundled in the application is not the kernel driver, and the installer does not silently install or replace system drivers.

If the app reports that it cannot create a virtual controller, install a compatible, trusted ViGEmBus driver using its official distribution and restart Windows before trying again. ViGEmBus is an archived/retired upstream project, so compatibility with future Windows releases is not guaranteed.

## For maintainers

The workflow uses Python 3.12, PyInstaller and Inno Setup on a Windows GitHub Actions runner. It creates a one-folder application bundle, then wraps that bundle in a standard Windows setup executable.

The installer artifact is named **PSP-BT-Gamepad-Setup.exe**. It creates Start menu and optional desktop shortcuts and registers an uninstaller.

A successful CI build proves packaging completed; it does not prove QR pairing, driver creation, firewall behavior or PPSSPP input on a physical Windows PC. Test those separately before calling the release production-ready.
