# OpenWirelessDisplay

<div align="center">
  <img src="./assets/banner.png" alt="OpenWirelessDisplay バナー" width="100%" />

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · **日本語** · [한국어](README.ko.md)
</div>

Spacedesk の**オープンソース（MIT）**な代替：同じ Wi-Fi/LAN 上で、1 台または複数の **Android**
デバイスを **Windows** PC の**ワイヤレス セカンドモニター**（ミラーまたは**拡張**）にします。

> **ステータス：安定版** ✅ — Windows 11 と Android で動作確認済み。
> MSI と APK は **[Releases](https://github.com/jhonsu01/OpenWirelessDisplay/releases/latest)** からダウンロードできます。

## 主な機能

- 🔒 **PIN によるペアリング**（6 桁。ペアリングのたびに更新）。
- 📡 **mDNS/DNS-SD** によるローカルネットワーク上の**自動検出** + **IP アドレスでの手動接続**。
- 🖥️➡️📱 **拡張モード**：オープンソースの仮想ディスプレイ ドライバーにより、スマートフォンを
  **新しい**モニターとして使えます（ミラーだけではありません）。アプリからボタン 1 つでインストール。
- 👥 **複数デバイス**：各スマートフォンが同時に**別々のモニター**を表示できます。
- 🖱️ 仮想モニター上でも**カーソルが表示**され、画面間でウィンドウをドラッグできます。
- ⚡ **低遅延**：縮小処理 + 遅れたフレームの破棄（最新フレームだけをデコード）。
- 🌍 両アプリとも **9 言語**に対応（自動判別、いつでも切り替え可能）。
- 🌙 両アプリとも**完全なダークテーマ**。
- 📦 **MSI**（Windows）と **APK**（Android）は CI でビルドされ、ファイル名にバージョンが入ります。

## クイックスタート

1. Windows に **MSI** をインストールし、**OpenWirelessDisplay Server** を開きます。
2. *（任意：拡張する場合）* **「+ 仮想モニター」**を押してドライバーをインストールし、Windows の
   「ディスプレイの設定」で**「拡張」**に設定してから**「↻ 一覧を更新」**を押します。
3. **共有するモニター**を選んで**開始**を押すと、**PIN** と IP が表示されます。
4. Android で **OpenWirelessDisplay** アプリを開きます（同じ Wi-Fi）。PC は自動的に表示されます
   （または**「IP アドレスで手動接続」**を使用）。**PIN** を入力してペアリングします。
5. サーバーが複数のモニターを提供している場合は、**表示するモニターを選択**します。タッチ操作で
   そのモニター上のカーソルを動かせます。**デバイスごとに別のモニターを表示できます**。

> MSI は必要な Windows ファイアウォールの規則（TCP 7345 と mDNS UDP 5353）を自動で追加します。

## 拡張モード（ミラーではなく新しいモニター）

Windows で新しいモニターを作れるのは仮想ディスプレイ ドライバーだけです。**「+ 仮想モニター」**
ボタンは公式のオープンソース
[Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver) をダウンロードし、
インストーラーを起動します。手順ガイド：[`docs/MODO-EXTENDIDO.md`](docs/MODO-EXTENDIDO.md)。

## 対応言語

English · Español · Português · Français · Deutsch · Русский · 简体中文 · 日本語 · 한국어

- **Windows サーバー：** Windows の言語に従います。🌐 セレクターで変更できます（設定は保存されます）。
- **Android アプリ：** スマートフォンの言語に従います。🌐 ボタンで変更でき、Android 13 以降は
  *設定 › アプリ › OpenWirelessDisplay › 言語* からも変更できます。
- 翻訳は [`server-windows/src/Core/Loc.cs`](server-windows/src/Core/Loc.cs) と
  [`execution/gen_android_strings.py`](execution/gen_android_strings.py)（Android の
  `strings.xml` を生成）にあります。

## アーキテクチャ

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

バイナリ プロトコル（v2）：`[1 バイト 種別][4 バイト BE 長さ][データ]`。詳細は
[`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) と
[`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt) を参照してください。

## リポジトリ構成

```
.
├── server-windows/      # .NET 8 サーバー（WPF）+ MSI（WiX）+ ネイティブ IDD ドライバーの雛形（C++）
├── client-android/      # Kotlin クライアント（Material 3）+ Gradle Wrapper
├── docker/              # 再現可能な Android ビルド用イメージ
├── execution/           # バージョン管理、Android 文字列ジェネレーター、Docker ビルド
├── docs/                # ガイド（拡張モード）
├── .github/workflows/   # CI：build.yml（MSI + APK）、release.yml（GitHub Release）
├── version.json         # バージョンの唯一の情報源
└── CHANGELOG.md
```

## ビルド

**Windows サーバー → MSI**（.NET 8 SDK）：

```powershell
python execution/bump_version.py sync
cd server-windows
dotnet publish src/OpenWirelessDisplay.Server.csproj -c Release -r win-x64 --self-contained true -o installer/publish
dotnet tool install --global wix --version 5.0.2
wix extension add -g WixToolset.Firewall.wixext/5.0.2
cd installer
wix build Package.wxs -arch x64 -ext WixToolset.Firewall.wixext -o OpenWirelessDisplay-Server-<version>.msi
```

**Android クライアント → APK** — ネイティブ（JDK 17 + Android SDK 34）または Docker（ローカル SDK 不要）：

```powershell
cd client-android; .\gradlew assembleDebug       # app/build/outputs/apk/debug/
.\execution\build_apk_docker.ps1                 # .tmp/docker-apk/
```

または **GitHub に push** するだけ：[`build.yml`](.github/workflows/build.yml) が両方をビルドし、
**`vX.Y.Z` タグ**で [`release.yml`](.github/workflows/release.yml) が Release を公開します。

## バージョン管理

`version.json` が唯一の情報源です。`execution/bump_version.py` が .NET（MSI）と
Android（`versionName`/`versionCode`）へ反映し、`CHANGELOG` を更新します。

```powershell
python execution/bump_version.py patch   # 0.3.0 → 0.3.1
python execution/bump_version.py minor   # 0.3.0 → 0.4.0
```

## ロードマップ

- [x] PIN + mDNS + ミラー + 入力 + MSI + APK（CI）。
- [x] モニター選択、拡張モード（仮想ドライバー）、複数デバイス（プロトコル v2）。
- [x] 仮想モニター上のカーソル表示、低遅延。
- [x] 9 言語と完全なダークテーマ。
- [ ] 独自のネイティブ IDD ドライバー（`server-windows/driver/`）。
- [ ] ハードウェア H.264/H.265 エンコード（NVENC/AMF/QuickSync）+ MediaCodec。
- [ ] 低遅延の WebRTC/UDP 転送（現在は TCP）。
- [ ] ワイヤレス オーディオ。

## ライセンス

[MIT](LICENSE)。
