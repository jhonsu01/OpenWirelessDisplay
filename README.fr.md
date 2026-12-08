# OpenWirelessDisplay

<div align="center">
  <img src="./assets/banner.png" alt="Bannière OpenWirelessDisplay" width="100%" />

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · **Français** · [Deutsch](README.de.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)
</div>

Alternative **open source (MIT)** à Spacedesk : transformez un ou plusieurs appareils **Android** en
**écrans secondaires sans fil** (miroir ou **étendu**) pour un PC **Windows** sur le même réseau
Wi-Fi/LAN.

> **État : stable** ✅ — testé sous Windows 11 et Android.
> Téléchargez le MSI et l'APK depuis les **[Releases](https://github.com/jhonsu01/OpenWirelessDisplay/releases/latest)**.

## Fonctionnalités

- 🔒 **Appairage par code PIN** (6 chiffres, renouvelé après chaque appairage).
- 📡 **Découverte automatique** sur le réseau local via **mDNS/DNS-SD** + **connexion manuelle par IP**.
- 🖥️➡️📱 **Mode étendu** : utilisez le téléphone comme un **nouvel** écran (pas seulement un miroir)
  grâce à un pilote d'écran virtuel open source, installable en un clic depuis l'application.
- 👥 **Multi-appareil** : chaque téléphone peut afficher **un écran différent** en même temps.
- 🖱️ **Curseur visible** sur les écrans virtuels, pour déplacer les fenêtres d'un écran à l'autre.
- ⚡ **Faible latence** : mise à l'échelle + abandon des images en retard (seule la plus récente est décodée).
- 🌍 **9 langues** dans les deux applications (détection automatique, modifiable à tout moment).
- 🌙 **Thème entièrement sombre** dans les deux applications.
- 📦 **MSI** (Windows) et **APK** (Android) générés par la CI, avec la version dans le nom du fichier.

## Démarrage rapide

1. Installez le **MSI** sous Windows et ouvrez **OpenWirelessDisplay Server**.
2. *(Facultatif, pour étendre)* Cliquez sur **« + Écran virtuel »** pour installer le pilote,
   réglez-le sur **« Étendre »** dans les Paramètres d'affichage de Windows, puis cliquez sur
   **« ↻ Actualiser la liste »**.
3. Choisissez l'**écran à partager** et cliquez sur **Démarrer**. Un **code PIN** et l'IP s'affichent.
4. Ouvrez l'application **OpenWirelessDisplay** sur Android (même Wi-Fi). Le PC apparaît tout seul
   (ou utilisez **« Se connecter par IP manuellement »**). Saisissez le **code PIN** et appairez.
5. Si le serveur propose plusieurs écrans, **choisissez celui à afficher**. Le toucher contrôle le
   curseur sur cet écran ; **chaque appareil peut afficher un écran différent**.

> Le MSI ajoute les règles du Pare-feu Windows nécessaires (TCP 7345 et mDNS UDP 5353).

## Mode étendu (un nouvel écran, pas un miroir)

Windows ne crée un nouvel écran que par un pilote d'écran virtuel. Le bouton
**« + Écran virtuel »** télécharge le
[Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver) officiel
(open source) et lance son installateur. Guide pas à pas : [`docs/MODO-EXTENDIDO.md`](docs/MODO-EXTENDIDO.md).

## Langues

English · Español · Português · Français · Deutsch · Русский · 简体中文 · 日本語 · 한국어

- **Serveur Windows :** suit la langue de Windows ; changez-la avec le sélecteur 🌐 (mémorisée).
- **Application Android :** suit la langue du téléphone ; changez-la avec le bouton 🌐 ou, sous
  Android 13+, dans *Paramètres › Applications › OpenWirelessDisplay › Langue*.
- Les traductions se trouvent dans [`server-windows/src/Core/Loc.cs`](server-windows/src/Core/Loc.cs) et
  [`execution/gen_android_strings.py`](execution/gen_android_strings.py) (qui génère les
  `strings.xml` Android).

<!-- ARCH:START -->
## Architecture

Comment les deux applications fonctionnent ensemble. GitHub affiche les diagrammes : utilisez leurs commandes pour zoomer, vous déplacer ou les ouvrir en plein écran.

### Composants

```mermaid
flowchart LR
  subgraph PC["PC Windows · serveur (.NET 8 / WPF)"]
    UI["Fenêtre : PIN, écran, langue"]
    SS["StreamServer"]
    PM["PinManager"]
    SC["ScreenCapturer"]
    II["InputInjector"]
    MD["MdnsResponder"]
    VDD["Virtual Display Driver (facultatif)"]
  end
  subgraph PH["Téléphone Android · application (Kotlin)"]
    DM["DiscoveryManager"]
    VC["VideoClient"]
    DA["DisplayActivity"]
  end
  UI --> SS
  SS --> PM
  SS --> SC
  SS --> II
  VDD -. "crée un écran virtuel" .-> SC
  MD -- "mDNS _openwdisplay._tcp" --> DM
  DM --> VC
  SS -- "TCP 7345 · images JPEG" --> VC
  VC --> DA
  DA -- "toucher" --> VC
  VC -- "TCP 7345 · toucher" --> SS
```

### Appairage et diffusion

```mermaid
sequenceDiagram
  autonumber
  participant U as Utilisateur
  participant S as Serveur PC
  participant A as Application Android
  U->>S: Démarrer (affiche le PIN)
  S-->>A: Annonce mDNS (ou IP manuelle)
  U->>A: Choisit le PC et saisit le PIN
  A->>S: HELLO
  S-->>A: HELLO_ACK
  A->>S: PIN
  alt PIN correct
    S-->>A: PIN_OK
    S-->>A: MONITORS
    A->>U: Choix de l'écran
    U->>A: Choisit un écran
    A->>S: SELECT_MONITOR
    loop Chaque image (~12 i/s)
      S-->>A: FRAME
      A->>S: INPUT
    end
  else PIN incorrect (5 essais max.)
    S-->>A: PIN_FAIL
  end
```

