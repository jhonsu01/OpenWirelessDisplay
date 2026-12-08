# OpenWirelessDisplay

<div align="center">
  <img src="./assets/banner.png" alt="Баннер OpenWirelessDisplay" width="100%" />

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Русский** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)
</div>

**Открытая (MIT)** альтернатива Spacedesk: превратите одно или несколько устройств **Android** в
**беспроводные дополнительные мониторы** (зеркало или **расширение**) для ПК с **Windows** в той же
сети Wi-Fi/LAN.

> **Статус: стабильно** ✅ — проверено на Windows 11 и Android.
> MSI и APK можно скачать в разделе **[Releases](https://github.com/jhonsu01/OpenWirelessDisplay/releases/latest)**.

## Возможности

- 🔒 **Сопряжение по PIN-коду** (6 цифр, обновляется после каждого сопряжения).
- 📡 **Автоматическое обнаружение** в локальной сети через **mDNS/DNS-SD** + **ручное подключение по IP**.
- 🖥️➡️📱 **Режим расширения**: телефон работает как **новый** монитор (а не только зеркало) благодаря
  драйверу виртуального дисплея с открытым кодом, который устанавливается одной кнопкой из приложения.
- 👥 **Несколько устройств**: каждый телефон может одновременно показывать **свой монитор**.
- 🖱️ **Видимый курсор** на виртуальных мониторах — удобно перетаскивать окна между экранами.
- ⚡ **Низкая задержка**: масштабирование + отбрасывание запоздавших кадров (декодируется только последний).
- 🌍 **9 языков** в обоих приложениях (определяются автоматически, переключаются в любой момент).
- 🌙 **Полностью тёмная тема** в обоих приложениях.
- 📦 **MSI** (Windows) и **APK** (Android) собираются в CI, версия указана в имени файла.

## Быстрый старт

1. Установите **MSI** в Windows и откройте **OpenWirelessDisplay Server**.
2. *(Необязательно, для расширения)* Нажмите **«+ Виртуальный монитор»**, чтобы установить драйвер,
   выберите для него режим **«Расширить»** в параметрах дисплея Windows и нажмите
   **«↻ Обновить список»**.
3. Выберите **монитор для трансляции** и нажмите **Запустить**. Появятся **PIN-код** и IP-адрес.
4. Откройте приложение **OpenWirelessDisplay** на Android (та же сеть Wi-Fi). ПК появится сам
   (или используйте **«Подключиться по IP вручную»**). Введите **PIN-код** и выполните сопряжение.
5. Если сервер предлагает несколько мониторов, **выберите нужный**. Касания управляют курсором на этом
   мониторе; **каждое устройство может показывать свой монитор**.

> MSI добавляет нужные правила брандмауэра Windows (TCP 7345 и mDNS UDP 5353).

## Режим расширения (новый монитор, а не зеркало)

Windows создаёт новый монитор только через драйвер виртуального дисплея. Кнопка
**«+ Виртуальный монитор»** загружает официальный открытый
[Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver) и запускает его
установщик. Пошаговое руководство: [`docs/MODO-EXTENDIDO.md`](docs/MODO-EXTENDIDO.md).

## Языки

English · Español · Português · Français · Deutsch · Русский · 简体中文 · 日本語 · 한국어

- **Сервер Windows:** использует язык Windows; меняется селектором 🌐 (выбор запоминается).
- **Приложение Android:** использует язык телефона; меняется кнопкой 🌐, а на Android 13+ — в
  *Настройки › Приложения › OpenWirelessDisplay › Язык*.
- Переводы находятся в [`server-windows/src/Core/Loc.cs`](server-windows/src/Core/Loc.cs) и
  [`execution/gen_android_strings.py`](execution/gen_android_strings.py) (генерирует файлы
  `strings.xml` для Android).

## Архитектура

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

Двоичный протокол (v2): `[1 байт Тип][4 байта BE Длина][Данные]`. См.
[`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) и
[`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).

## Структура репозитория

```
.
├── server-windows/      # Сервер .NET 8 (WPF) + MSI (WiX) + заготовка собственного драйвера IDD (C++)
├── client-android/      # Клиент на Kotlin (Material 3) + Gradle Wrapper
├── docker/              # Воспроизводимый образ для сборки Android
├── execution/           # Версии, генератор строк Android, сборка в Docker
├── docs/                # Руководства (режим расширения)
├── .github/workflows/   # CI: build.yml (MSI + APK), release.yml (GitHub Release)
├── version.json         # Единый источник версии
└── CHANGELOG.md
```

## Сборка

**Сервер Windows → MSI** (.NET 8 SDK):

```powershell
python execution/bump_version.py sync
cd server-windows
dotnet publish src/OpenWirelessDisplay.Server.csproj -c Release -r win-x64 --self-contained true -o installer/publish
dotnet tool install --global wix --version 5.0.2
wix extension add -g WixToolset.Firewall.wixext/5.0.2
cd installer
wix build Package.wxs -arch x64 -ext WixToolset.Firewall.wixext -o OpenWirelessDisplay-Server-<version>.msi
```

**Клиент Android → APK** — нативно (JDK 17 + Android SDK 34) или в Docker (без локального SDK):

```powershell
cd client-android; .\gradlew assembleDebug       # app/build/outputs/apk/debug/
.\execution\build_apk_docker.ps1                 # .tmp/docker-apk/
```

Или просто сделайте **push в GitHub**: [`build.yml`](.github/workflows/build.yml) соберёт оба
пакета, а **тег `vX.Y.Z`** запустит [`release.yml`](.github/workflows/release.yml), который опубликует Release.

## Версии

`version.json` — единый источник. `execution/bump_version.py` переносит версию в .NET (MSI) и
Android (`versionName`/`versionCode`) и обновляет `CHANGELOG`.

```powershell
python execution/bump_version.py patch   # 0.3.0 → 0.3.1
python execution/bump_version.py minor   # 0.3.0 → 0.4.0
```

## План развития

- [x] PIN + mDNS + зеркало + ввод + MSI + APK (CI).
- [x] Выбор монитора, режим расширения (виртуальный драйвер), несколько устройств (протокол v2).
- [x] Видимый курсор на виртуальных мониторах, низкая задержка.
- [x] 9 языков и полностью тёмная тема.
- [ ] Собственный драйвер IDD (`server-windows/driver/`).
- [ ] Аппаратное кодирование H.264/H.265 (NVENC/AMF/QuickSync) + MediaCodec.
- [ ] Транспорт WebRTC/UDP с низкой задержкой (сейчас TCP).
- [ ] Беспроводной звук.

## Лицензия

[MIT](LICENSE).
