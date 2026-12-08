#!/usr/bin/env python3
"""
Genera la seccion "Arquitectura" (diagramas Mermaid + tabla del protocolo) de los 9 README.

  python execution/gen_readme_architecture.py

Una sola plantilla (TEMPLATE) + una tabla de traducciones (T). La seccion queda entre los marcadores
<!-- ARCH:START --> y <!-- ARCH:END -->; si aun no existen, sustituye la seccion "## <titulo>" actual.
Idempotente: ejecutarlo varias veces produce el mismo resultado.
"""
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = {"en": "README.md", "es": "README.es.md", "pt": "README.pt.md", "fr": "README.fr.md",
         "de": "README.de.md", "ru": "README.ru.md", "zh": "README.zh-CN.md", "ja": "README.ja.md",
         "ko": "README.ko.md"}
START, END = "<!-- ARCH:START -->", "<!-- ARCH:END -->"

TEMPLATE = """{start}
## {arch_h}

{arch_intro}

### {comp_h}

```mermaid
flowchart LR
  subgraph PC["{pc}"]
    UI["{ui}"]
    SS["StreamServer"]
    PM["PinManager"]
    SC["ScreenCapturer"]
    II["InputInjector"]
    MD["MdnsResponder"]
    VDD["{vdd}"]
  end
  subgraph PH["{phone}"]
    DM["DiscoveryManager"]
    VC["VideoClient"]
    DA["DisplayActivity"]
  end
  UI --> SS
  SS --> PM
  SS --> SC
  SS --> II
  VDD -. "{vdd_creates}" .-> SC
  MD -- "{mdns}" --> DM
  DM --> VC
  SS -- "{frames}" --> VC
  VC --> DA
  DA -- "{touch}" --> VC
  VC -- "{input}" --> SS
```

### {seq_h}

```mermaid
sequenceDiagram
  autonumber
  participant U as {user}
  participant S as {server}
  participant A as {app}
  U->>S: {start_btn}
  S-->>A: {mdns_announce}
  U->>A: {pick_server}
  A->>S: HELLO
  S-->>A: HELLO_ACK
  A->>S: PIN
  alt {pin_ok}
    S-->>A: PIN_OK
    S-->>A: MONITORS
    A->>U: {show_picker}
    U->>A: {choose}
    A->>S: SELECT_MONITOR
    loop {each_frame}
      S-->>A: FRAME
      A->>S: INPUT
    end
  else {pin_bad}
    S-->>A: PIN_FAIL
  end
```

### {pipe_h}

```mermaid
flowchart LR
  A["{cap}"] --> B["{cursor}"] --> C["{scale}"] --> D["{jpeg}"] --> E["{send}"]
  E --> F["{slot}"] --> G["{decode}"] --> H["{draw}"]
  F -. "{drop}" .-> F
```

{pipe_note}

### {ext_h}

```mermaid
flowchart TD
  E1["{e1}"] --> E2["{e2}"] --> E3["{e3}"] --> E4["{e4}"] --> E5["{e5}"] --> E6["{e6}"]
```

### {proto_h}

{proto_intro}

| {col_code} | {col_dir} | {col_meaning} |
|---|---|---|
| `0x01 HELLO` | 📱 → 🖥️ | {m_hello} |
| `0x81 HELLO_ACK` | 🖥️ → 📱 | {m_hello_ack} |
| `0x02 PIN` | 📱 → 🖥️ | {m_pin} |
| `0x82 PIN_OK` | 🖥️ → 📱 | {m_pin_ok} |
| `0x83 PIN_FAIL` | 🖥️ → 📱 | {m_pin_fail} |
| `0x84 MONITORS` | 🖥️ → 📱 | {m_monitors} |
| `0x03 SELECT_MONITOR` | 📱 → 🖥️ | {m_select} |
| `0x90 FRAME` | 🖥️ → 📱 | {m_frame} |
| `0x10 INPUT` | 📱 → 🖥️ | {m_input} |
| `0x7F BYE` | 📱 → 🖥️ | {m_bye} |
| `0xFE ERROR` | 🖥️ → 📱 | {m_error} |

{proto_code}
{end}"""

