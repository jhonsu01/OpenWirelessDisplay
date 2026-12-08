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

<!-- ARCH:START -->
## アーキテクチャ

2 つのアプリがどのように連携するかを示します。図は GitHub が描画し、各図のコントロールで拡大・移動・全画面表示ができます。

### コンポーネント

```mermaid
flowchart LR
  subgraph PC["Windows PC · サーバー（.NET 8 / WPF）"]
    UI["ウィンドウ：PIN・モニター・言語"]
    SS["StreamServer"]
    PM["PinManager"]
    SC["ScreenCapturer"]
    II["InputInjector"]
    MD["MdnsResponder"]
    VDD["Virtual Display Driver（任意）"]
  end
  subgraph PH["Android スマートフォン · アプリ（Kotlin）"]
    DM["DiscoveryManager"]
    VC["VideoClient"]
    DA["DisplayActivity"]
  end
  UI --> SS
  SS --> PM
  SS --> SC
  SS --> II
  VDD -. "仮想モニターを作成" .-> SC
  MD -- "mDNS _openwdisplay._tcp" --> DM
  DM --> VC
  SS -- "TCP 7345 · JPEG フレーム" --> VC
  VC --> DA
  DA -- "タッチ" --> VC
  VC -- "TCP 7345 · タッチ" --> SS
```

### ペアリングと配信の流れ

```mermaid
sequenceDiagram
  autonumber
  participant U as ユーザー
  participant S as PC サーバー
  participant A as Android アプリ
  U->>S: 開始（PIN を表示）
  S-->>A: mDNS 告知（または手動 IP）
  U->>A: PC を選び PIN を入力
  A->>S: HELLO
  S-->>A: HELLO_ACK
  A->>S: PIN
  alt PIN が正しい
    S-->>A: PIN_OK
    S-->>A: MONITORS
    A->>U: モニター選択
    U->>A: モニターを選ぶ
    A->>S: SELECT_MONITOR
    loop 毎フレーム（約 12 fps）
      S-->>A: FRAME
      A->>S: INPUT
    end
  else PIN が違う（最大 5 回）
    S-->>A: PIN_FAIL
  end
```

### フレーム処理パイプライン（低遅延）

```mermaid
flowchart LR
  A["モニターをキャプチャ（GDI）"] --> B["カーソルを描画"] --> C["≤ 1600 px に縮小"] --> D["JPEG エンコード"] --> E["TCP で送信"]
  E --> F["最新フレームのみ保持"] --> G["JPEG デコード"] --> H["SurfaceView に描画"]
  F -. "遅れたフレームを破棄" .-> F
```

スマートフォンは最新のフレームだけを保持します。デコードが遅れた場合、古いフレームは遅延として溜まらずに破棄されます。

### 拡張モード

```mermaid
flowchart TD
  E1["+ 仮想モニターを押す"] --> E2["公式 VDD をダウンロードしてインストーラーを開く（UAC）"] --> E3["Install Driver"] --> E4["ディスプレイの設定 → 拡張"] --> E5["↻ 一覧を更新 → 仮想モニターを選択"] --> E6["開始 → スマートフォンに新しいデスクトップ"]
```

### プロトコル メッセージ（v2）

各メッセージは `[1 バイト 種別][4 バイト 長さ（ビッグエンディアン）][データ]` の形式で、1 本の TCP 接続（ポート 7345）でやり取りされます。

| コード | 方向 | 意味 |
|---|---|---|
| `0x01 HELLO` | 📱 → 🖥️ | アプリが名乗る |
| `0x81 HELLO_ACK` | 🖥️ → 📱 | サーバーが PIN を要求 |
| `0x02 PIN` | 📱 → 🖥️ | 6 桁の PIN |
| `0x82 PIN_OK` | 🖥️ → 📱 | ペアリング完了（+ 解像度・fps） |
| `0x83 PIN_FAIL` | 🖥️ → 📱 | PIN が違う（+ 残り回数） |
| `0x84 MONITORS` | 🖥️ → 📱 | モニター一覧 |
| `0x03 SELECT_MONITOR` | 📱 → 🖥️ | 選んだモニター（ライブで変更可） |
| `0x90 FRAME` | 🖥️ → 📱 | フレーム：幅・高さ・JPEG |
| `0x10 INPUT` | 📱 → 🖥️ | タッチ：操作 + x, y（0..1） |
| `0x7F BYE` | 📱 → 🖥️ | 切断 |
| `0xFE ERROR` | 🖥️ → 📱 | エラー |

ソースコード：[`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt)。
<!-- ARCH:END -->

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
