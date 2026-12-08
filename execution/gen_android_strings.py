#!/usr/bin/env python3
"""
Genera los recursos de texto del cliente Android en 9 idiomas desde una UNICA tabla.

  python execution/gen_android_strings.py

Escribe client-android/app/src/main/res/values*/strings.xml (ingles = valores por defecto).
Idempotente: re-ejecutarlo produce exactamente los mismos archivos.
Para anadir/cambiar un texto: editar la tabla STRINGS (o PLURALS) y volver a ejecutar.
"""
from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "client-android" / "app" / "src" / "main" / "res"

# Carpeta de recursos por idioma. "" = valores por defecto (ingles).
LANGS = {
    "en": "values", "es": "values-es", "pt": "values-pt", "fr": "values-fr", "de": "values-de",
    "ru": "values-ru", "zh": "values-zh-rCN", "ja": "values-ja", "ko": "values-ko",
}
ORDER = list(LANGS)  # en, es, pt, fr, de, ru, zh, ja, ko

STRINGS: dict[str, list[str]] = {
    "subtitle": ["Turn this device into a wireless monitor", "Convierte este dispositivo en un monitor inalámbrico",
                 "Transforme este dispositivo em um monitor sem fio", "Transformez cet appareil en écran sans fil",
                 "Mach dieses Gerät zu einem kabellosen Monitor", "Превратите это устройство в беспроводной монитор",
                 "将此设备变成无线显示器", "このデバイスをワイヤレスモニターに", "이 기기를 무선 모니터로 사용하세요"],
    "searching": ["Searching for servers on the network…", "Buscando servidores en la red…",
                  "Procurando servidores na rede…", "Recherche de serveurs sur le réseau…",
                  "Suche nach Servern im Netzwerk…", "Поиск серверов в сети…", "正在网络中搜索服务器…",
                  "ネットワーク上のサーバーを検索中…", "네트워크에서 서버를 찾는 중…"],
    "no_servers": ["No servers found. Make sure you are on the same Wi-Fi network.",
                   "No se encontraron servidores. Asegúrate de estar en la misma red Wi-Fi.",
                   "Nenhum servidor encontrado. Verifique se você está na mesma rede Wi-Fi.",
                   "Aucun serveur trouvé. Vérifiez que vous êtes sur le même réseau Wi-Fi.",
                   "Keine Server gefunden. Stelle sicher, dass du im selben WLAN bist.",
                   "Серверы не найдены. Убедитесь, что вы в той же сети Wi-Fi.",
                   "未找到服务器。请确保处于同一 Wi-Fi 网络。",
                   "サーバーが見つかりません。同じ Wi-Fi ネットワークに接続しているか確認してください。",
                   "서버를 찾을 수 없습니다. 같은 Wi-Fi 네트워크에 연결되어 있는지 확인하세요."],
    "enter_pin": ["Enter the PIN shown on the server", "Introduce el PIN que aparece en el servidor",
                  "Digite o PIN exibido no servidor", "Saisissez le code PIN affiché sur le serveur",
                  "Gib die auf dem Server angezeigte PIN ein", "Введите PIN-код, показанный на сервере",
                  "输入服务器上显示的 PIN 码", "サーバーに表示された PIN を入力してください", "서버에 표시된 PIN을 입력하세요"],
    "connect": ["Connect", "Conectar", "Conectar", "Se connecter", "Verbinden", "Подключить", "连接", "接続", "연결"],
    "pair": ["Pair", "Emparejar", "Parear", "Appairer", "Koppeln", "Сопрячь", "配对", "ペアリング", "페어링"],
    "cancel": ["Cancel", "Cancelar", "Cancelar", "Annuler", "Abbrechen", "Отмена", "取消", "キャンセル", "취소"],
    "connecting": ["Connecting…", "Conectando…", "Conectando…", "Connexion…", "Verbindung wird hergestellt…",
                   "Подключение…", "正在连接…", "接続中…", "연결 중…"],
    "pin_hint": ["6-digit PIN", "PIN de 6 dígitos", "PIN de 6 dígitos", "Code PIN à 6 chiffres", "6-stellige PIN",
                 "6-значный PIN-код", "6 位 PIN 码", "6 桁の PIN", "6자리 PIN"],
    "connect_manual": ["Connect by IP manually", "Conectar por IP manualmente", "Conectar por IP manualmente",
                       "Se connecter par IP manuellement", "Manuell per IP verbinden", "Подключиться по IP вручную",
                       "手动通过 IP 连接", "IP アドレスで手動接続", "IP로 직접 연결"],
    "manual_help": ["Enter the IP shown by the server (e.g. 192.168.1.8) and the PIN",
                    "Escribe la IP que muestra el servidor (ej.: 192.168.1.8) y el PIN",
                    "Digite o IP exibido pelo servidor (ex.: 192.168.1.8) e o PIN",
                    "Saisissez l'IP affichée par le serveur (ex. : 192.168.1.8) et le code PIN",
                    "Gib die vom Server angezeigte IP (z. B. 192.168.1.8) und die PIN ein",
                    "Введите IP-адрес сервера (например, 192.168.1.8) и PIN-код",
                    "输入服务器显示的 IP（例如 192.168.1.8）和 PIN 码",
                    "サーバーに表示された IP（例: 192.168.1.8）と PIN を入力してください",
                    "서버에 표시된 IP(예: 192.168.1.8)와 PIN을 입력하세요"],
    "ip_hint": ["Server IP", "IP del servidor", "IP do servidor", "IP du serveur", "Server-IP", "IP-адрес сервера",
                "服务器 IP", "サーバーの IP", "서버 IP"],
    "manual_name": ["Manual (%1$s)", "Manual (%1$s)", "Manual (%1$s)", "Manuel (%1$s)", "Manuell (%1$s)",
                    "Вручную (%1$s)", "手动（%1$s）", "手動（%1$s）", "수동 (%1$s)"],
    "pin_wrong": ["Wrong PIN (attempts left: %1$d)", "PIN incorrecto (intentos restantes: %1$d)",
                  "PIN incorreto (tentativas restantes: %1$d)", "Code PIN incorrect (tentatives restantes : %1$d)",
                  "Falsche PIN (verbleibende Versuche: %1$d)", "Неверный PIN-код (осталось попыток: %1$d)",
                  "PIN 码错误（剩余尝试次数：%1$d）", "PIN が違います（残り試行回数: %1$d）", "잘못된 PIN (남은 시도 횟수: %1$d)"],
    "error_msg": ["Error: %1$s", "Error: %1$s", "Erro: %1$s", "Erreur : %1$s", "Fehler: %1$s", "Ошибка: %1$s",
                  "错误：%1$s", "エラー: %1$s", "오류: %1$s"],
    "err_unexpected": ["Unexpected response from the server", "Respuesta inesperada del servidor",
                       "Resposta inesperada do servidor", "Réponse inattendue du serveur",
                       "Unerwartete Antwort vom Server", "Неожиданный ответ сервера", "服务器返回了意外的响应",
                       "サーバーから予期しない応答がありました", "서버에서 예기치 않은 응답을 받았습니다"],
    "err_handshake": ["Handshake failed", "Falló el handshake", "Falha no handshake", "Échec de la négociation",
                      "Handshake fehlgeschlagen", "Ошибка рукопожатия", "握手失败", "ハンドシェイクに失敗しました",
                      "핸드셰이크 실패"],
    "err_connection": ["Connection error", "Error de conexión", "Erro de conexão", "Erreur de connexion",
                       "Verbindungsfehler", "Ошибка подключения", "连接错误", "接続エラー", "연결 오류"],
    "disconnected": ["Disconnected", "Desconectado", "Desconectado", "Déconnecté", "Getrennt", "Отключено",
                     "已断开连接", "切断されました", "연결 끊김"],
    "choose_monitor": ["Choose the monitor to view", "Elige el monitor a ver", "Escolha o monitor para ver",
                       "Choisissez l'écran à afficher", "Wähle den anzuzeigenden Monitor",
                       "Выберите монитор для просмотра", "选择要查看的显示器", "表示するモニターを選択", "볼 모니터 선택"],
    "view": ["View", "Ver", "Ver", "Afficher", "Anzeigen", "Показать", "查看", "表示", "보기"],
    "monitor_label": ["Monitor %1$d — %2$d×%3$d", "Monitor %1$d — %2$d×%3$d", "Monitor %1$d — %2$d×%3$d",
                      "Écran %1$d — %2$d×%3$d", "Monitor %1$d — %2$d×%3$d", "Монитор %1$d — %2$d×%3$d",
                      "显示器 %1$d — %2$d×%3$d", "モニター %1$d — %2$d×%3$d", "모니터 %1$d — %2$d×%3$d"],
    "monitor_primary": ["%1$s (Primary)", "%1$s (Principal)", "%1$s (Principal)", "%1$s (Principal)",
                        "%1$s (Haupt)", "%1$s (основной)", "%1$s（主显示器）", "%1$s（メイン）", "%1$s (주 모니터)"],
    "language": ["Language", "Idioma", "Idioma", "Langue", "Sprache", "Язык", "语言", "言語", "언어"],
    "language_system": ["System default", "Idioma del sistema", "Idioma do sistema", "Langue du système",
                        "Systemsprache", "Как в системе", "跟随系统", "システムの言語", "시스템 기본값"],
}

