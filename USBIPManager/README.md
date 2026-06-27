# USB/IP Manager — Delphi GUI Tool

A Windows desktop application (Delphi / Object Pascal) that provides a
graphical front-end for the **usbip-win** open-source project.

---

## Source Code Reference

This tool is built **on top of** the usbip-win binaries:

| Project | Language | Role |
|---------|----------|------|
| [usbip-win](https://github.com/cezanne/usbip-win) | **C** (kernel drivers, WDK) | Provides `usbip.exe`, `usbipd.exe`, `.sys` drivers |
| **This project** (USBIPManager) | **Delphi / Object Pascal** | GUI wrapper — calls the binaries |

> **Important:** The kernel drivers (`.sys` files) in usbip-win are written in
> C and compiled with the Windows Driver Kit (WDK). They **cannot** be rewritten
> in Delphi. What Delphi *can* do — and what this project does — is wrap the
> compiled `usbip.exe` command-line tool in a friendly GUI.

---

## What Delphi CAN Do vs. CANNOT Do (vs. usbip-win source)

| Task | Delphi? | Notes |
|------|---------|-------|
| Build kernel `.sys` driver | ❌ No | Must be C/C++ + WDK only |
| Compile existing C source directly | ❌ No | Delphi compiles Pascal, not C |
| Call `usbip.exe` as a child process | ✅ Yes | `CreateProcess` + pipe capture |
| Parse device list output | ✅ Yes | String parsing in `USBIPEngine.pas` |
| USB hot-plug detection | ✅ Yes | `WM_DEVICECHANGE` Windows messages |
| GUI for attach/detach/bind | ✅ Yes | `TListView`, buttons, toolbar |
| Start/stop usbipd server | ✅ Yes | `CreateProcess` for `usbipd.exe` |
| Auto-detect MediaTek (0x0E8D) | ✅ Yes | `DeviceMonitor.pas` |

---

## Project Structure

```
USBIPManager/
├── USBIPManager.dpr     Main project file
├── MainForm.pas         Main window (device lists, toolbar)
├── MainForm.dfm         Main window layout
├── USBIPEngine.pas      Wrapper: usbip.exe / usbipd.exe commands
├── DeviceMonitor.pas    USB hot-plug via WM_DEVICECHANGE
├── SettingsForm.pas     Settings dialog (binary paths)
├── SettingsForm.dfm     Settings dialog layout
└── README.md            This file
```

---

## Key Units

### `USBIPEngine.pas`
The core engine. All usbip-win interactions go through this class:

```pascal
FEngine := TUSBIPEngine.Create;
FEngine.AutoDetectBinaries;          // finds usbip.exe next to the .exe

Devices := FEngine.ListLocal;        // usbip list -l
Devices := FEngine.ListRemote(Host); // usbip list -r <host>
FEngine.Attach(Host, BusID, Port);   // usbip attach -r <host> -b <busid>
FEngine.Detach(Port);                // usbip detach -p <port>
FEngine.BindDevice(BusID);           // usbip bind -b <busid>
FEngine.StartServer;                 // starts usbipd.exe
```

### `DeviceMonitor.pas`
Auto-detects USB plug/unplug events — no polling thread:

```pascal
FMonitor := TUSBDeviceMonitor.Create(Handle);
FMonitor.OnDeviceArrival := HandleArrival;   // fires on USB connect
FMonitor.OnDeviceRemoval := HandleRemoval;   // fires on USB disconnect
```

MediaTek devices (VID `0x0E8D` — SP Flash Tool, MTK Preloader) are
automatically identified in the arrival event.

---

## How to Build

### Prerequisites
1. **Delphi** (RAD Studio 10.3 Rio or later — any edition including Community)
2. **usbip-win binaries** — download from
   [Releases](https://github.com/cezanne/usbip-win/releases):
   - `usbip.exe`
   - `usbipd.exe`
   - `usbip_vhci_ude.sys` + `.inf` + `.cat` (install separately as a driver)

### Build steps
1. Open `USBIPManager.dpr` in Delphi IDE
2. Press **F9** to compile and run
3. On first run click **Settings** and point to `usbip.exe` / `usbipd.exe`

### Runtime folder layout
```
MyApp\
├── USBIPManager.exe
├── usbip.exe          ← from usbip-win release
├── usbipd.exe         ← from usbip-win release
└── usb.ids            ← optional USB device name database
```

---

## Features

- **Local device list** – shows all USB devices on this PC that can be shared
- **Remote device list** – queries any usbip server on the network (port 3240)
- **Attach / Detach** – connect/disconnect remote USB devices as virtual devices
- **Bind / Unbind** – expose local devices to the network (double-click in local list)
- **Server mode** – start/stop the local `usbipd.exe` daemon from the GUI
- **Hot-plug detection** – the local list auto-refreshes when you plug/unplug USB
- **MediaTek highlight** – VID `0x0E8D` (SP Flash Tool, MTK bootloader) shown in blue

---

## usbip Commands Reference (what the engine calls)

| Operation | Command |
|-----------|---------|
| List local devices | `usbip list -l` |
| List remote devices | `usbip list -r <host>` |
| Attach remote device | `usbip attach -r <host> -b <busid>` |
| Detach virtual port | `usbip detach -p <port>` |
| Bind to stub driver | `usbip bind -b <busid>` |
| Unbind from stub | `usbip unbind -b <busid>` |
| Start server daemon | `usbipd` (runs as background process) |

---

## License

This GUI tool (Delphi source) is released under the **MIT License**.

The underlying `usbip-win` project uses **GPL-3.0** — the binaries must be
obtained from its own repository and are not redistributed here.