COMMON = {"mdns": "mDNS _openwdisplay._tcp"}

T: dict[str, dict[str, str]] = {
 "en": dict(
  arch_h="Architecture",
  arch_intro="How the two apps work together. GitHub draws the diagrams: use their controls to zoom in, pan or open them full screen.",
  comp_h="Components", seq_h="Pairing and streaming flow", pipe_h="Frame pipeline (low latency)",
  pipe_note="The phone keeps only the newest frame: if decoding falls behind, older frames are dropped instead of piling up as delay.",
  ext_h="Extended mode", proto_h="Protocol messages (v2)",
  proto_intro="Every message is `[1 byte type][4-byte big-endian length][payload]` over a single TCP connection (port 7345).",
  col_code="Code", col_dir="Direction", col_meaning="Meaning",
  proto_code="Source: [`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).",
  pc="Windows PC · server (.NET 8 / WPF)", phone="Android phone · app (Kotlin)", ui="Window: PIN, monitor, language",
  vdd="Virtual Display Driver (optional)", vdd_creates="creates a virtual monitor",
  frames="TCP 7345 · JPEG frames", input="TCP 7345 · touch input", touch="touches",
  user="User", server="PC server", app="Android app", start_btn="Start (shows the PIN)",
  mdns_announce="mDNS announcement (or manual IP)", pick_server="Picks the PC and types the PIN",
  pin_ok="Correct PIN", show_picker="Monitor picker", choose="Chooses a monitor", each_frame="Every frame (~12 fps)",
  pin_bad="Wrong PIN (5 attempts max)",
  cap="Capture monitor (GDI)", cursor="Draw cursor", scale="Downscale ≤ 1600 px", jpeg="JPEG encode",
  send="Send over TCP", slot="Keep only the newest frame", decode="Decode JPEG", draw="Draw on SurfaceView",
  drop="drops late frames",
  e1="Press + Virtual monitor", e2="Downloads the official VDD and opens its installer (UAC)", e3="Install Driver",
  e4="Display settings → Extend", e5="↻ Refresh list → pick the virtual monitor", e6="Start → the phone shows a new desktop",
  m_hello="App introduces itself", m_hello_ack="Server asks for the PIN", m_pin="6-digit PIN",
  m_pin_ok="Paired (+ resolution, fps)", m_pin_fail="Wrong PIN (+ attempts left)", m_monitors="List of monitors",
  m_select="Chosen monitor (can change live)", m_frame="Frame: width, height, JPEG",
  m_input="Touch: action + x, y (0..1)", m_bye="Disconnect", m_error="Error"),
 "es": dict(
  arch_h="Arquitectura",
  arch_intro="Cómo trabajan juntas las dos apps. GitHub dibuja los diagramas: usa sus controles para acercar, desplazarte o verlos a pantalla completa.",
  comp_h="Componentes", seq_h="Flujo de emparejamiento y transmisión", pipe_h="Canal de cuadros (baja latencia)",
  pipe_note="El teléfono conserva solo el cuadro más reciente: si la decodificación se atrasa, los cuadros viejos se descartan en lugar de acumularse como retraso.",
  ext_h="Modo extendido", proto_h="Mensajes del protocolo (v2)",
  proto_intro="Cada mensaje es `[1 byte tipo][4 bytes longitud big-endian][datos]` sobre una única conexión TCP (puerto 7345).",
  col_code="Código", col_dir="Dirección", col_meaning="Significado",
  proto_code="Código fuente: [`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).",
  pc="PC Windows · servidor (.NET 8 / WPF)", phone="Teléfono Android · app (Kotlin)", ui="Ventana: PIN, monitor, idioma",
  vdd="Virtual Display Driver (opcional)", vdd_creates="crea un monitor virtual",
  frames="TCP 7345 · cuadros JPEG", input="TCP 7345 · toques", touch="toques",
  user="Usuario", server="Servidor PC", app="App Android", start_btn="Iniciar (muestra el PIN)",
  mdns_announce="Anuncio mDNS (o IP manual)", pick_server="Elige el PC y escribe el PIN",
  pin_ok="PIN correcto", show_picker="Selector de monitor", choose="Elige un monitor", each_frame="Cada cuadro (~12 fps)",
  pin_bad="PIN incorrecto (máx. 5 intentos)",
  cap="Capturar monitor (GDI)", cursor="Dibujar cursor", scale="Reescalar ≤ 1600 px", jpeg="Codificar JPEG",
  send="Enviar por TCP", slot="Guardar solo el último cuadro", decode="Decodificar JPEG", draw="Pintar en SurfaceView",
  drop="descarta cuadros atrasados",
  e1="Pulsar + Monitor virtual", e2="Descarga el VDD oficial y abre su instalador (UAC)", e3="Install Driver",
  e4="Configuración de pantalla → Extender", e5="↻ Actualizar lista → elegir el monitor virtual",
  e6="Iniciar → el teléfono muestra un escritorio nuevo",
  m_hello="La app se presenta", m_hello_ack="El servidor pide el PIN", m_pin="PIN de 6 dígitos",
  m_pin_ok="Emparejado (+ resolución, fps)", m_pin_fail="PIN incorrecto (+ intentos restantes)",
  m_monitors="Lista de monitores", m_select="Monitor elegido (cambiable en vivo)",
  m_frame="Cuadro: ancho, alto, JPEG", m_input="Toque: acción + x, y (0..1)", m_bye="Desconexión", m_error="Error"),
 "pt": dict(
  arch_h="Arquitetura",
  arch_intro="Como os dois apps funcionam juntos. O GitHub desenha os diagramas: use os controles para ampliar, mover ou abrir em tela cheia.",
  comp_h="Componentes", seq_h="Fluxo de pareamento e transmissão", pipe_h="Pipeline de quadros (baixa latência)",
  pipe_note="O celular guarda só o quadro mais recente: se a decodificação atrasar, os quadros antigos são descartados em vez de se acumularem como atraso.",
  ext_h="Modo estendido", proto_h="Mensagens do protocolo (v2)",
  proto_intro="Cada mensagem é `[1 byte tipo][4 bytes tamanho big-endian][dados]` em uma única conexão TCP (porta 7345).",
  col_code="Código", col_dir="Direção", col_meaning="Significado",
  proto_code="Código-fonte: [`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).",
  pc="PC Windows · servidor (.NET 8 / WPF)", phone="Celular Android · app (Kotlin)", ui="Janela: PIN, monitor, idioma",
  vdd="Virtual Display Driver (opcional)", vdd_creates="cria um monitor virtual",
  frames="TCP 7345 · quadros JPEG", input="TCP 7345 · toques", touch="toques",
  user="Usuário", server="Servidor PC", app="App Android", start_btn="Iniciar (mostra o PIN)",
  mdns_announce="Anúncio mDNS (ou IP manual)", pick_server="Escolhe o PC e digita o PIN",
  pin_ok="PIN correto", show_picker="Seletor de monitor", choose="Escolhe um monitor", each_frame="Cada quadro (~12 fps)",
  pin_bad="PIN incorreto (máx. 5 tentativas)",
  cap="Capturar monitor (GDI)", cursor="Desenhar cursor", scale="Redimensionar ≤ 1600 px", jpeg="Codificar JPEG",
  send="Enviar por TCP", slot="Manter só o quadro mais recente", decode="Decodificar JPEG", draw="Desenhar no SurfaceView",
  drop="descarta quadros atrasados",
  e1="Clicar em + Monitor virtual", e2="Baixa o VDD oficial e abre o instalador (UAC)", e3="Install Driver",
  e4="Configurações de vídeo → Estender", e5="↻ Atualizar lista → escolher o monitor virtual",
  e6="Iniciar → o celular mostra uma nova área de trabalho",
  m_hello="O app se apresenta", m_hello_ack="O servidor pede o PIN", m_pin="PIN de 6 dígitos",
  m_pin_ok="Pareado (+ resolução, fps)", m_pin_fail="PIN incorreto (+ tentativas restantes)",
  m_monitors="Lista de monitores", m_select="Monitor escolhido (troca ao vivo)",
  m_frame="Quadro: largura, altura, JPEG", m_input="Toque: ação + x, y (0..1)", m_bye="Desconexão", m_error="Erro"),
 "fr": dict(
  arch_h="Architecture",
  arch_intro="Comment les deux applications fonctionnent ensemble. GitHub affiche les diagrammes : utilisez leurs commandes pour zoomer, vous déplacer ou les ouvrir en plein écran.",
  comp_h="Composants", seq_h="Appairage et diffusion", pipe_h="Chaîne d'images (faible latence)",
  pipe_note="Le téléphone ne garde que l'image la plus récente : si le décodage prend du retard, les anciennes images sont abandonnées au lieu de s'accumuler en latence.",
  ext_h="Mode étendu", proto_h="Messages du protocole (v2)",
  proto_intro="Chaque message est `[1 octet type][4 octets longueur big-endian][données]` sur une seule connexion TCP (port 7345).",
  col_code="Code", col_dir="Sens", col_meaning="Signification",
  proto_code="Code source : [`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).",
  pc="PC Windows · serveur (.NET 8 / WPF)", phone="Téléphone Android · application (Kotlin)", ui="Fenêtre : PIN, écran, langue",
  vdd="Virtual Display Driver (facultatif)", vdd_creates="crée un écran virtuel",
  frames="TCP 7345 · images JPEG", input="TCP 7345 · toucher", touch="toucher",
  user="Utilisateur", server="Serveur PC", app="Application Android", start_btn="Démarrer (affiche le PIN)",
  mdns_announce="Annonce mDNS (ou IP manuelle)", pick_server="Choisit le PC et saisit le PIN",
  pin_ok="PIN correct", show_picker="Choix de l'écran", choose="Choisit un écran", each_frame="Chaque image (~12 i/s)",
  pin_bad="PIN incorrect (5 essais max.)",
  cap="Capturer l'écran (GDI)", cursor="Dessiner le curseur", scale="Réduire ≤ 1600 px", jpeg="Encoder en JPEG",
  send="Envoyer par TCP", slot="Garder la dernière image", decode="Décoder le JPEG", draw="Afficher dans SurfaceView",
  drop="abandonne les images en retard",
  e1="Cliquer sur + Écran virtuel", e2="Télécharge le VDD officiel et ouvre son installateur (UAC)", e3="Install Driver",
  e4="Paramètres d'affichage → Étendre", e5="↻ Actualiser la liste → choisir l'écran virtuel",
  e6="Démarrer → le téléphone affiche un nouveau bureau",
  m_hello="L'application se présente", m_hello_ack="Le serveur demande le PIN", m_pin="PIN à 6 chiffres",
  m_pin_ok="Appairé (+ résolution, i/s)", m_pin_fail="PIN incorrect (+ essais restants)", m_monitors="Liste des écrans",
  m_select="Écran choisi (modifiable en direct)", m_frame="Image : largeur, hauteur, JPEG",
  m_input="Toucher : action + x, y (0..1)", m_bye="Déconnexion", m_error="Erreur"),
 "de": dict(
  arch_h="Architektur",
  arch_intro="So arbeiten die beiden Apps zusammen. GitHub zeichnet die Diagramme – mit den Steuerelementen kannst du zoomen, verschieben oder sie im Vollbild öffnen.",
  comp_h="Komponenten", seq_h="Kopplung und Übertragung", pipe_h="Frame-Pipeline (geringe Latenz)",
  pipe_note="Das Handy behält nur den neuesten Frame: Hinkt die Dekodierung hinterher, werden alte Frames verworfen, statt sich als Verzögerung aufzustauen.",
  ext_h="Erweiterter Modus", proto_h="Protokollnachrichten (v2)",
  proto_intro="Jede Nachricht ist `[1 Byte Typ][4 Byte Länge, Big-Endian][Nutzdaten]` über eine einzige TCP-Verbindung (Port 7345).",
  col_code="Code", col_dir="Richtung", col_meaning="Bedeutung",
  proto_code="Quellcode: [`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).",
  pc="Windows-PC · Server (.NET 8 / WPF)", phone="Android-Handy · App (Kotlin)", ui="Fenster: PIN, Monitor, Sprache",
  vdd="Virtual Display Driver (optional)", vdd_creates="erzeugt einen virtuellen Monitor",
  frames="TCP 7345 · JPEG-Frames", input="TCP 7345 · Berührungen", touch="Berührungen",
  user="Nutzer", server="PC-Server", app="Android-App", start_btn="Starten (zeigt die PIN)",
  mdns_announce="mDNS-Ankündigung (oder manuelle IP)", pick_server="Wählt den PC und gibt die PIN ein",
  pin_ok="PIN korrekt", show_picker="Monitorauswahl", choose="Wählt einen Monitor", each_frame="Jeder Frame (~12 fps)",
  pin_bad="Falsche PIN (max. 5 Versuche)",
  cap="Monitor erfassen (GDI)", cursor="Mauszeiger zeichnen", scale="Verkleinern ≤ 1600 px", jpeg="JPEG kodieren",
  send="Per TCP senden", slot="Nur neuesten Frame behalten", decode="JPEG dekodieren", draw="In SurfaceView zeichnen",
  drop="verwirft verspätete Frames",
  e1="+ Virtueller Monitor klicken", e2="Lädt den offiziellen VDD und öffnet den Installer (UAC)", e3="Install Driver",
  e4="Anzeigeeinstellungen → Erweitern", e5="↻ Liste aktualisieren → virtuellen Monitor wählen",
  e6="Starten → das Handy zeigt einen neuen Desktop",
  m_hello="App stellt sich vor", m_hello_ack="Server fragt nach der PIN", m_pin="6-stellige PIN",
  m_pin_ok="Gekoppelt (+ Auflösung, fps)", m_pin_fail="Falsche PIN (+ verbleibende Versuche)",
  m_monitors="Liste der Monitore", m_select="Gewählter Monitor (live änderbar)", m_frame="Frame: Breite, Höhe, JPEG",
  m_input="Berührung: Aktion + x, y (0..1)", m_bye="Trennen", m_error="Fehler"),
 "ru": dict(
  arch_h="Архитектура",
  arch_intro="Как два приложения работают вместе. GitHub рисует диаграммы — с помощью их элементов управления можно масштабировать, перемещать и открывать их на весь экран.",
  comp_h="Компоненты", seq_h="Сопряжение и трансляция", pipe_h="Конвейер кадров (низкая задержка)",
  pipe_note="Телефон хранит только самый свежий кадр: если декодирование отстаёт, старые кадры отбрасываются, а не копятся в виде задержки.",
  ext_h="Режим расширения", proto_h="Сообщения протокола (v2)",
  proto_intro="Каждое сообщение — `[1 байт тип][4 байта длина, big-endian][данные]` в одном TCP-соединении (порт 7345).",
  col_code="Код", col_dir="Направление", col_meaning="Назначение",
  proto_code="Исходный код: [`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).",
  pc="ПК с Windows · сервер (.NET 8 / WPF)", phone="Телефон Android · приложение (Kotlin)", ui="Окно: PIN, монитор, язык",
  vdd="Virtual Display Driver (необязательно)", vdd_creates="создаёт виртуальный монитор",
  frames="TCP 7345 · кадры JPEG", input="TCP 7345 · касания", touch="касания",
  user="Пользователь", server="Сервер на ПК", app="Приложение Android", start_btn="Запустить (показывает PIN)",
  mdns_announce="Объявление mDNS (или IP вручную)", pick_server="Выбирает ПК и вводит PIN",
  pin_ok="PIN верный", show_picker="Выбор монитора", choose="Выбирает монитор", each_frame="Каждый кадр (~12 кадр/с)",
  pin_bad="Неверный PIN (до 5 попыток)",
  cap="Захват монитора (GDI)", cursor="Рисование курсора", scale="Уменьшение ≤ 1600 px", jpeg="Кодирование JPEG",
  send="Отправка по TCP", slot="Хранить только последний кадр", decode="Декодирование JPEG", draw="Вывод в SurfaceView",
  drop="отбрасывает запоздавшие кадры",
  e1="Нажать + Виртуальный монитор", e2="Загружает официальный VDD и открывает установщик (UAC)", e3="Install Driver",
  e4="Параметры дисплея → Расширить", e5="↻ Обновить список → выбрать виртуальный монитор",
  e6="Запустить → на телефоне новый рабочий стол",
  m_hello="Приложение представляется", m_hello_ack="Сервер запрашивает PIN", m_pin="6-значный PIN",
  m_pin_ok="Сопряжено (+ разрешение, кадр/с)", m_pin_fail="Неверный PIN (+ оставшиеся попытки)",
  m_monitors="Список мониторов", m_select="Выбранный монитор (меняется на лету)", m_frame="Кадр: ширина, высота, JPEG",
  m_input="Касание: действие + x, y (0..1)", m_bye="Отключение", m_error="Ошибка"),
 "zh": dict(
  arch_h="架构",
  arch_intro="两个应用如何协同工作。图表由 GitHub 绘制，可使用图表控件缩放、平移或全屏查看。",
  comp_h="组件", seq_h="配对与传输流程", pipe_h="帧处理流水线（低延迟）",
  pipe_note="手机只保留最新一帧：如果解码跟不上，旧帧会被丢弃，而不会累积成延迟。",
  ext_h="扩展模式", proto_h="协议消息（v2）",
  proto_intro="每条消息格式为 `[1 字节 类型][4 字节 大端 长度][数据]`，通过同一条 TCP 连接（端口 7345）传输。",
  col_code="代码", col_dir="方向", col_meaning="含义",
  proto_code="源代码：[`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt)。",
  pc="Windows 电脑 · 服务器（.NET 8 / WPF）", phone="Android 手机 · 应用（Kotlin）", ui="窗口：PIN、显示器、语言",
  vdd="Virtual Display Driver（可选）", vdd_creates="创建虚拟显示器",
  frames="TCP 7345 · JPEG 帧", input="TCP 7345 · 触摸", touch="触摸",
  user="用户", server="电脑服务器", app="Android 应用", start_btn="启动（显示 PIN）",
  mdns_announce="mDNS 广播（或手动 IP）", pick_server="选择电脑并输入 PIN",
  pin_ok="PIN 正确", show_picker="显示器选择", choose="选择一个显示器", each_frame="每一帧（约 12 fps）",
  pin_bad="PIN 错误（最多 5 次）",
  cap="捕获显示器（GDI）", cursor="绘制鼠标指针", scale="缩放至 ≤ 1600 px", jpeg="JPEG 编码",
  send="通过 TCP 发送", slot="只保留最新一帧", decode="JPEG 解码", draw="在 SurfaceView 上绘制",
  drop="丢弃过时帧",
  e1="点击 + 虚拟显示器", e2="下载官方 VDD 并打开安装程序（UAC）", e3="Install Driver",
  e4="显示设置 → 扩展", e5="↻ 刷新列表 → 选择虚拟显示器", e6="启动 → 手机显示新的桌面",
  m_hello="应用自我介绍", m_hello_ack="服务器请求 PIN", m_pin="6 位 PIN", m_pin_ok="已配对（+ 分辨率、fps）",
  m_pin_fail="PIN 错误（+ 剩余次数）", m_monitors="显示器列表", m_select="所选显示器（可实时切换）",
  m_frame="帧：宽、高、JPEG", m_input="触摸：动作 + x, y（0..1）", m_bye="断开连接", m_error="错误"),
 "ja": dict(
  arch_h="アーキテクチャ",
  arch_intro="2 つのアプリがどのように連携するかを示します。図は GitHub が描画し、各図のコントロールで拡大・移動・全画面表示ができます。",
  comp_h="コンポーネント", seq_h="ペアリングと配信の流れ", pipe_h="フレーム処理パイプライン（低遅延）",
  pipe_note="スマートフォンは最新のフレームだけを保持します。デコードが遅れた場合、古いフレームは遅延として溜まらずに破棄されます。",
  ext_h="拡張モード", proto_h="プロトコル メッセージ（v2）",
  proto_intro="各メッセージは `[1 バイト 種別][4 バイト 長さ（ビッグエンディアン）][データ]` の形式で、1 本の TCP 接続（ポート 7345）でやり取りされます。",
  col_code="コード", col_dir="方向", col_meaning="意味",
  proto_code="ソースコード：[`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt)。",
  pc="Windows PC · サーバー（.NET 8 / WPF）", phone="Android スマートフォン · アプリ（Kotlin）", ui="ウィンドウ：PIN・モニター・言語",
  vdd="Virtual Display Driver（任意）", vdd_creates="仮想モニターを作成",
  frames="TCP 7345 · JPEG フレーム", input="TCP 7345 · タッチ", touch="タッチ",
  user="ユーザー", server="PC サーバー", app="Android アプリ", start_btn="開始（PIN を表示）",
  mdns_announce="mDNS 告知（または手動 IP）", pick_server="PC を選び PIN を入力",
  pin_ok="PIN が正しい", show_picker="モニター選択", choose="モニターを選ぶ", each_frame="毎フレーム（約 12 fps）",
  pin_bad="PIN が違う（最大 5 回）",
  cap="モニターをキャプチャ（GDI）", cursor="カーソルを描画", scale="≤ 1600 px に縮小", jpeg="JPEG エンコード",
  send="TCP で送信", slot="最新フレームのみ保持", decode="JPEG デコード", draw="SurfaceView に描画",
  drop="遅れたフレームを破棄",
  e1="+ 仮想モニターを押す", e2="公式 VDD をダウンロードしてインストーラーを開く（UAC）", e3="Install Driver",
  e4="ディスプレイの設定 → 拡張", e5="↻ 一覧を更新 → 仮想モニターを選択", e6="開始 → スマートフォンに新しいデスクトップ",
  m_hello="アプリが名乗る", m_hello_ack="サーバーが PIN を要求", m_pin="6 桁の PIN", m_pin_ok="ペアリング完了（+ 解像度・fps）",
  m_pin_fail="PIN が違う（+ 残り回数）", m_monitors="モニター一覧", m_select="選んだモニター（ライブで変更可）",
  m_frame="フレーム：幅・高さ・JPEG", m_input="タッチ：操作 + x, y（0..1）", m_bye="切断", m_error="エラー"),
 "ko": dict(
  arch_h="아키텍처",
  arch_intro="두 앱이 함께 동작하는 방식입니다. 다이어그램은 GitHub가 그리며, 각 다이어그램의 컨트롤로 확대, 이동, 전체 화면 보기를 할 수 있습니다.",
  comp_h="구성 요소", seq_h="페어링 및 전송 흐름", pipe_h="프레임 파이프라인(낮은 지연 시간)",
  pipe_note="휴대폰은 가장 최신 프레임만 보관합니다. 디코딩이 늦어지면 오래된 프레임은 지연으로 쌓이지 않고 버려집니다.",
  ext_h="확장 모드", proto_h="프로토콜 메시지(v2)",
  proto_intro="모든 메시지는 하나의 TCP 연결(포트 7345)에서 `[1바이트 유형][4바이트 길이, 빅 엔디언][데이터]` 형식으로 전송됩니다.",
  col_code="코드", col_dir="방향", col_meaning="의미",
  proto_code="소스 코드: [`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).",
  pc="Windows PC · 서버(.NET 8 / WPF)", phone="Android 휴대폰 · 앱(Kotlin)", ui="창: PIN, 모니터, 언어",
  vdd="Virtual Display Driver(선택)", vdd_creates="가상 모니터 생성",
  frames="TCP 7345 · JPEG 프레임", input="TCP 7345 · 터치", touch="터치",
  user="사용자", server="PC 서버", app="Android 앱", start_btn="시작(PIN 표시)",
  mdns_announce="mDNS 알림(또는 수동 IP)", pick_server="PC 선택 후 PIN 입력",
  pin_ok="PIN 일치", show_picker="모니터 선택 창", choose="모니터 선택", each_frame="매 프레임(약 12fps)",
  pin_bad="PIN 불일치(최대 5회)",
  cap="모니터 캡처(GDI)", cursor="커서 그리기", scale="≤ 1600px로 축소", jpeg="JPEG 인코딩",
  send="TCP로 전송", slot="최신 프레임만 보관", decode="JPEG 디코딩", draw="SurfaceView에 그리기",
  drop="늦은 프레임 버림",
  e1="+ 가상 모니터 누르기", e2="공식 VDD를 내려받아 설치 프로그램 실행(UAC)", e3="Install Driver",
  e4="디스플레이 설정 → 확장", e5="↻ 목록 새로 고침 → 가상 모니터 선택", e6="시작 → 휴대폰에 새 바탕 화면 표시",
  m_hello="앱이 자신을 소개", m_hello_ack="서버가 PIN 요청", m_pin="6자리 PIN", m_pin_ok="페어링됨(+ 해상도, fps)",
  m_pin_fail="PIN 불일치(+ 남은 횟수)", m_monitors="모니터 목록", m_select="선택한 모니터(실시간 변경 가능)",
  m_frame="프레임: 너비, 높이, JPEG", m_input="터치: 동작 + x, y(0..1)", m_bye="연결 해제", m_error="오류"),
}

