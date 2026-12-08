# OpenWirelessDisplay

<div align="center">
  <img src="./assets/banner.png" alt="OpenWirelessDisplay 横幅" width="100%" />

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md)
</div>

Spacedesk 的**开源（MIT）**替代方案：在同一 Wi-Fi/局域网内，把一台或多台 **Android** 设备变成
**Windows** 电脑的**无线副显示器**（镜像或**扩展**）。

> **状态：稳定** ✅ —— 已在 Windows 11 和 Android 上测试。
> 在 **[Releases](https://github.com/jhonsu01/OpenWirelessDisplay/releases/latest)** 下载 MSI 和 APK。

## 功能

- 🔒 **PIN 码配对**（6 位数字，每次配对后自动更换）。
- 📡 通过 **mDNS/DNS-SD** 在局域网内**自动发现** + **手动输入 IP 连接**。
- 🖥️➡️📱 **扩展模式**：借助开源虚拟显示驱动，把手机当作一台**新的**显示器（而不只是镜像），
  在应用内一键即可安装。
- 👥 **多设备**：每部手机可同时显示**不同的显示器**。
- 🖱️ 虚拟显示器上**可见鼠标指针**，方便在屏幕之间拖动窗口。
- ⚡ **低延迟**：缩放画面 + 丢弃过时帧（只解码最新一帧）。
- 🌍 两个应用均支持 **9 种语言**（自动识别，可随时切换）。
- 🌙 两个应用均为**全深色主题**。
- 📦 由 CI 构建 **MSI**（Windows）和 **APK**（Android），文件名中带有版本号。

## 快速开始

1. 在 Windows 上安装 **MSI**，然后打开 **OpenWirelessDisplay Server**。
2. *（可选，用于扩展）* 点击 **“+ 虚拟显示器”** 安装驱动，在 Windows“显示设置”中将其设为
   **“扩展”**，然后点击 **“↻ 刷新列表”**。
3. 选择**要共享的显示器**并点击**启动**，界面会显示 **PIN 码**和 IP。
4. 在 Android 上打开 **OpenWirelessDisplay** 应用（连接同一 Wi-Fi），电脑会自动出现
   （或使用 **“手动通过 IP 连接”**）。输入 **PIN 码**完成配对。
5. 如果服务器提供多个显示器，请**选择要查看的那一个**。触摸即可控制该显示器上的指针；
   **每台设备都可以查看不同的显示器**。

> MSI 会自动添加所需的 Windows 防火墙规则（TCP 7345 和 mDNS UDP 5353）。

## 扩展模式（新的显示器，而非镜像）

Windows 只能通过虚拟显示驱动创建新的显示器。**“+ 虚拟显示器”**按钮会下载官方开源的
[Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver) 并启动其安装程序。
分步指南：[`docs/MODO-EXTENDIDO.md`](docs/MODO-EXTENDIDO.md)。

## 语言

English · Español · Português · Français · Deutsch · Русский · 简体中文 · 日本語 · 한국어

- **Windows 服务器：** 跟随 Windows 语言；可通过 🌐 选择器切换（会被记住）。
- **Android 应用：** 跟随手机语言；可通过 🌐 按钮切换，Android 13 及以上也可在
  *设置 › 应用 › OpenWirelessDisplay › 语言* 中修改。
- 翻译文本位于 [`server-windows/src/Core/Loc.cs`](server-windows/src/Core/Loc.cs) 和
  [`execution/gen_android_strings.py`](execution/gen_android_strings.py)（用于生成 Android 的
  `strings.xml`）。

<!-- ARCH:START -->
## 架构

两个应用如何协同工作。图表由 GitHub 绘制，可使用图表控件缩放、平移或全屏查看。

### 组件

```mermaid
flowchart LR
  subgraph PC["Windows 电脑 · 服务器（.NET 8 / WPF）"]
    UI["窗口：PIN、显示器、语言"]
    SS["StreamServer"]
    PM["PinManager"]
    SC["ScreenCapturer"]
    II["InputInjector"]
    MD["MdnsResponder"]
    VDD["Virtual Display Driver（可选）"]
  end
  subgraph PH["Android 手机 · 应用（Kotlin）"]
    DM["DiscoveryManager"]
    VC["VideoClient"]
    DA["DisplayActivity"]
  end
  UI --> SS
  SS --> PM
  SS --> SC
  SS --> II
  VDD -. "创建虚拟显示器" .-> SC
  MD -- "mDNS _openwdisplay._tcp" --> DM
  DM --> VC
  SS -- "TCP 7345 · JPEG 帧" --> VC
  VC --> DA
  DA -- "触摸" --> VC
  VC -- "TCP 7345 · 触摸" --> SS
```

### 配对与传输流程

```mermaid
sequenceDiagram
  autonumber
  participant U as 用户
  participant S as 电脑服务器
  participant A as Android 应用
  U->>S: 启动（显示 PIN）
  S-->>A: mDNS 广播（或手动 IP）
  U->>A: 选择电脑并输入 PIN
  A->>S: HELLO
  S-->>A: HELLO_ACK
  A->>S: PIN
  alt PIN 正确
    S-->>A: PIN_OK
    S-->>A: MONITORS
    A->>U: 显示器选择
    U->>A: 选择一个显示器
    A->>S: SELECT_MONITOR
    loop 每一帧（约 12 fps）
      S-->>A: FRAME
      A->>S: INPUT
    end
  else PIN 错误（最多 5 次）
    S-->>A: PIN_FAIL
  end
```

### 帧处理流水线（低延迟）

```mermaid
flowchart LR
  A["捕获显示器（GDI）"] --> B["绘制鼠标指针"] --> C["缩放至 ≤ 1600 px"] --> D["JPEG 编码"] --> E["通过 TCP 发送"]
  E --> F["只保留最新一帧"] --> G["JPEG 解码"] --> H["在 SurfaceView 上绘制"]
  F -. "丢弃过时帧" .-> F
```

手机只保留最新一帧：如果解码跟不上，旧帧会被丢弃，而不会累积成延迟。

### 扩展模式

```mermaid
flowchart TD
  E1["点击 + 虚拟显示器"] --> E2["下载官方 VDD 并打开安装程序（UAC）"] --> E3["Install Driver"] --> E4["显示设置 → 扩展"] --> E5["↻ 刷新列表 → 选择虚拟显示器"] --> E6["启动 → 手机显示新的桌面"]
```

### 协议消息（v2）

每条消息格式为 `[1 字节 类型][4 字节 大端 长度][数据]`，通过同一条 TCP 连接（端口 7345）传输。

| 代码 | 方向 | 含义 |
|---|---|---|
| `0x01 HELLO` | 📱 → 🖥️ | 应用自我介绍 |
| `0x81 HELLO_ACK` | 🖥️ → 📱 | 服务器请求 PIN |
| `0x02 PIN` | 📱 → 🖥️ | 6 位 PIN |
| `0x82 PIN_OK` | 🖥️ → 📱 | 已配对（+ 分辨率、fps） |
| `0x83 PIN_FAIL` | 🖥️ → 📱 | PIN 错误（+ 剩余次数） |
| `0x84 MONITORS` | 🖥️ → 📱 | 显示器列表 |
| `0x03 SELECT_MONITOR` | 📱 → 🖥️ | 所选显示器（可实时切换） |
| `0x90 FRAME` | 🖥️ → 📱 | 帧：宽、高、JPEG |
| `0x10 INPUT` | 📱 → 🖥️ | 触摸：动作 + x, y（0..1） |
| `0x7F BYE` | 📱 → 🖥️ | 断开连接 |
| `0xFE ERROR` | 🖥️ → 📱 | 错误 |

源代码：[`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt)。
<!-- ARCH:END -->

## 仓库结构

```
.
├── server-windows/      # .NET 8 服务器（WPF）+ MSI（WiX）+ 原生 IDD 驱动骨架（C++）
├── client-android/      # Kotlin 客户端（Material 3）+ Gradle Wrapper
├── docker/              # 可复现的 Android 构建镜像
├── execution/           # 版本管理、Android 文本生成器、Docker 构建脚本
├── docs/                # 指南（扩展模式）
├── .github/workflows/   # CI：build.yml（MSI + APK）、release.yml（GitHub Release）
├── version.json         # 版本号的唯一来源
└── CHANGELOG.md
```

## 构建

**Windows 服务器 → MSI**（.NET 8 SDK）：

```powershell
python execution/bump_version.py sync
cd server-windows
dotnet publish src/OpenWirelessDisplay.Server.csproj -c Release -r win-x64 --self-contained true -o installer/publish
dotnet tool install --global wix --version 5.0.2
wix extension add -g WixToolset.Firewall.wixext/5.0.2
cd installer
wix build Package.wxs -arch x64 -ext WixToolset.Firewall.wixext -o OpenWirelessDisplay-Server-<version>.msi
```

**Android 客户端 → APK** —— 本地构建（JDK 17 + Android SDK 34）或在 Docker 中构建（无需本地 SDK）：

```powershell
cd client-android; .\gradlew assembleDebug       # app/build/outputs/apk/debug/
.\execution\build_apk_docker.ps1                 # .tmp/docker-apk/
```

或者直接**推送到 GitHub**：[`build.yml`](.github/workflows/build.yml) 会同时构建两者，
推送 **`vX.Y.Z` 标签**会运行 [`release.yml`](.github/workflows/release.yml) 并发布 Release。

## 版本管理

`version.json` 是唯一来源。`execution/bump_version.py` 会把版本同步到 .NET（MSI）和
Android（`versionName`/`versionCode`），并更新 `CHANGELOG`。

```powershell
python execution/bump_version.py patch   # 0.3.0 → 0.3.1
python execution/bump_version.py minor   # 0.3.0 → 0.4.0
```

## 路线图

- [x] PIN + mDNS + 镜像 + 输入 + MSI + APK（CI）。
- [x] 显示器选择、扩展模式（虚拟驱动）、多设备（协议 v2）。
- [x] 虚拟显示器上的可见指针、低延迟。
- [x] 9 种语言与全深色主题。
- [ ] 自研原生 IDD 驱动（`server-windows/driver/`）。
- [ ] 硬件 H.264/H.265 编码（NVENC/AMF/QuickSync）+ MediaCodec。
- [ ] 低延迟 WebRTC/UDP 传输（目前为 TCP）。
- [ ] 无线音频。

## 许可证

[MIT](LICENSE)。
