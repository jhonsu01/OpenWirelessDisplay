# OpenWirelessDisplay

<div align="center">
  <img src="./assets/banner.png" alt="OpenWirelessDisplay-Banner" width="100%" />

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · **Deutsch** · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)
</div>

Eine **Open-Source-Alternative (MIT)** zu Spacedesk: Mach ein oder mehrere **Android**-Geräte zu
**kabellosen Zweitmonitoren** (gespiegelt oder **erweitert**) für einen **Windows**-PC im selben
WLAN/LAN.

> **Status: stabil** ✅ — getestet unter Windows 11 und Android.
> MSI und APK gibt es unter **[Releases](https://github.com/jhonsu01/OpenWirelessDisplay/releases/latest)**.

## Funktionen

- 🔒 **Kopplung per PIN** (6 Ziffern, nach jeder Kopplung neu erzeugt).
- 📡 **Automatische Erkennung** im lokalen Netz über **mDNS/DNS-SD** + **manuelle Verbindung per IP**.
- 🖥️➡️📱 **Erweiterter Modus**: Nutze das Handy als **neuen** Monitor (nicht nur als Spiegel) –
  über einen Open-Source-Treiber für virtuelle Bildschirme, per Knopfdruck aus der App installierbar.
- 👥 **Mehrere Geräte**: Jedes Handy kann gleichzeitig **einen anderen Monitor** anzeigen.
- 🖱️ **Sichtbarer Mauszeiger** auf virtuellen Monitoren, um Fenster zwischen Bildschirmen zu ziehen.
- ⚡ **Geringe Latenz**: Herunterskalieren + Verwerfen verspäteter Frames (nur der neueste wird dekodiert).
- 🌍 **9 Sprachen** in beiden Apps (automatisch erkannt, jederzeit umschaltbar).
- 🌙 **Durchgehend dunkles Design** in beiden Apps.
- 📦 **MSI** (Windows) und **APK** (Android) per CI erstellt, mit Version im Dateinamen.

## Schnellstart

1. Installiere die **MSI** unter Windows und öffne **OpenWirelessDisplay Server**.
2. *(Optional, zum Erweitern)* Klicke auf **„+ Virtueller Monitor“**, um den Treiber zu
   installieren, stelle ihn in den Windows-Anzeigeeinstellungen auf **„Erweitern“** und klicke auf
   **„↻ Liste aktualisieren“**.
3. Wähle den **zu teilenden Monitor** und klicke auf **Starten**. Eine **PIN** und die IP erscheinen.
4. Öffne die App **OpenWirelessDisplay** auf Android (gleiches WLAN). Der PC erscheint automatisch
   (oder nutze **„Manuell per IP verbinden“**). Gib die **PIN** ein und kopple.
5. Bietet der Server mehrere Monitore an, **wähle den gewünschten aus**. Berührungen steuern den
   Mauszeiger auf diesem Monitor; **jedes Gerät kann einen anderen Monitor anzeigen**.

> Die MSI legt die nötigen Regeln in der Windows-Firewall an (TCP 7345 und mDNS UDP 5353).

## Erweiterter Modus (ein neuer Monitor, kein Spiegel)

Windows erzeugt einen neuen Monitor nur über einen Treiber für virtuelle Bildschirme. Der Knopf
**„+ Virtueller Monitor“** lädt den offiziellen Open-Source-
[Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver) herunter und
startet dessen Installer. Schritt-für-Schritt-Anleitung: [`docs/MODO-EXTENDIDO.md`](docs/MODO-EXTENDIDO.md).

## Sprachen

English · Español · Português · Français · Deutsch · Русский · 简体中文 · 日本語 · 한국어

- **Windows-Server:** folgt der Windows-Sprache; umschaltbar über die Auswahl 🌐 (wird gespeichert).
- **Android-App:** folgt der Sprache des Handys; umschaltbar über den Knopf 🌐 oder ab Android 13
  unter *Einstellungen › Apps › OpenWirelessDisplay › Sprache*.
- Die Übersetzungen liegen in [`server-windows/src/Core/Loc.cs`](server-windows/src/Core/Loc.cs) und
  [`execution/gen_android_strings.py`](execution/gen_android_strings.py) (erzeugt die
  Android-`strings.xml`).

<!-- ARCH:START -->
## Architektur

So arbeiten die beiden Apps zusammen. GitHub zeichnet die Diagramme – mit den Steuerelementen kannst du zoomen, verschieben oder sie im Vollbild öffnen.

### Komponenten

```mermaid
flowchart LR
  subgraph PC["Windows-PC · Server (.NET 8 / WPF)"]
    UI["Fenster: PIN, Monitor, Sprache"]
    SS["StreamServer"]
    PM["PinManager"]
    SC["ScreenCapturer"]
    II["InputInjector"]
    MD["MdnsResponder"]
    VDD["Virtual Display Driver (optional)"]
  end
  subgraph PH["Android-Handy · App (Kotlin)"]
    DM["DiscoveryManager"]
    VC["VideoClient"]
    DA["DisplayActivity"]
  end
  UI --> SS
  SS --> PM
  SS --> SC
  SS --> II
  VDD -. "erzeugt einen virtuellen Monitor" .-> SC
  MD -- "mDNS _openwdisplay._tcp" --> DM
  DM --> VC
  SS -- "TCP 7345 · JPEG-Frames" --> VC
  VC --> DA
  DA -- "Berührungen" --> VC
  VC -- "TCP 7345 · Berührungen" --> SS
```

### Kopplung und Übertragung

```mermaid
sequenceDiagram
  autonumber
  participant U as Nutzer
  participant S as PC-Server
  participant A as Android-App
  U->>S: Starten (zeigt die PIN)
  S-->>A: mDNS-Ankündigung (oder manuelle IP)
  U->>A: Wählt den PC und gibt die PIN ein
  A->>S: HELLO
  S-->>A: HELLO_ACK
  A->>S: PIN
  alt PIN korrekt
    S-->>A: PIN_OK
    S-->>A: MONITORS
    A->>U: Monitorauswahl
    U->>A: Wählt einen Monitor
    A->>S: SELECT_MONITOR
    loop Jeder Frame (~12 fps)
      S-->>A: FRAME
      A->>S: INPUT
    end
  else Falsche PIN (max. 5 Versuche)
    S-->>A: PIN_FAIL
  end
```

### Frame-Pipeline (geringe Latenz)

```mermaid
flowchart LR
  A["Monitor erfassen (GDI)"] --> B["Mauszeiger zeichnen"] --> C["Verkleinern ≤ 1600 px"] --> D["JPEG kodieren"] --> E["Per TCP senden"]
  E --> F["Nur neuesten Frame behalten"] --> G["JPEG dekodieren"] --> H["In SurfaceView zeichnen"]
  F -. "verwirft verspätete Frames" .-> F
```

Das Handy behält nur den neuesten Frame: Hinkt die Dekodierung hinterher, werden alte Frames verworfen, statt sich als Verzögerung aufzustauen.

### Erweiterter Modus

```mermaid
flowchart TD
  E1["+ Virtueller Monitor klicken"] --> E2["Lädt den offiziellen VDD und öffnet den Installer (UAC)"] --> E3["Install Driver"] --> E4["Anzeigeeinstellungen → Erweitern"] --> E5["↻ Liste aktualisieren → virtuellen Monitor wählen"] --> E6["Starten → das Handy zeigt einen neuen Desktop"]
```

### Protokollnachrichten (v2)

Jede Nachricht ist `[1 Byte Typ][4 Byte Länge, Big-Endian][Nutzdaten]` über eine einzige TCP-Verbindung (Port 7345).

| Code | Richtung | Bedeutung |
|---|---|---|
| `0x01 HELLO` | 📱 → 🖥️ | App stellt sich vor |
| `0x81 HELLO_ACK` | 🖥️ → 📱 | Server fragt nach der PIN |
| `0x02 PIN` | 📱 → 🖥️ | 6-stellige PIN |
| `0x82 PIN_OK` | 🖥️ → 📱 | Gekoppelt (+ Auflösung, fps) |
| `0x83 PIN_FAIL` | 🖥️ → 📱 | Falsche PIN (+ verbleibende Versuche) |
| `0x84 MONITORS` | 🖥️ → 📱 | Liste der Monitore |
| `0x03 SELECT_MONITOR` | 📱 → 🖥️ | Gewählter Monitor (live änderbar) |
| `0x90 FRAME` | 🖥️ → 📱 | Frame: Breite, Höhe, JPEG |
| `0x10 INPUT` | 📱 → 🖥️ | Berührung: Aktion + x, y (0..1) |
| `0x7F BYE` | 📱 → 🖥️ | Trennen |
| `0xFE ERROR` | 🖥️ → 📱 | Fehler |

Quellcode: [`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).
<!-- ARCH:END -->

## Aufbau des Repositorys

```
.
├── server-windows/      # .NET-8-Server (WPF) + MSI (WiX) + Gerüst eines nativen IDD-Treibers (C++)
├── client-android/      # Kotlin-Client (Material 3) + Gradle Wrapper
├── docker/              # Reproduzierbares Image für den Android-Build
├── execution/           # Versionierung, Generator für Android-Texte, Docker-Build
├── docs/                # Anleitungen (erweiterter Modus)
├── .github/workflows/   # CI: build.yml (MSI + APK), release.yml (GitHub Release)
├── version.json         # Einzige Quelle der Version
└── CHANGELOG.md
```

## Bauen

**Windows-Server → MSI** (.NET 8 SDK):

```powershell
python execution/bump_version.py sync
cd server-windows
dotnet publish src/OpenWirelessDisplay.Server.csproj -c Release -r win-x64 --self-contained true -o installer/publish
dotnet tool install --global wix --version 5.0.2
wix extension add -g WixToolset.Firewall.wixext/5.0.2
cd installer
wix build Package.wxs -arch x64 -ext WixToolset.Firewall.wixext -o OpenWirelessDisplay-Server-<version>.msi
```

**Android-Client → APK** — nativ (JDK 17 + Android SDK 34) oder in Docker (ohne lokales SDK):

```powershell
cd client-android; .\gradlew assembleDebug       # app/build/outputs/apk/debug/
.\execution\build_apk_docker.ps1                 # .tmp/docker-apk/
```

Oder einfach **nach GitHub pushen**: [`build.yml`](.github/workflows/build.yml) baut beides, und ein
**Tag `vX.Y.Z`** startet [`release.yml`](.github/workflows/release.yml), das ein Release veröffentlicht.

## Versionierung

`version.json` ist die einzige Quelle. `execution/bump_version.py` überträgt sie nach .NET (MSI) und
Android (`versionName`/`versionCode`) und aktualisiert das `CHANGELOG`.

```powershell
python execution/bump_version.py patch   # 0.3.0 → 0.3.1
python execution/bump_version.py minor   # 0.3.0 → 0.4.0
```

## Roadmap

- [x] PIN + mDNS + Spiegelung + Eingabe + MSI + APK (CI).
- [x] Monitorauswahl, erweiterter Modus (virtueller Treiber), mehrere Geräte (Protokoll v2).
- [x] Sichtbarer Mauszeiger auf virtuellen Monitoren, geringe Latenz.
- [x] 9 Sprachen und durchgehend dunkles Design.
- [ ] Eigener nativer IDD-Treiber (`server-windows/driver/`).
- [ ] Hardware-Kodierung H.264/H.265 (NVENC/AMF/QuickSync) + MediaCodec.
- [ ] WebRTC/UDP-Transport mit geringer Latenz (heute TCP).
- [ ] Kabelloser Ton.

## Lizenz

[MIT](LICENSE).