# Plurales por idioma: categorias CLDR que usa cada lengua.
PLURALS: dict[str, list[dict[str, str]]] = {
    "servers_found": [
        {"one": "%d server found", "other": "%d servers found"},
        {"one": "%d servidor encontrado", "other": "%d servidores encontrados"},
        {"one": "%d servidor encontrado", "other": "%d servidores encontrados"},
        {"one": "%d serveur trouvé", "other": "%d serveurs trouvés"},
        {"one": "%d Server gefunden", "other": "%d Server gefunden"},
        {"one": "Найден %d сервер", "few": "Найдено %d сервера", "many": "Найдено %d серверов",
         "other": "Найдено %d сервера"},
        {"other": "找到 %d 台服务器"},
        {"other": "%d 台のサーバーが見つかりました"},
        {"other": "서버 %d대를 찾았습니다"},
    ],
}


def esc(s: str) -> str:
    """Escapado de recursos Android: XML + apostrofes y comillas."""
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace("'", "\\'").replace('"', '\\"'))


def build(i: int, lang: str) -> str:
    lines = ['<?xml version="1.0" encoding="utf-8"?>',
             "<!-- GENERADO por execution/gen_android_strings.py. No editar a mano. -->",
             "<resources>"]
    if lang == "en":
        lines.append('    <string name="app_name" translatable="false">OpenWirelessDisplay</string>')
    for key, row in STRINGS.items():
        lines.append(f'    <string name="{key}">{esc(row[i])}</string>')
    for key, rows in PLURALS.items():
        lines.append(f'    <plurals name="{key}">')
        for q, text in rows[i].items():
            lines.append(f'        <item quantity="{q}">{esc(text)}</item>')
        lines.append("    </plurals>")
    lines.append("</resources>")
    return "\n".join(lines) + "\n"


def main() -> int:
    bad = [k for k, v in STRINGS.items() if len(v) != len(ORDER)] + \
          [k for k, v in PLURALS.items() if len(v) != len(ORDER)]
    if bad:
        raise SystemExit(f"Claves sin las {len(ORDER)} traducciones: {bad}")
    for i, lang in enumerate(ORDER):
        folder = RES / LANGS[lang]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "strings.xml").write_text(build(i, lang), encoding="utf-8")
        print(f"  {LANGS[lang]}/strings.xml  ({len(STRINGS)} textos + {len(PLURALS)} plural)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