### Chaîne d'images (faible latence)

```mermaid
flowchart LR
  A["Capturer l'écran (GDI)"] --> B["Dessiner le curseur"] --> C["Réduire ≤ 1600 px"] --> D["Encoder en JPEG"] --> E["Envoyer par TCP"]
  E --> F["Garder la dernière image"] --> G["Décoder le JPEG"] --> H["Afficher dans SurfaceView"]
  F -. "abandonne les images en retard" .-> F
```

Le téléphone ne garde que l'image la plus récente : si le décodage prend du retard, les anciennes images sont abandonnées au lieu de s'accumuler en latence.

### Mode étendu

```mermaid
flowchart TD
  E1["Cliquer sur + Écran virtuel"] --> E2["Télécharge le VDD officiel et ouvre son installateur (UAC)"] --> E3["Install Driver"] --> E4["Paramètres d'affichage → Étendre"] --> E5["↻ Actualiser la liste → choisir l'écran virtuel"] --> E6["Démarrer → le téléphone affiche un nouveau bureau"]
```

### Messages du protocole (v2)

Chaque message est `[1 octet type][4 octets longueur big-endian][données]` sur une seule connexion TCP (port 7345).

| Code | Sens | Signification |
|---|---|---|
| `0x01 HELLO` | 📱 → 🖥️ | L'application se présente |
| `0x81 HELLO_ACK` | 🖥️ → 📱 | Le serveur demande le PIN |
| `0x02 PIN` | 📱 → 🖥️ | PIN à 6 chiffres |
| `0x82 PIN_OK` | 🖥️ → 📱 | Appairé (+ résolution, i/s) |
| `0x83 PIN_FAIL` | 🖥️ → 📱 | PIN incorrect (+ essais restants) |
| `0x84 MONITORS` | 🖥️ → 📱 | Liste des écrans |
| `0x03 SELECT_MONITOR` | 📱 → 🖥️ | Écran choisi (modifiable en direct) |
| `0x90 FRAME` | 🖥️ → 📱 | Image : largeur, hauteur, JPEG |
| `0x10 INPUT` | 📱 → 🖥️ | Toucher : action + x, y (0..1) |
| `0x7F BYE` | 📱 → 🖥️ | Déconnexion |
| `0xFE ERROR` | 🖥️ → 📱 | Erreur |

Code source : [`WireProtocol.cs`](server-windows/src/Protocol/WireProtocol.cs) · [`WireProtocol.kt`](client-android/app/src/main/java/com/openwdisplay/client/WireProtocol.kt).
<!-- ARCH:END -->

## Structure du dépôt

```
.
├── server-windows/      # Serveur .NET 8 (WPF) + MSI (WiX) + ébauche de pilote IDD natif (C++)
├── client-android/      # Client Kotlin (Material 3) + Gradle wrapper
├── docker/              # Image reproductible pour compiler Android
├── execution/           # Versionnage, générateur de textes Android, build Docker
├── docs/                # Guides (mode étendu)
├── .github/workflows/   # CI : build.yml (MSI + APK), release.yml (GitHub Release)
├── version.json         # Source unique de la version
└── CHANGELOG.md
```

## Compilation

**Serveur Windows → MSI** (.NET 8 SDK) :

```powershell
python execution/bump_version.py sync
cd server-windows
dotnet publish src/OpenWirelessDisplay.Server.csproj -c Release -r win-x64 --self-contained true -o installer/publish
dotnet tool install --global wix --version 5.0.2
wix extension add -g WixToolset.Firewall.wixext/5.0.2
cd installer
wix build Package.wxs -arch x64 -ext WixToolset.Firewall.wixext -o OpenWirelessDisplay-Server-<version>.msi
```

**Client Android → APK** — en natif (JDK 17 + Android SDK 34) ou dans Docker (sans SDK local) :

```powershell
cd client-android; .\gradlew assembleDebug       # app/build/outputs/apk/debug/
.\execution\build_apk_docker.ps1                 # .tmp/docker-apk/
```

Ou faites simplement un **push sur GitHub** : [`build.yml`](.github/workflows/build.yml) compile
les deux, et un **tag `vX.Y.Z`** lance [`release.yml`](.github/workflows/release.yml), qui publie une Release.

## Versionnage

`version.json` est la source unique. `execution/bump_version.py` la propage à .NET (MSI) et à
Android (`versionName`/`versionCode`) et met à jour le `CHANGELOG`.

```powershell
python execution/bump_version.py patch   # 0.3.0 → 0.3.1
python execution/bump_version.py minor   # 0.3.0 → 0.4.0
```

## Feuille de route

- [x] PIN + mDNS + miroir + saisie + MSI + APK (CI).
- [x] Choix de l'écran, mode étendu (pilote virtuel), multi-appareil (protocole v2).
- [x] Curseur visible sur les écrans virtuels, faible latence.
- [x] 9 langues et thème entièrement sombre.
- [ ] Pilote IDD natif maison (`server-windows/driver/`).
- [ ] Encodage matériel H.264/H.265 (NVENC/AMF/QuickSync) + MediaCodec.
- [ ] Transport WebRTC/UDP à faible latence (TCP aujourd'hui).
- [ ] Audio sans fil.

## Licence

[MIT](LICENSE).
