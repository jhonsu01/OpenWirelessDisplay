# Changelog

Todos los cambios notables de este proyecto se documentan aqui.
Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y versionado segun [SemVer](https://semver.org/lang/es/).

La version es gestionada automaticamente por `execution/bump_version.py`,
que toma `version.json` como fuente unica de verdad y la propaga al servidor
(.NET / MSI) y al cliente (Android `versionName`/`versionCode`).

## [Unreleased]
### Docs
- **Sección de arquitectura con diagramas Mermaid en los 9 README** (con zoom y pantalla completa en
  GitHub): componentes, secuencia de emparejamiento y transmisión, canal de cuadros de baja latencia,
  flujo del modo extendido y tabla de mensajes del protocolo v2. Generada desde una sola plantilla con
  `execution/gen_readme_architecture.py` y validada con `mermaid-cli` (36 diagramas).

## [0.3.0] - 2026-12-08
### Added
- **9 idiomas** en ambas apps: English, Español, Português, Français, Deutsch, Русский, 简体中文,
  日本語, 한국어.
  - **Servidor Windows:** detecta el idioma de Windows; selector 🌐 en la cabecera (cambio en
    caliente, se recuerda en `%APPDATA%\OpenWirelessDisplay\lang.txt`; `OWD_LANG` lo fuerza).
    Textos en `server-windows/src/Core/Loc.cs`, incluidos registro e instalador del driver.
  - **App Android:** sigue el idioma del teléfono; botón 🌐 con selector (AppCompat per-app
    locales) y, en Android 13+, *Ajustes › Idioma de la app* (`locales_config.xml`). Plurales
    correctos (ruso incluido). Recursos generados desde una sola tabla con
    `execution/gen_android_strings.py`.
- **README en 9 idiomas** (`README.md` en inglés + `README.<idioma>.md`) con barra de idiomas.
- **Compilación reproducible en Docker** del APK (`docker/android-builder.Dockerfile` +
  `execution/build_apk_docker.ps1`), mismo toolchain que el CI (JDK 17 + SDK 34).
- **Gradle wrapper 8.9** en el cliente; el CI y las builds locales usan `./gradlew`.
### Changed
- El servidor envía en `MSG_MONITORS` también `width`, `height` y `primary`; el teléfono rotula
  los monitores en **su** idioma (compatible con el protocolo v2). El motivo de PIN fallido se
  envía como código (`wrong_pin`) y el cliente lo traduce.
### Fixed
- **Tema oscuro completo en el servidor:** el fondo exterior de la ventana era blanco (el estilo
  implícito de `Window` no se aplica a `MainWindow`), lo que hacía ver el título "lavado". Además,
  barra de desplazamiento y tooltips oscuros, y diálogos propios oscuros en lugar de `MessageBox`.

## [0.2.1] - 2026-06-28
### Fixed
- **Cursor visible en los monitores virtuales.** GDI (`CopyFromScreen`) no captura el cursor
  (es overlay de hardware), por lo que en un monitor virtual no se veía el puntero. Ahora el
  servidor **compone el cursor del sistema dentro de cada frame** (`GetCursorInfo` + `DrawIconEx`)
  cuando está sobre el monitor capturado, lo que facilita arrastrar ventanas en la pantalla remota.

## [0.2.0] - 2026-06-28
### Added
- **Multi-dispositivo con monitores distintos:** cada dispositivo emparejado elige **su propio
  monitor** y puede cambiarlo en vivo. El servidor envía la lista de monitores tras el PIN
  (`MSG_MONITORS`) y el cliente responde con el elegido (`MSG_SELECT_MONITOR`); el servidor crea
  un capturador por cliente. Verificado: 2 clientes simultáneos viendo monitores diferentes
  (uno 1600x900, otro 1080x1920). **Protocolo v2.**
- **Selector de monitor en la app Android** tras emparejar (diálogo con la lista del servidor).
### Changed
- **Encabezado del servidor más legible:** el título usa el color de acento y el subtítulo un
  gris más claro (antes se veía lavado/casi blanco).

## [0.1.7] - 2026-06-28
### Added
- **Botón "+ Monitor virtual"** en el servidor: descarga el paquete oficial del *Virtual
  Display Driver* (open-source, VirtualDrivers) y lanza su instalador con UAC, para habilitar
  el **modo extendido** sin pasos manuales. Si falla, abre la página oficial como respaldo.
- **Botón "↻ Actualizar lista"**: re-lee los monitores sin reiniciar (para que el monitor
  virtual recién instalado aparezca en el desplegable).

## [0.1.6] - 2026-06-28
### Fixed
- **Tema oscuro completo:** el desplegable de monitor se veía casi blanco (popup e items con
  estilo claro del sistema). Ahora el `ComboBox` tiene plantilla oscura (caja, popup e items
  con resaltado azul). Además la **barra de título** del servidor es oscura
  (`DwmSetWindowAttribute`), eliminando las zonas claras de la ventana.

## [0.1.5] - 2026-06-28
### Fixed
- **El desplegable de monitor salía vacío** (no se podía elegir otra pantalla). Se enlazaba a
  una propiedad de un `struct` vía `DisplayMemberPath` y no mostraba texto. Ahora usa items de
  texto plano (índice del combo = índice del monitor). Verificado: lista los 3 monitores.
### Added
- **Mantener pantalla encendida en Android** mientras se comparte (`FLAG_KEEP_SCREEN_ON`):
  evita que el dispositivo se bloquee y se corte la conexión.

## [0.1.4] - 2026-06-28
### Added
- **Selector de monitor a compartir** en el servidor: elige cualquier monitor (incluido un
  monitor virtual de un driver IDD) para espejar o **extender**.
- **Guía de modo extendido** (`docs/MODO-EXTENDIDO.md`): integrar un driver de pantalla
  virtual open-source para usar el teléfono como monitor nuevo (no espejo).
### Changed
- **Menos lag:** el servidor reescala la captura (ancho máx. 1600) y baja FPS por defecto a 12;
  el cliente Android descarta cuadros atrasados y decodifica solo el más reciente en un hilo
  aparte (evita la acumulación de retraso).
### Fixed
- **Input multi-monitor:** el cursor se mapea usando los bounds reales del monitor (con offset),
  así el toque cae en el monitor correcto y no solo en el principal.

## [0.1.3] - 2026-06-28
### Fixed
- **Bug critico: pulsar "Iniciar" cerraba la app.** El estilo del boton asignaba un `Color`
  (`AccentDarkColor`) a la propiedad `Background` (que espera un `Brush`); al hacer hover/click
  WPF lanzaba `InvalidOperationException: "#FF2563EB" no es un valor valido para Background` y
  el proceso moria. Se anadio `AccentDarkBrush` y el trigger ahora usa el Brush. Verificado con
  UI Automation: hover + Iniciar funcionan y se muestra el PIN.
### Changed
- **APK con nombre versionado:** el CI ahora publica `OpenWirelessDisplay-<version>.apk`
  (antes siempre `app-debug.apk`), para diferenciar cada compilacion.

## [0.1.2] - 2026-06-28
### Fixed
- **Bug critico: la GUI del servidor no abria (crash al inicio).** El `StartupUri` se
  resolvia relativo a la carpeta de `App.xaml` (`App/`), generando `App/App/MainWindow.xaml`
  y lanzando `IOException: No se encuentra el recurso 'app/app/mainwindow.xaml'`. Corregido a
  `StartupUri="MainWindow.xaml"`. Verificado: la ventana ahora abre correctamente.

## [0.1.1] - 2026-06-28
### Fixed
- **Bug critico de descubrimiento:** el servidor anunciaba por mDNS una IP de un
  adaptador virtual (WSL/Hyper-V, ej. `172.23.128.1`) inalcanzable por el telefono.
  Ahora selecciona la IP de salida real de la LAN (truco UDP) y descarta interfaces
  sin gateway (virtuales/Bluetooth/APIPA).
### Added
- **Reglas de Firewall en el instalador** (programa + TCP 7345 + mDNS UDP 5353), para
  que Windows no bloquee el trafico entrante del telefono.
- **Conexion manual por IP** en la app Android, como alternativa si el descubrimiento
  automatico falla en la red.

## [0.1.0] - 2026-06-28
### Added
- Estructura monorepo (server-windows + client-android) bajo licencia MIT.
- **Servidor Windows (.NET 8 / WPF, tema oscuro):** captura de pantalla,
  emparejamiento por **PIN**, descubrimiento automatico via **mDNS/DNS-SD**,
  servidor de streaming TCP (MJPEG) y canal de control de input.
- **Cliente Android (Kotlin, tema oscuro Material 3):** autodescubrimiento con
  `NsdManager`, pantalla de emparejamiento por PIN, render en `SurfaceView` y
  reenvio de eventos tactiles normalizados.
- **Gestion de versiones:** `version.json` + `execution/bump_version.py` (SemVer)
  con propagacion automatica y actualizacion de este CHANGELOG.
- **CI/CD:** workflows de GitHub Actions que compilan el **MSI** (WiX) y el **APK**.
- Scaffold del **driver IDD nativo (C++/IddCx)** para el "modo monitor extendido"
  (fase futura: requiere Visual Studio + WDK + firma).
