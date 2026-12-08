# OpenWirelessDisplay

<div align="center">
  <img src="./assets/banner.png" alt="OpenWirelessDisplay 배너" width="100%" />

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **한국어**
</div>

Spacedesk의 **오픈 소스(MIT)** 대안: 같은 Wi-Fi/LAN에서 하나 이상의 **Android** 기기를
**Windows** PC의 **무선 보조 모니터**(미러링 또는 **확장**)로 바꿔 줍니다.

> **상태: 안정** ✅ — Windows 11과 Android에서 테스트를 마쳤습니다.
> MSI와 APK는 **[Releases](https://github.com/jhonsu01/OpenWirelessDisplay/releases/latest)**에서 받을 수 있습니다.

## 기능

- 🔒 **PIN 페어링**(6자리, 페어링할 때마다 새로 발급).
- 📡 **mDNS/DNS-SD**를 통한 로컬 네트워크 **자동 검색** + **IP 직접 연결**.
- 🖥️➡️📱 **확장 모드**: 오픈 소스 가상 디스플레이 드라이버로 휴대폰을 **새** 모니터처럼 사용합니다
  (단순 미러링이 아님). 앱에서 버튼 하나로 설치할 수 있습니다.
- 👥 **여러 기기**: 휴대폰마다 동시에 **서로 다른 모니터**를 표시할 수 있습니다.
- 🖱️ 가상 모니터에서도 **커서가 보여** 화면 사이로 창을 끌어 옮길 수 있습니다.
- ⚡ **낮은 지연 시간**: 해상도 축소 + 늦게 도착한 프레임 버리기(가장 최신 프레임만 디코딩).
- 🌍 두 앱 모두 **9개 언어** 지원(자동 감지, 언제든 변경 가능).
- 🌙 두 앱 모두 **완전한 다크 테마**.
- 📦 **MSI**(Windows)와 **APK**(Android)는 CI에서 빌드되며 파일 이름에 버전이 들어갑니다.

## 빠른 시작

1. Windows에 **MSI**를 설치하고 **OpenWirelessDisplay Server**를 엽니다.
2. *(선택 사항, 확장용)* **'+ 가상 모니터'**를 눌러 드라이버를 설치하고, Windows 디스플레이 설정에서
   **'확장'**으로 지정한 뒤 **'↻ 목록 새로 고침'**을 누릅니다.
3. **공유할 모니터**를 고르고 **시작**을 누르면 **PIN**과 IP가 표시됩니다.
4. Android에서 **OpenWirelessDisplay** 앱을 엽니다(같은 Wi-Fi). PC가 자동으로 나타납니다
   (또는 **'IP로 직접 연결'** 사용). **PIN**을 입력해 페어링합니다.
5. 서버가 여러 모니터를 제공하면 **볼 모니터를 선택**합니다. 터치로 해당 모니터의 커서를 조작하며,
   **기기마다 다른 모니터를 볼 수 있습니다**.

> MSI가 필요한 Windows 방화벽 규칙(TCP 7345, mDNS UDP 5353)을 자동으로 추가합니다.

## 확장 모드(미러링이 아닌 새 모니터)

Windows에서 새 모니터는 가상 디스플레이 드라이버로만 만들 수 있습니다. **'+ 가상 모니터'** 버튼은
공식 오픈 소스 [Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver)를
내려받아 설치 프로그램을 실행합니다. 단계별 안내: [`docs/MODO-EXTENDIDO.md`](docs/MODO-EXTENDIDO.md).

## 언어

English · Español · Português · Français · Deutsch · Русский · 简体中文 · 日本語 · 한국어

- **Windows 서버:** Windows 언어를 따르며 🌐 선택기로 바꿀 수 있습니다(설정이 저장됨).
- **Android 앱:** 휴대폰 언어를 따르며 🌐 버튼으로 바꿀 수 있고, Android 13 이상에서는
  *설정 › 앱 › OpenWirelessDisplay › 언어*에서도 변경할 수 있습니다.
- 번역은 [`server-windows/src/Core/Loc.cs`](server-windows/src/Core/Loc.cs)와
  [`execution/gen_android_strings.py`](execution/gen_android_strings.py)(Android `strings.xml` 생성)에 있습니다.

## 아키텍처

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

바이너리 프로토콜(v2): `[1바이트 유형][4바이트 BE 길이][데이터]`.
[`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs)와
[`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt)를 참고하세요.

## 저장소 구조

```
.
├── server-windows/      # .NET 8 서버(WPF) + MSI(WiX) + 네이티브 IDD 드라이버 골격(C++)
├── client-android/      # Kotlin 클라이언트(Material 3) + Gradle Wrapper
├── docker/              # 재현 가능한 Android 빌드 이미지
├── execution/           # 버전 관리, Android 문자열 생성기, Docker 빌드 스크립트
├── docs/                # 가이드(확장 모드)
├── .github/workflows/   # CI: build.yml(MSI + APK), release.yml(GitHub Release)
├── version.json         # 버전의 단일 원천
└── CHANGELOG.md
```

## 빌드

**Windows 서버 → MSI**(.NET 8 SDK):

```powershell
python execution/bump_version.py sync
cd server-windows
dotnet publish src/OpenWirelessDisplay.Server.csproj -c Release -r win-x64 --self-contained true -o installer/publish
dotnet tool install --global wix --version 5.0.2
wix extension add -g WixToolset.Firewall.wixext/5.0.2
cd installer
wix build Package.wxs -arch x64 -ext WixToolset.Firewall.wixext -o OpenWirelessDisplay-Server-<version>.msi
```

**Android 클라이언트 → APK** — 네이티브(JDK 17 + Android SDK 34) 또는 Docker(로컬 SDK 불필요):

```powershell
cd client-android; .\gradlew assembleDebug       # app/build/outputs/apk/debug/
.\execution\build_apk_docker.ps1                 # .tmp/docker-apk/
```

또는 **GitHub에 push**만 하면 됩니다. [`build.yml`](.github/workflows/build.yml)이 둘 다 빌드하고,
**`vX.Y.Z` 태그**를 push하면 [`release.yml`](.github/workflows/release.yml)이 Release를 게시합니다.

## 버전 관리

`version.json`이 단일 원천입니다. `execution/bump_version.py`가 .NET(MSI)과
Android(`versionName`/`versionCode`)에 반영하고 `CHANGELOG`를 갱신합니다.

```powershell
python execution/bump_version.py patch   # 0.3.0 → 0.3.1
python execution/bump_version.py minor   # 0.3.0 → 0.4.0
```

## 로드맵

- [x] PIN + mDNS + 미러링 + 입력 + MSI + APK(CI).
- [x] 모니터 선택, 확장 모드(가상 드라이버), 여러 기기(프로토콜 v2).
- [x] 가상 모니터 커서 표시, 낮은 지연 시간.
- [x] 9개 언어와 완전한 다크 테마.
- [ ] 자체 네이티브 IDD 드라이버(`server-windows/driver/`).
- [ ] 하드웨어 H.264/H.265 인코딩(NVENC/AMF/QuickSync) + MediaCodec.
- [ ] 저지연 WebRTC/UDP 전송(현재 TCP).
- [ ] 무선 오디오.

## 라이선스

[MIT](LICENSE).
