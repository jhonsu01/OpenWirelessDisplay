# OpenWirelessDisplay

<div align="center">
  <img src="./assets/banner.png" alt="OpenWirelessDisplay banner" width="100%" />

**English** · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)
</div>

An **open-source (MIT)** alternative to Spacedesk: turn one or more **Android** devices into
**wireless secondary monitors** (mirror or **extended**) for a **Windows** PC on the same
Wi-Fi/LAN.

> **Status: stable** ✅ — tested on Windows 11 and Android.
> Download the MSI and the APK from **[Releases](https://github.com/jhonsu01/OpenWirelessDisplay/releases/latest)**.

## Features

- 🔒 **PIN pairing** (6 digits, rotated after every pairing).
- 📡 **Automatic discovery** on the local network via **mDNS/DNS-SD** + **manual connection by IP**.
- 🖥️➡️📱 **Extended mode**: use the phone as a **new** monitor (not just a mirror) through an
  open-source virtual display driver, installable with one button from the app.
- 👥 **Multi-device**: each phone can show **a different monitor** at the same time.
- 🖱️ **Visible cursor** on virtual monitors, so you can drag windows across screens.
- ⚡ **Low latency**: downscaling + dropping late frames (only the newest frame is decoded).
- 🌍 **9 languages** in both apps (auto-detected, switchable at any time).
- 🌙 **Fully dark theme** in both apps.
- 📦 **MSI** (Windows) and **APK** (Android) built by CI, with the version in the file name.

## Quick start

1. Install the **MSI** on Windows and open **OpenWirelessDisplay Server**.
2. *(Optional, to extend)* Press **"+ Virtual monitor"** to install the driver, set it to
   **"Extend"** in Windows Display settings and press **"↻ Refresh list"**.
3. Pick the **monitor to share** and press **Start**. You will see a **PIN** and the IP.
4. Open the **OpenWirelessDisplay** app on Android (same Wi-Fi). The PC shows up by itself
   (or use **"Connect by IP manually"**). Type the **PIN** and pair.
5. If the server offers several monitors, **choose which one to view**. Touches control the
   cursor on that monitor; **each device can view a different monitor**.

> The MSI adds the Windows Firewall rules it needs (TCP 7345 and mDNS UDP 5353).

## Extended mode (a new monitor, not a mirror)

Windows only creates a new monitor through a virtual display driver. The **"+ Virtual monitor"**
button downloads the official open-source
[Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver) and launches
its installer. Step-by-step guide: [`docs/MODO-EXTENDIDO.md`](docs/MODO-EXTENDIDO.md).

## Languages

English · Español · Português · Français · Deutsch · Русский · 简体中文 · 日本語 · 한국어

- **Windows server:** follows the Windows language; change it with the 🌐 selector (remembered).
- **Android app:** follows the phone language; change it with the 🌐 button, or on Android 13+
  in *Settings › Apps › OpenWirelessDisplay › Language*.
- Translations live in [`server-windows/src/Core/Loc.cs`](server-windows/src/Core/Loc.cs) and
  [`execution/gen_android_strings.py`](execution/gen_android_strings.py) (generates the
  Android `strings.xml` files).

<!-- ARCH:START -->
## Architecture

How the two apps work together. GitHub draws the diagrams: use their controls to zoom in, pan or open them full screen.

### Components

```mermaid
flowchart LR
  subgraph PC["Windows PC · server (.NET 8 / WPF)"]
    UI["Window: PIN, monitor, language"]
    SS["StreamServer"]
    PM["PinManager"]
    SC["ScreenCapturer"]
    II["InputInjector"]
    MD["MdnsResponder"]
    VDD["Virtual Display Driver (optional)"]
  end
  subgraph PH["Android phone · app (Kotlin)"]
    DM["DiscoveryManager"]
    VC["VideoClient"]
    DA["DisplayActivity"]
  end
  UI --> SS
  SS --> PM
  SS --> SC
  SS --> II
  VDD -. "creates a virtual monitor" .-> SC
  MD -- "mDNS _openwdisplay._tcp" --> DM
  DM --> VC
  SS -- "TCP 7345 · JPEG frames" --> VC
  VC --> DA
  DA -- "touches" --> VC
  VC -- "TCP 7345 · touch input" --> SS
```

### Pairing and streaming flow

```mermaid
sequenceDiagram
  autonumber
  participant U as User
  participant S as PC server
  participant A as Android app
  U->>S: Start (shows the PIN)
  S-->>A: mDNS announcement (or manual IP)
  U->>A: Picks the PC and types the PIN
  A->>S: HELLO
  S-->>A: HELLO_ACK
  A->>S: PIN
  alt Correct PIN
    S-->>A: PIN_OK
    S-->>A: MONITORS
    A->>U: Monitor picker
    U->>A: Chooses a monitor
    A->>S: SELECT_MONITOR
    loop Every frame (~12 fps)
      S-->>A: FRAME
      A->>S: INPUT
    end
  else Wrong PIN (5 attempts max)
    S-->>A: PIN_FAIL
  end
```

### Frame pipeline (low latency)

```mermaid
flowchart LR
  A["Capture monitor (GDI)"] --> B["Draw cursor"] --> C["Downscale ≤ 1600 px"] --> D["JPEG encode"] --> E["Send over TCP"]
  E --> F["Keep only the newest frame"] --> G["Decode JPEG"] --> H["Draw on SurfaceView"]
  F -. "drops late frames" .-> F
```

The phone keeps only the newest frame: if decoding falls behind, older frames are dropped instead of piling up as delay.

### Extended mode

```mermaid
flowchart TD
  E1["Press + Virtual monitor"] --> E2["Downloads the official VDD and opens its installer (UAC)"] --> E3["Install Driver"] --> E4["Display settings → Extend"] --> E5["↻ Refresh list → pick the virtual monitor"] --> E6["Start → the phone shows a new desktop"]
```

### Protocol messages (v2)

Every message is `[1 byte type][4-byte big-endian length][payload]` over a single TCP connection (port 7345).

| Code | Direction | Meaning |
|---|---|---|
| `0x01 HELLO` | 📱 → 🖥️ | App introduces itself |
| `0x81 HELLO_ACK` | 🖥️ → 📱 | Server asks for the PIN |
| `0x02 PIN` | 📱 → 🖥️ | 6-digit PIN |
| `0x82 PIN_OK` | 🖥️ → 📱 | Paired (+ resolution, fps) |
| `0x83 PIN_FAIL` | 🖥️ → 📱 | Wrong PIN (+ attempts left) |
| `0x84 MONITORS` | 🖥️ → 📱 | List of monitors |
| `0x03 SELECT_MONITOR` | 📱 → 🖥️ | Chosen monitor (can change live) |
| `0x90 FRAME` | 🖥️ → 📱 | Frame: width, height, JPEG |
| `0x10 INPUT` | 📱 → 🖥️ | Touch: action + x, y (0..1) |
| `0x7F BYE` | 📱 → 🖥️ | Disconnect |
| `0xFE ERROR` | 🖥️ → 📱 | Error |

Source: [`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).
<!-- ARCH:END -->

## Repository layout

```
.
├── server-windows/      # .NET 8 server (WPF) + MSI (WiX) + native IDD driver scaffold (C++)
├── client-android/      # Kotlin client (Material 3) + Gradle wrapper
├── docker/              # Reproducible Android build image
├── execution/           # Versioning, Android strings generator, Docker build script
├── docs/                # Guides (extended mode)
├── .github/workflows/   # CI: build.yml (MSI + APK), release.yml (GitHub Release)
├── version.json         # Single source of truth for the version
└── CHANGELOG.md
```

## Build

**Windows server → MSI** (.NET 8 SDK):

```powershell
python execution/bump_version.py sync
cd server-windows
dotnet publish src/OpenWirelessDisplay.Server.csproj -c Release -r win-x64 --self-contained true -o installer/publish
dotnet tool install --global wix --version 5.0.2
wix extension add -g WixToolset.Firewall.wixext/5.0.2
cd installer
wix build Package.wxs -arch x64 -ext WixToolset.Firewall.wixext -o OpenWirelessDisplay-Server-<version>.msi
```

**Android client → APK** — natively (JDK 17 + Android SDK 34) or in Docker (no local SDK):

```powershell
cd client-android; .\gradlew assembleDebug       # app/build/outputs/apk/debug/
.\execution\build_apk_docker.ps1                 # .tmp/docker-apk/
```

Or just **push to GitHub**: [`build.yml`](.github/workflows/build.yml) builds both, and a
**`vX.Y.Z` tag** runs [`release.yml`](.github/workflows/release.yml), which publishes a Release.

## Versioning

`version.json` is the single source of truth. `execution/bump_version.py` propagates it to .NET
(MSI) and Android (`versionName`/`versionCode`) and updates the `CHANGELOG`.

```powershell
python execution/bump_version.py patch   # 0.3.0 → 0.3.1
python execution/bump_version.py minor   # 0.3.0 → 0.4.0
```

## Roadmap

- [x] PIN + mDNS + mirror + input + MSI + APK (CI).
- [x] Monitor picker, extended mode (virtual driver), multi-device (protocol v2).
- [x] Visible cursor on virtual monitors, low latency.
- [x] 9 languages and a fully dark theme.
- [ ] Own native IDD driver (`server-windows/driver/`).
- [ ] Hardware H.264/H.265 encoding (NVENC/AMF/QuickSync) + MediaCodec.
- [ ] Low-latency WebRTC/UDP transport (TCP today).
- [ ] Wireless audio.

## License

[MIT](LICENSE).