FORBIDDEN = ['"', ";", "#"]  # rompen etiquetas Mermaid (comillas, separador, entidades)


def section(lang: str) -> str:
    vals = {**COMMON, **T[lang], "start": START, "end": END}
    for k, v in vals.items():
        if k in ("arch_intro", "pipe_note", "proto_intro", "proto_code", "start", "end"):
            continue
        bad = [c for c in FORBIDDEN if c in v]
        if bad:
            raise SystemExit(f"[{lang}] '{k}' contiene caracteres no validos para Mermaid: {bad}")
    return TEMPLATE.format(**vals)


def main() -> int:
    import sys
    sys.stdout.reconfigure(encoding="utf-8")  # consola de Windows (cp1252)
    keys = set(T["en"])
    for lang, d in T.items():
        if set(d) != keys:
            raise SystemExit(f"[{lang}] claves distintas: {sorted(keys ^ set(d))}")
    for lang, name in FILES.items():
        p = ROOT / name
        text = p.read_text(encoding="utf-8")
        new = section(lang)
        if START in text and END in text:
            text = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: new, text, flags=re.S)
        else:
            head = f"## {T[lang]['arch_h']}\n"
            i = text.index(head)
            j = text.find("\n## ", i + len(head))
            text = text[:i] + new + "\n" + text[j:]
        p.write_text(text, encoding="utf-8")
        print(f"  {name}: seccion '{T[lang]['arch_h']}' generada (4 diagramas + tabla)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
