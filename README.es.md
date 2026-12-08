# OpenWirelessDisplay

<div align="center">
  <img src="./assets/banner.png" alt="Banner de OpenWirelessDisplay" width="100%" />

[English](README.md) · **Español** · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)
</div>

Alternativa **open source (MIT)** a Spacedesk: convierte uno o varios dispositivos **Android** en
**monitores secundarios inalámbricos** (espejo o **extendido**) de una PC **Windows** en la misma
red Wi-Fi/LAN.

> **Estado: estable** ✅ — probado en Windows 11 y Android.
> Descarga el MSI y el APK en **[Releases](https://github.com/jhonsu01/OpenWirelessDisplay/releases/latest)**.

## Características

- 🔒 **Emparejamiento por PIN** (6 dígitos, se renueva tras cada vínculo).
- 📡 **Detección automática** en la red local vía **mDNS/DNS-SD** + **conexión manual por IP**.
- 🖥️➡️📱 **Modo extendido**: usa el teléfono como un monitor **nuevo** (no solo espejo) mediante un
  driver de pantalla virtual open source, instalable con un botón desde la app.
- 👥 **Multidispositivo**: cada teléfono puede mostrar **un monitor distinto** a la vez.
- 🖱️ **Cursor visible** en los monitores virtuales, para arrastrar ventanas entre pantallas.
- ⚡ **Baja latencia**: reescalado + descarte de cuadros atrasados (solo se decodifica el más reciente).
- 🌍 **9 idiomas** en ambas apps (detectados automáticamente y cambiables en cualquier momento).
- 🌙 **Tema oscuro completo** en ambas apps.
- 📦 **MSI** (Windows) y **APK** (Android) generados por CI, con la versión en el nombre del archivo.

## Inicio rápido

1. Instala el **MSI** en Windows y abre **OpenWirelessDisplay Server**.
2. *(Opcional, para extender)* Pulsa **"+ Monitor virtual"** para instalar el driver, ponlo en
   **"Extender"** en la Configuración de pantalla de Windows y pulsa **"↻ Actualizar lista"**.
3. Elige el **monitor a compartir** y pulsa **Iniciar**. Verás un **PIN** y la IP.
4. Abre la app **OpenWirelessDisplay** en Android (misma Wi-Fi). El PC aparece solo
   (o usa **"Conectar por IP manualmente"**). Escribe el **PIN** y empareja.
5. Si el servidor ofrece varios monitores, **elige cuál ver**. Los toques controlan el cursor en
   ese monitor; **cada dispositivo puede ver un monitor distinto**.

> El MSI añade las reglas del Firewall de Windows que necesita (TCP 7345 y mDNS UDP 5353).

## Modo extendido (un monitor nuevo, no un espejo)

Windows solo crea un monitor nuevo mediante un driver de pantalla virtual. El botón
**"+ Monitor virtual"** descarga el
[Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver) oficial
(open source) y lanza su instalador. Guía paso a paso: [`docs/MODO-EXTENDIDO.md`](docs/MODO-EXTENDIDO.md).

## Idiomas

English · Español · Português · Français · Deutsch · Русский · 简体中文 · 日本語 · 한국어

- **Servidor Windows:** sigue el idioma de Windows; cámbialo con el selector 🌐 (se recuerda).
- **App Android:** sigue el idioma del teléfono; cámbialo con el botón 🌐 o, en Android 13+,
  en *Ajustes › Aplicaciones › OpenWirelessDisplay › Idioma*.
- Las traducciones están en [`server-windows/src/Core/Loc.cs`](server-windows/src/Core/Loc.cs) y
  [`execution/gen_android_strings.py`](execution/gen_android_strings.py) (genera los
  `strings.xml` de Android).

## Arquitectura

```
  SERVER (Windows, .NET 8 / WPF)                 CLIENT (Android, Kotlin)
  ┌───────────────────────────────┐            ┌───────────────────────────────┐
  │ ScreenCapturer (GDI → JPEG)   │            │ DiscoveryManager (NsdManager) │
  │ MdnsResponder (DNS-SD)        │  mDNS  ◄───┤  finds _openwdisplay._tcp    │
  │ PinManager (6-digit PIN)      │            │ PIN dialog + monitor picker   │
  │ StreamServer (TCP, 1 capturer │  TCP   ───►│ VideoClient (handshake + RX)  │
  │   per client, live switching) │  frames    │ DisplayActivity (SurfaceView) │
  │ InputInjector (SendInput)     │  ◄────     │ touch → coords 0..1           │
  └───────────────────────────────┘  input     └───────────────────────────────┘
```

Protocolo binario (v2): `[1 byte Tipo][4 bytes BE Longitud][Datos]`. Ver
[`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) y
[`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).

## Estructura del repositorio

```
.
├── server-windows/      # Servidor .NET 8 (WPF) + MSI (WiX) + scaffold de driver IDD nativo (C++)
├── client-android/      # Cliente Kotlin (Material 3) + Gradle wrapper
├── docker/              # Imagen reproducible para compilar Android
├── execution/           # Versionado, generador de textos Android, build con Docker
├── docs/                # Guías (modo extendido)
├── .github/workflows/   # CI: build.yml (MSI + APK), release.yml (GitHub Release)
├── version.json         # Fuente única de la versión
└── CHANGELOG.md
```

## Compilar

**Servidor Windows → MSI** (.NET 8 SDK):

```powershell
python execution/bump_version.py sync
cd server-windows
dotnet publish src/OpenWirelessDisplay.Server.csproj -c Release -r win-x64 --self-contained true -o installer/publish
dotnet tool install --global wix --version 5.0.2
wix extension add -g WixToolset.Firewall.wixext/5.0.2
cd installer
wix build Package.wxs -arch x64 -ext WixToolset.Firewall.wixext -o OpenWirelessDisplay-Server-<version>.msi
```

**Cliente Android → APK** — en nativo (JDK 17 + Android SDK 34) o en Docker (sin SDK local):

```powershell
cd client-android; .\gradlew assembleDebug       # app/build/outputs/apk/debug/
.\execution\build_apk_docker.ps1                 # .tmp/docker-apk/
```

O simplemente haz **push a GitHub**: [`build.yml`](.github/workflows/build.yml) compila ambos y un
**tag `vX.Y.Z`** ejecuta [`release.yml`](.github/workflows/release.yml), que publica una Release.

## Versionado

`version.json` es la fuente única. `execution/bump_version.py` la propaga a .NET (MSI) y a
Android (`versionName`/`versionCode`) y actualiza el `CHANGELOG`.

```powershell
python execution/bump_version.py patch   # 0.3.0 → 0.3.1
python execution/bump_version.py minor   # 0.3.0 → 0.4.0
```

## Hoja de ruta

- [x] PIN + mDNS + espejo + input + MSI + APK (CI).
- [x] Selector de monitor, modo extendido (driver virtual), multidispositivo (protocolo v2).
- [x] Cursor visible en monitores virtuales, baja latencia.
- [x] 9 idiomas y tema oscuro completo.
- [ ] Driver IDD nativo propio (`server-windows/driver/`).
- [ ] Codificación H.264/H.265 por hardware (NVENC/AMF/QuickSync) + MediaCodec.
- [ ] Transporte WebRTC/UDP de baja latencia (hoy TCP).
- [ ] Audio inalámbrico.

## Licencia

[MIT](LICENSE).
