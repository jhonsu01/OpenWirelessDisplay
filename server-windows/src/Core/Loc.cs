using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;

namespace OpenWirelessDisplay.Core;

/// <summary>
/// Localizacion del servidor (9 idiomas). Orden fijo de columnas:
/// en, es, pt, fr, de, ru, zh (simplificado), ja, ko.
/// Prioridad del idioma: variable OWD_LANG &gt; eleccion guardada &gt; idioma de Windows &gt; ingles.
/// </summary>
public static class Loc
{
    public static readonly string[] Codes = { "en", "es", "pt", "fr", "de", "ru", "zh", "ja", "ko" };
    public static readonly string[] NativeNames =
        { "English", "Español", "Português", "Français", "Deutsch", "Русский", "简体中文", "日本語", "한국어" };

    private static volatile int _idx;

    /// <summary>Se dispara cuando el usuario cambia de idioma.</summary>
    public static event Action? Changed;

    public static string Current => Codes[_idx];
    public static int CurrentIndex => _idx;

    static Loc()
    {
        string? requested = Environment.GetEnvironmentVariable("OWD_LANG");
        if (string.IsNullOrWhiteSpace(requested)) requested = LoadSaved();
        if (string.IsNullOrWhiteSpace(requested)) requested = CultureInfo.CurrentUICulture.TwoLetterISOLanguageName;
        _idx = IndexOf(requested);
    }

    public static int IndexOf(string? code)
    {
        if (string.IsNullOrWhiteSpace(code)) return 0;
        string c = code.Trim().ToLowerInvariant();
        if (c.Length > 2) c = c[..2];
        int i = Array.IndexOf(Codes, c);
        return i < 0 ? 0 : i;
    }

    public static void Set(string code)
    {
        _idx = IndexOf(code);
        Save(Codes[_idx]);
        Changed?.Invoke();
    }

    /// <summary>Texto traducido; los argumentos se insertan con string.Format ({0}, {1}...).</summary>
    public static string T(string key, params object[] args)
    {
        if (!S.TryGetValue(key, out var row)) return key;
        string fmt = row[_idx];
        return args.Length == 0 ? fmt : string.Format(CultureInfo.InvariantCulture, fmt, args);
    }

