# OpenWirelessDisplay

<div align="center">
  <img src="./assets/banner.png" alt="Banner do OpenWirelessDisplay" width="100%" />

[English](README.md) · [Español](README.es.md) · **Português** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)
</div>

Alternativa **open source (MIT)** ao Spacedesk: transforme um ou mais dispositivos **Android** em
**monitores secundários sem fio** (espelho ou **estendido**) de um PC **Windows** na mesma rede
Wi-Fi/LAN.

> **Status: estável** ✅ — testado no Windows 11 e no Android.
> Baixe o MSI e o APK em **[Releases](https://github.com/jhonsu01/OpenWirelessDisplay/releases/latest)**.

## Recursos

- 🔒 **Pareamento por PIN** (6 dígitos, renovado a cada pareamento).
- 📡 **Descoberta automática** na rede local via **mDNS/DNS-SD** + **conexão manual por IP**.
- 🖥️➡️📱 **Modo estendido**: use o celular como um monitor **novo** (não só espelho) com um driver
  de tela virtual open source, instalável com um botão no próprio app.
- 👥 **Vários dispositivos**: cada celular pode mostrar **um monitor diferente** ao mesmo tempo.
- 🖱️ **Cursor visível** nos monitores virtuais, para arrastar janelas entre as telas.
- ⚡ **Baixa latência**: redimensionamento + descarte de quadros atrasados (só o mais recente é decodificado).
- 🌍 **9 idiomas** nos dois apps (detecção automática, troca a qualquer momento).
- 🌙 **Tema escuro completo** nos dois apps.
- 📦 **MSI** (Windows) e **APK** (Android) gerados pelo CI, com a versão no nome do arquivo.

## Início rápido

1. Instale o **MSI** no Windows e abra o **OpenWirelessDisplay Server**.
2. *(Opcional, para estender)* Clique em **"+ Monitor virtual"** para instalar o driver, defina-o
   como **"Estender"** nas Configurações de vídeo do Windows e clique em **"↻ Atualizar lista"**.
3. Escolha o **monitor a compartilhar** e clique em **Iniciar**. Você verá um **PIN** e o IP.
4. Abra o app **OpenWirelessDisplay** no Android (mesmo Wi-Fi). O PC aparece sozinho
   (ou use **"Conectar por IP manualmente"**). Digite o **PIN** e faça o pareamento.
5. Se o servidor oferecer vários monitores, **escolha qual ver**. Os toques controlam o cursor
   nesse monitor; **cada dispositivo pode ver um monitor diferente**.

> O MSI adiciona as regras do Firewall do Windows necessárias (TCP 7345 e mDNS UDP 5353).

## Modo estendido (um monitor novo, não um espelho)

O Windows só cria um monitor novo por meio de um driver de tela virtual. O botão
**"+ Monitor virtual"** baixa o
[Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver) oficial
(open source) e abre o instalador. Guia passo a passo: [`docs/MODO-EXTENDIDO.md`](docs/MODO-EXTENDIDO.md).

## Idiomas

English · Español · Português · Français · Deutsch · Русский · 简体中文 · 日本語 · 한국어

- **Servidor Windows:** segue o idioma do Windows; troque pelo seletor 🌐 (fica salvo).
- **App Android:** segue o idioma do celular; troque pelo botão 🌐 ou, no Android 13+, em
  *Configurações › Apps › OpenWirelessDisplay › Idioma*.
- As traduções ficam em [`server-windows/src/Core/Loc.cs`](server-windows/src/Core/Loc.cs) e
  [`execution/gen_android_strings.py`](execution/gen_android_strings.py) (gera os
  `strings.xml` do Android).

## Arquitetura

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

Protocolo binário (v2): `[1 byte Tipo][4 bytes BE Tamanho][Dados]`. Veja
[`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) e
[`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).

## Estrutura do repositório

```
.
├── server-windows/      # Servidor .NET 8 (WPF) + MSI (WiX) + base de driver IDD nativo (C++)
├── client-android/      # Cliente Kotlin (Material 3) + Gradle wrapper
├── docker/              # Imagem reproduzível para compilar o Android
├── execution/           # Versionamento, gerador de textos Android, build com Docker
├── docs/                # Guias (modo estendido)
├── .github/workflows/   # CI: build.yml (MSI + APK), release.yml (GitHub Release)
├── version.json         # Fonte única da versão
└── CHANGELOG.md
```

## Compilação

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

**Cliente Android → APK** — nativo (JDK 17 + Android SDK 34) ou no Docker (sem SDK local):

```powershell
cd client-android; .\gradlew assembleDebug       # app/build/outputs/apk/debug/
.\execution\build_apk_docker.ps1                 # .tmp/docker-apk/
```

Ou simplesmente faça **push para o GitHub**: [`build.yml`](.github/workflows/build.yml) compila os
dois e uma **tag `vX.Y.Z`** executa [`release.yml`](.github/workflows/release.yml), que publica uma Release.

## Versionamento

`version.json` é a fonte única. `execution/bump_version.py` a propaga para o .NET (MSI) e o
Android (`versionName`/`versionCode`) e atualiza o `CHANGELOG`.

```powershell
python execution/bump_version.py patch   # 0.3.0 → 0.3.1
python execution/bump_version.py minor   # 0.3.0 → 0.4.0
```

## Roteiro

- [x] PIN + mDNS + espelho + entrada + MSI + APK (CI).
- [x] Seletor de monitor, modo estendido (driver virtual), vários dispositivos (protocolo v2).
- [x] Cursor visível nos monitores virtuais, baixa latência.
- [x] 9 idiomas e tema escuro completo.
- [ ] Driver IDD nativo próprio (`server-windows/driver/`).
- [ ] Codificação H.264/H.265 por hardware (NVENC/AMF/QuickSync) + MediaCodec.
- [ ] Transporte WebRTC/UDP de baixa latência (hoje TCP).
- [ ] Áudio sem fio.

## Licença

[MIT](LICENSE).