    private static string SettingsFile =>
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
            "OpenWirelessDisplay", "lang.txt");

    private static string? LoadSaved()
    {
        try { return File.Exists(SettingsFile) ? File.ReadAllText(SettingsFile).Trim() : null; }
        catch { return null; }
    }

    private static void Save(string code)
    {
        try
        {
            Directory.CreateDirectory(Path.GetDirectoryName(SettingsFile)!);
            File.WriteAllText(SettingsFile, code);
        }
        catch { /* sin permisos: el idioma solo dura la sesion */ }
    }

    // ----------------------------------------------------------------------------------------
    //                       en, es, pt, fr, de, ru, zh, ja, ko
    // ----------------------------------------------------------------------------------------
    private static readonly Dictionary<string, string[]> S = new()
    {
        ["app.title"] = new[] {
            "OpenWirelessDisplay - Server", "OpenWirelessDisplay - Servidor", "OpenWirelessDisplay - Servidor",
            "OpenWirelessDisplay - Serveur", "OpenWirelessDisplay - Server", "OpenWirelessDisplay - Сервер",
            "OpenWirelessDisplay - 服务器", "OpenWirelessDisplay - サーバー", "OpenWirelessDisplay - 서버" },
        ["app.subtitle"] = new[] {
            "Wireless secondary monitor - Windows server", "Monitor secundario inalámbrico - Servidor Windows",
            "Monitor secundário sem fio - Servidor Windows", "Écran secondaire sans fil - Serveur Windows",
            "Kabelloser Zweitmonitor - Windows-Server", "Беспроводной дополнительный монитор - сервер Windows",
            "无线副显示器 - Windows 服务器", "ワイヤレス セカンドモニター - Windows サーバー", "무선 보조 모니터 - Windows 서버" },
        ["lang.tooltip"] = new[] {
            "Language", "Idioma", "Idioma", "Langue", "Sprache", "Язык", "语言", "言語", "언어" },
        ["pin.header"] = new[] {
            "PAIRING PIN", "PIN DE EMPAREJAMIENTO", "PIN DE PAREAMENTO", "CODE PIN D'APPAIRAGE", "KOPPLUNGS-PIN",
            "PIN-КОД СОПРЯЖЕНИЯ", "配对 PIN 码", "ペアリング PIN", "페어링 PIN" },
        ["pin.hint"] = new[] {
            "Enter this PIN in the Android app to pair.", "Introduce este PIN en la app Android para emparejar.",
            "Digite este PIN no app Android para parear.",
            "Saisissez ce code PIN dans l'application Android pour l'appairer.",
            "Gib diese PIN in der Android-App ein, um zu koppeln.",
            "Введите этот PIN-код в приложении Android для сопряжения.", "在 Android 应用中输入此 PIN 码进行配对。",
            "Android アプリにこの PIN を入力してペアリングします。", "페어링하려면 Android 앱에 이 PIN을 입력하세요." },
        ["status.header"] = new[] {
            "SERVER STATUS", "ESTADO DEL SERVIDOR", "STATUS DO SERVIDOR", "ÉTAT DU SERVEUR", "SERVERSTATUS",
            "СОСТОЯНИЕ СЕРВЕРА", "服务器状态", "サーバーの状態", "서버 상태" },
        ["status.stopped"] = new[] {
            "Stopped", "Detenido", "Parado", "Arrêté", "Gestoppt", "Остановлен", "已停止", "停止中", "중지됨" },
        ["status.running"] = new[] {
            "Running", "Activo", "Ativo", "Actif", "Aktiv", "Работает", "运行中", "実行中", "실행 중" },
        ["info.format"] = new[] {
            "IP: {0}    Port: {1}    Clients: {2}", "IP: {0}    Puerto: {1}    Clientes: {2}",
            "IP: {0}    Porta: {1}    Clientes: {2}", "IP : {0}    Port : {1}    Clients : {2}",
            "IP: {0}    Port: {1}    Clients: {2}", "IP: {0}    Порт: {1}    Клиенты: {2}",
            "IP：{0}    端口：{1}    客户端：{2}", "IP: {0}    ポート: {1}    クライアント: {2}",
            "IP: {0}    포트: {1}    클라이언트: {2}" },
        ["monitor.header"] = new[] {
            "MONITOR TO SHARE", "MONITOR A COMPARTIR", "MONITOR A COMPARTILHAR", "ÉCRAN À PARTAGER",
            "ZU TEILENDER MONITOR", "МОНИТОР ДЛЯ ТРАНСЛЯЦИИ", "要共享的显示器", "共有するモニター", "공유할 모니터" },
        ["btn.refresh"] = new[] {
            "↻ Refresh list", "↻ Actualizar lista", "↻ Atualizar lista", "↻ Actualiser la liste",
            "↻ Liste aktualisieren", "↻ Обновить список", "↻ 刷新列表", "↻ 一覧を更新", "↻ 목록 새로 고침" },
        ["btn.virtual"] = new[] {
            "+ Virtual monitor", "+ Monitor virtual", "+ Monitor virtual", "+ Écran virtuel", "+ Virtueller Monitor",
            "+ Виртуальный монитор", "+ 虚拟显示器", "+ 仮想モニター", "+ 가상 모니터" },
        ["btn.start"] = new[] {
            "Start", "Iniciar", "Iniciar", "Démarrer", "Starten", "Запустить", "启动", "開始", "시작" },
        ["btn.stop"] = new[] {
            "Stop", "Detener", "Parar", "Arrêter", "Stoppen", "Остановить", "停止", "停止", "중지" },
        ["log.header"] = new[] {
            "LOG", "REGISTRO", "REGISTRO", "JOURNAL", "PROTOKOLL", "ЖУРНАЛ", "日志", "ログ", "로그" },
        ["monitor.label"] = new[] {
            "Monitor {0} — {1}x{2}", "Monitor {0} — {1}x{2}", "Monitor {0} — {1}x{2}", "Écran {0} — {1}x{2}",
            "Monitor {0} — {1}x{2}", "Монитор {0} — {1}x{2}", "显示器 {0} — {1}x{2}", "モニター {0} — {1}x{2}",
            "모니터 {0} — {1}x{2}" },
        ["monitor.primary"] = new[] {
            " (Primary)", " (Principal)", " (Principal)", " (Principal)", " (Haupt)", " (основной)",
            "（主显示器）", "（メイン）", " (주 모니터)" },
        ["log.monitors_refreshed"] = new[] {
            "Monitor list refreshed.", "Lista de monitores actualizada.", "Lista de monitores atualizada.",
            "Liste des écrans actualisée.", "Monitorliste aktualisiert.", "Список мониторов обновлён.",
            "显示器列表已刷新。", "モニター一覧を更新しました。", "모니터 목록을 새로 고쳤습니다." },
        ["dlg.virtual.title"] = new[] {
            "Install virtual monitor", "Instalar monitor virtual", "Instalar monitor virtual",
            "Installer un écran virtuel", "Virtuellen Monitor installieren", "Установить виртуальный монитор",
            "安装虚拟显示器", "仮想モニターをインストール", "가상 모니터 설치" },
        ["dlg.virtual.body"] = new[] {
            "The open-source virtual display driver (Virtual Display Driver) will be downloaded and installed. Windows will ask for permission (UAC). Once installed, set it to 'Extend' in Display settings and press 'Refresh list'.\n\nContinue?",
            "Se descargará e instalará el driver de pantalla virtual open source (Virtual Display Driver). Windows pedirá permiso (UAC). Tras instalarlo, ponlo en 'Extender' (Configuración de pantalla) y pulsa 'Actualizar lista'.\n\n¿Continuar?",
            "O driver de tela virtual open source (Virtual Display Driver) será baixado e instalado. O Windows pedirá permissão (UAC). Depois de instalá-lo, defina-o como 'Estender' (Configurações de vídeo) e clique em 'Atualizar lista'.\n\nContinuar?",
            "Le pilote d'écran virtuel open source (Virtual Display Driver) va être téléchargé et installé. Windows demandera une autorisation (UAC). Une fois installé, réglez-le sur « Étendre » dans les Paramètres d'affichage et cliquez sur « Actualiser la liste ».\n\nContinuer ?",
            "Der Open-Source-Treiber für virtuelle Bildschirme (Virtual Display Driver) wird heruntergeladen und installiert. Windows fragt nach einer Berechtigung (UAC). Stelle ihn danach in den Anzeigeeinstellungen auf „Erweitern“ und klicke auf „Liste aktualisieren“.\n\nFortfahren?",
            "Будет загружен и установлен драйвер виртуального дисплея с открытым исходным кодом (Virtual Display Driver). Windows запросит разрешение (UAC). После установки выберите для него режим «Расширить» в параметрах дисплея и нажмите «Обновить список».\n\nПродолжить?",
            "将下载并安装开源虚拟显示驱动（Virtual Display Driver）。Windows 会请求权限（UAC）。安装后，请在“显示设置”中将其设为“扩展”，然后点击“刷新列表”。\n\n是否继续？",
            "オープンソースの仮想ディスプレイ ドライバー（Virtual Display Driver）をダウンロードしてインストールします。Windows が許可（UAC）を求めます。インストール後、「ディスプレイの設定」で「拡張」に設定し、「一覧を更新」を押してください。\n\n続行しますか？",
            "오픈 소스 가상 디스플레이 드라이버(Virtual Display Driver)를 다운로드하여 설치합니다. Windows에서 권한(UAC)을 요청합니다. 설치 후 디스플레이 설정에서 '확장'으로 설정하고 '목록 새로 고침'을 누르세요.\n\n계속하시겠습니까?" },
        ["log.driver_error"] = new[] {
            "ERROR installing the driver: {0}", "ERROR instalando el driver: {0}", "ERRO ao instalar o driver: {0}",
            "ERREUR lors de l'installation du pilote : {0}", "FEHLER beim Installieren des Treibers: {0}",
            "ОШИБКА установки драйвера: {0}", "安装驱动出错：{0}", "ドライバーのインストール エラー: {0}", "드라이버 설치 오류: {0}" },
        ["log.driver_manual"] = new[] {
            "Opening the official page to install it manually...", "Abriendo la página oficial para instalarlo manualmente...",
            "Abrindo a página oficial para instalá-lo manualmente...",
            "Ouverture de la page officielle pour l'installer manuellement...",
            "Offizielle Seite wird geöffnet, um ihn manuell zu installieren...",
            "Открываю официальную страницу для ручной установки...", "正在打开官方页面以手动安装...",
            "手動でインストールするため公式ページを開いています...", "수동 설치를 위해 공식 페이지를 엽니다..." },
        ["log.start_error"] = new[] {
            "ERROR starting: {0}", "ERROR al iniciar: {0}", "ERRO ao iniciar: {0}", "ERREUR au démarrage : {0}",
            "FEHLER beim Starten: {0}", "ОШИБКА запуска: {0}", "启动出错：{0}", "起動エラー: {0}", "시작 오류: {0}" },
        ["dlg.error.title"] = new[] {
            "Error", "Error", "Erro", "Erreur", "Fehler", "Ошибка", "错误", "エラー", "오류" },
        ["dlg.yes"] = new[] {
            "Yes", "Sí", "Sim", "Oui", "Ja", "Да", "是", "はい", "예" },
        ["dlg.no"] = new[] {
            "No", "No", "Não", "Non", "Nein", "Нет", "否", "いいえ", "아니요" },
        ["srv.started"] = new[] {
            "Server started on port {0}. mDNS announcing '{1}'.", "Servidor iniciado en el puerto {0}. mDNS anunciando '{1}'.",
            "Servidor iniciado na porta {0}. mDNS anunciando '{1}'.", "Serveur démarré sur le port {0}. Annonce mDNS de « {1} ».",
            "Server auf Port {0} gestartet. mDNS kündigt '{1}' an.", "Сервер запущен на порту {0}. mDNS объявляет '{1}'.",
            "服务器已在端口 {0} 启动。mDNS 正在广播“{1}”。", "ポート {0} でサーバーを起動しました。mDNS で '{1}' を告知中。",
            "포트 {0}에서 서버가 시작되었습니다. mDNS로 '{1}' 알림 중." },
        ["srv.pin"] = new[] {
            "Pairing PIN: {0}", "PIN de emparejamiento: {0}", "PIN de pareamento: {0}", "Code PIN d'appairage : {0}",
            "Kopplungs-PIN: {0}", "PIN-код сопряжения: {0}", "配对 PIN 码：{0}", "ペアリング PIN: {0}", "페어링 PIN: {0}" },
        ["srv.bad_handshake"] = new[] {
            "[{0}] invalid handshake (no HELLO).", "[{0}] handshake inválido (sin HELLO).", "[{0}] handshake inválido (sem HELLO).",
            "[{0}] négociation invalide (pas de HELLO).", "[{0}] ungültiger Handshake (kein HELLO).",
            "[{0}] неверное рукопожатие (нет HELLO).", "[{0}] 握手无效（缺少 HELLO）。", "[{0}] 無効なハンドシェイク（HELLO なし）。",
            "[{0}] 잘못된 핸드셰이크(HELLO 없음)." },
        ["srv.connected"] = new[] {
            "[{0}] connected, requesting PIN.", "[{0}] conectado, solicitando PIN.", "[{0}] conectado, solicitando PIN.",
            "[{0}] connecté, demande du code PIN.", "[{0}] verbunden, PIN wird angefordert.", "[{0}] подключён, запрашиваю PIN-код.",
            "[{0}] 已连接，正在请求 PIN 码。", "[{0}] 接続しました。PIN を要求しています。", "[{0}] 연결됨, PIN 요청 중." },
        ["srv.paired"] = new[] {
            "[{0}] correct PIN. Paired.", "[{0}] PIN correcto. Emparejado.", "[{0}] PIN correto. Pareado.",
            "[{0}] code PIN correct. Appairé.", "[{0}] PIN korrekt. Gekoppelt.", "[{0}] PIN-код верный. Сопряжено.",
            "[{0}] PIN 码正确，已配对。", "[{0}] PIN が正しいです。ペアリング完了。", "[{0}] PIN이 올바릅니다. 페어링되었습니다." },
        ["srv.new_pin"] = new[] {
            "New PIN for the next device: {0}", "Nuevo PIN para el próximo dispositivo: {0}",
            "Novo PIN para o próximo dispositivo: {0}", "Nouveau code PIN pour le prochain appareil : {0}",
            "Neue PIN für das nächste Gerät: {0}", "Новый PIN-код для следующего устройства: {0}",
            "下一台设备的新 PIN 码：{0}", "次のデバイス用の新しい PIN: {0}", "다음 기기용 새 PIN: {0}" },
        ["srv.pin_wrong"] = new[] {
            "[{0}] wrong PIN. Attempts left: {1}.", "[{0}] PIN incorrecto. Intentos restantes: {1}.",
            "[{0}] PIN incorreto. Tentativas restantes: {1}.", "[{0}] code PIN incorrect. Tentatives restantes : {1}.",
            "[{0}] falsche PIN. Verbleibende Versuche: {1}.", "[{0}] неверный PIN-код. Осталось попыток: {1}.",
            "[{0}] PIN 码错误。剩余尝试次数：{1}。", "[{0}] PIN が違います。残り試行回数: {1}。", "[{0}] 잘못된 PIN. 남은 시도 횟수: {1}." },
        ["srv.pair_failed"] = new[] {
            "[{0}] pairing failed. Closing.", "[{0}] emparejamiento fallido. Cerrando.", "[{0}] falha no pareamento. Encerrando.",
            "[{0}] échec de l'appairage. Fermeture.", "[{0}] Kopplung fehlgeschlagen. Wird geschlossen.",
            "[{0}] сопряжение не удалось. Закрываю.", "[{0}] 配对失败，正在关闭。", "[{0}] ペアリングに失敗しました。切断します。",
            "[{0}] 페어링 실패. 연결을 닫습니다." },
        ["srv.client_error"] = new[] {
            "[{0}] error: {1}", "[{0}] error: {1}", "[{0}] erro: {1}", "[{0}] erreur : {1}", "[{0}] Fehler: {1}",
            "[{0}] ошибка: {1}", "[{0}] 错误：{1}", "[{0}] エラー: {1}", "[{0}] 오류: {1}" },
        ["srv.disconnected"] = new[] {
            "[{0}] disconnected.", "[{0}] desconectado.", "[{0}] desconectado.", "[{0}] déconnecté.", "[{0}] getrennt.",
            "[{0}] отключён.", "[{0}] 已断开连接。", "[{0}] 切断されました。", "[{0}] 연결 해제됨." },
        ["srv.frame_error"] = new[] {
            "frame error: {0}", "error de frame: {0}", "erro de quadro: {0}", "erreur d'image : {0}", "Frame-Fehler: {0}",
            "ошибка кадра: {0}", "帧错误：{0}", "フレーム エラー: {0}", "프레임 오류: {0}" },
        ["srv.switched"] = new[] {
            "[{0}] switched to monitor #{1}.", "[{0}] cambió al monitor #{1}.", "[{0}] mudou para o monitor #{1}.",
            "[{0}] est passé à l'écran n° {1}.", "[{0}] zu Monitor #{1} gewechselt.", "[{0}] переключился на монитор №{1}.",
            "[{0}] 已切换到显示器 #{1}。", "[{0}] モニター #{1} に切り替えました。", "[{0}] 모니터 #{1}(으)로 전환했습니다." },
        ["srv.switch_failed"] = new[] {
            "[{0}] could not switch to monitor #{1}: {2}", "[{0}] no se pudo cambiar al monitor #{1}: {2}",
            "[{0}] não foi possível mudar para o monitor #{1}: {2}", "[{0}] impossible de passer à l'écran n° {1} : {2}",
            "[{0}] Wechsel zu Monitor #{1} nicht möglich: {2}", "[{0}] не удалось переключиться на монитор №{1}: {2}",
            "[{0}] 无法切换到显示器 #{1}：{2}", "[{0}] モニター #{1} に切り替えられませんでした: {2}",
            "[{0}] 모니터 #{1}(으)로 전환할 수 없습니다: {2}" },
        ["srv.stopped"] = new[] {
            "Server stopped.", "Servidor detenido.", "Servidor parado.", "Serveur arrêté.", "Server gestoppt.",
            "Сервер остановлен.", "服务器已停止。", "サーバーを停止しました。", "서버가 중지되었습니다." },
        ["vdd.searching"] = new[] {
            "Looking for the latest Virtual Display Driver release...", "Buscando la última versión del Virtual Display Driver...",
            "Procurando a versão mais recente do Virtual Display Driver...",
            "Recherche de la dernière version de Virtual Display Driver...",
            "Suche nach der neuesten Version des Virtual Display Driver...", "Поиск последней версии Virtual Display Driver...",
            "正在查找 Virtual Display Driver 的最新版本...", "Virtual Display Driver の最新版を検索しています...",
            "Virtual Display Driver 최신 버전을 찾는 중..." },
        ["vdd.no_package"] = new[] {
            "Control package not found. Opening the official releases page...",
            "No se encontró el paquete de control. Abriendo la página oficial de versiones...",
            "Pacote de controle não encontrado. Abrindo a página oficial de versões...",
            "Paquet de contrôle introuvable. Ouverture de la page officielle des versions...",
            "Steuerpaket nicht gefunden. Offizielle Release-Seite wird geöffnet...",
            "Пакет управления не найден. Открываю официальную страницу релизов...", "未找到控制包。正在打开官方发布页面...",
            "コントロール パッケージが見つかりません。公式リリース ページを開いています...",
            "제어 패키지를 찾을 수 없습니다. 공식 릴리스 페이지를 엽니다..." },
        ["vdd.downloading"] = new[] {
            "Downloading {0} (~70 MB). This may take a while...", "Descargando {0} (~70 MB). Esto puede tardar...",
            "Baixando {0} (~70 MB). Isso pode demorar...", "Téléchargement de {0} (~70 Mo). Cela peut prendre un moment...",
            "{0} wird heruntergeladen (~70 MB). Das kann etwas dauern...",
            "Загрузка {0} (~70 МБ). Это может занять некоторое время...", "正在下载 {0}（约 70 MB），可能需要一些时间...",
            "{0} をダウンロードしています（約 70 MB）。しばらくお待ちください...", "{0} 다운로드 중(약 70MB). 시간이 걸릴 수 있습니다..." },
        ["vdd.extracting"] = new[] {
            "Extracting package...", "Extrayendo paquete...", "Extraindo pacote...", "Extraction du paquet...",
            "Paket wird entpackt...", "Распаковка пакета...", "正在解压缩...", "パッケージを展開しています...", "패키지 압축을 푸는 중..." },
        ["vdd.no_exe"] = new[] {
            "Executable not found. Opening the extracted folder to install it manually...",
            "No se encontró el ejecutable. Abriendo la carpeta extraída para instalarlo manualmente...",
            "Executável não encontrado. Abrindo a pasta extraída para instalação manual...",
            "Exécutable introuvable. Ouverture du dossier extrait pour une installation manuelle...",
            "Programmdatei nicht gefunden. Entpackter Ordner wird zur manuellen Installation geöffnet...",
            "Исполняемый файл не найден. Открываю распакованную папку для ручной установки...",
            "未找到可执行文件。正在打开解压目录以手动安装...",
            "実行ファイルが見つかりません。手動インストール用に展開フォルダーを開いています...",
            "실행 파일을 찾을 수 없습니다. 수동 설치를 위해 압축을 푼 폴더를 엽니다..." },
        ["vdd.opening"] = new[] {
            "Opening the driver app: {0}.", "Abriendo la app del driver: {0}.", "Abrindo o app do driver: {0}.",
            "Ouverture de l'application du pilote : {0}.", "Treiber-App wird geöffnet: {0}.",
            "Открываю приложение драйвера: {0}.", "正在打开驱动程序应用：{0}。", "ドライバー アプリを開いています: {0}。",
            "드라이버 앱을 엽니다: {0}." },
        ["vdd.uac"] = new[] {
            ">> Accept the Windows prompt (UAC) and press 'Install Driver' in that app.",
            ">> Acepta el aviso de Windows (UAC) y pulsa 'Install Driver' en esa app.",
            ">> Aceite o aviso do Windows (UAC) e clique em 'Install Driver' nesse app.",
            ">> Acceptez l'invite Windows (UAC) et cliquez sur « Install Driver » dans cette application.",
            ">> Bestätige die Windows-Abfrage (UAC) und klicke in der App auf „Install Driver“.",
            ">> Подтвердите запрос Windows (UAC) и нажмите «Install Driver» в этом приложении.",
            ">> 接受 Windows 提示（UAC），然后在该应用中点击“Install Driver”。",
            ">> Windows の確認（UAC）を許可し、そのアプリで「Install Driver」を押してください。",
            ">> Windows 확인(UAC)을 수락하고 해당 앱에서 'Install Driver'를 누르세요." },
        ["vdd.after1"] = new[] {
            ">> Then, in Windows Display settings, set the new monitor to 'Extend',",
            ">> Después, en Configuración de pantalla de Windows pon el monitor nuevo en 'Extender',",
            ">> Depois, nas Configurações de vídeo do Windows, defina o novo monitor como 'Estender',",
            ">> Ensuite, dans les Paramètres d'affichage de Windows, réglez le nouvel écran sur « Étendre »,",
            ">> Stelle danach in den Windows-Anzeigeeinstellungen den neuen Monitor auf „Erweitern“",
            ">> Затем в параметрах дисплея Windows выберите для нового монитора режим «Расширить»,",
            ">> 然后在 Windows“显示设置”中将新显示器设为“扩展”，",
            ">> 次に、Windows の「ディスプレイの設定」で新しいモニターを「拡張」に設定し、",
            ">> 그런 다음 Windows 디스플레이 설정에서 새 모니터를 '확장'으로 설정하고," },
        ["vdd.after2"] = new[] {
            ">> and press 'Refresh list' here so the virtual monitor shows up.",
            ">> y aquí pulsa 'Actualizar lista' para que aparezca el monitor virtual.",
            ">> e clique aqui em 'Atualizar lista' para o monitor virtual aparecer.",
            ">> puis cliquez ici sur « Actualiser la liste » pour faire apparaître l'écran virtuel.",
            ">> und klicke hier auf „Liste aktualisieren“, damit der virtuelle Monitor erscheint.",
            ">> и нажмите здесь «Обновить список», чтобы появился виртуальный монитор.",
            ">> 然后在此点击“刷新列表”，虚拟显示器就会出现。",
            ">> ここで「一覧を更新」を押すと仮想モニターが表示されます。",
            ">> 여기에서 '목록 새로 고침'을 누르면 가상 모니터가 나타납니다." },
    };

    /// <summary>Verifica que todas las claves tengan las 9 traducciones (usado por las pruebas).</summary>
    public static IEnumerable<string> FindIncompleteKeys()
    {
        foreach (var kv in S)
            if (kv.Value.Length != Codes.Length || Array.Exists(kv.Value, string.IsNullOrEmpty))
                yield return kv.Key;
    }
}
