#!/usr/bin/env python3
"""Macht aus einem RustDesk-Checkout den Client „Cogswell Support" (Cogswell IT).

Aufruf im Repo-Wurzelverzeichnis:  python3 branding/apply.py
Idempotent: bereits angewendete Änderungen werden erkannt und übersprungen.
Jede Ersetzung prüft, dass ihr Suchtext genau einmal vorkommt — ändert
RustDesk bei einem Update eine Stelle, bricht das Skript mit einer klaren
Meldung ab, statt still ein halb gebrandetes Programm zu bauen.

Getrennt gehalten:
  APP_NAME      „CogswellSupport"     — technischer Name (Pfade, Dienst, Drucker,
                                  URL-Schema). RustDesk erlaubt hier nur
                                  Buchstaben, Ziffern und Bindestrich.
  DISPLAY_NAME  „Cogswell Support" — sichtbarer Name in Texten und Titeln.
"""
import os
import shutil
import sys

APP_NAME = 'CogswellSupport'
DISPLAY_NAME = 'Cogswell Support'
SERVER = 'support.cogswell.net'
KEY = 'RT6pspgIeIhmHjfwE5PWFsIYUiBtryaQDacHULX1Ke8='
BUNDLE_ID = 'de.cogswell.support'
ORG = 'de.cogswell'
# Farben von cogswell.de
ACCENT = '0xFF4D90AD'      # --ca-accent
ACCENT_50 = '0x774D90AD'
ACCENT_80 = '0xAA4D90AD'
BUTTON = '0xFF276A87'      # --ca-accent-strong
ID_COLOR = '0xFF00B8FF'    # Logo-Cyan
# Design „Cogswell Hell" (theme-cogswell.css im CXHUB)
PETROL = '0xFF276A87'      # --accent
PETROL_50 = '0x77276A87'
PETROL_80 = '0xAA276A87'
INK = '0xFF191C1F'         # Primärknopf, Text
API_SERVER = 'https://support.cogswell.net'
WEBSITE = 'https://www.cogswell.de'
DATENSCHUTZ = 'https://www.cogswell.de/datenschutz'
DOWNLOAD = 'https://www.cogswell.de/support-me'

ROOT = os.getcwd()
HIER = os.path.dirname(os.path.abspath(__file__))
fehler = []

SIGNIER_SCHRITT = """      - name: Windows-Signatur (Azure Artifact Signing) — {titel}
        if: env.UPLOAD_ARTIFACT == 'true' && env.TRUSTED_SIGNING_ENDPOINT != ''
        uses: azure/artifact-signing-action@v2
        with:
          azure-tenant-id: ${{{{ secrets.AZURE_TENANT_ID }}}}
          azure-client-id: ${{{{ secrets.AZURE_CLIENT_ID }}}}
          azure-client-secret: ${{{{ secrets.AZURE_CLIENT_SECRET }}}}
          endpoint: ${{{{ secrets.TRUSTED_SIGNING_ENDPOINT }}}}
          signing-account-name: ${{{{ secrets.TRUSTED_SIGNING_ACCOUNT }}}}
          certificate-profile-name: ${{{{ secrets.TRUSTED_SIGNING_PROFILE }}}}
          files-folder: ${{{{ github.workspace }}}}\\{ordner}
          files-folder-filter: {filter}
          file-digest: SHA256
          timestamp-rfc3161: http://timestamp.acs.microsoft.com
          timestamp-digest: SHA256

"""


def patch(pfad, alt, neu, anzahl=1):
    voll = os.path.join(ROOT, pfad)
    s = open(voll, encoding='utf-8').read()
    # Schon angewendet? Nur am Ersatztext erkennen — er kann den Suchtext
    # enthalten (Einfügung am Funktionsanfang), sonst würde doppelt gepatcht.
    if neu in s:
        return
    c = s.count(alt)
    if anzahl is None:          # alle Vorkommen, mindestens eines
        if c == 0:
            fehler.append(f'{pfad}: »{alt[:70]}« nicht gefunden')
            return
    elif c != anzahl:
        fehler.append(f'{pfad}: erwartet {anzahl}× »{alt[:70]}«, gefunden {c}×')
        return
    open(voll, 'w', encoding='utf-8').write(s.replace(alt, neu))


def assets():
    quelle = os.path.join(HIER, 'assets')
    if not os.path.isdir(quelle):
        sys.exit('branding/assets fehlt — erst branding/make_assets.py ausführen')
    for basis, _, dateien in os.walk(quelle):
        for d in dateien:
            q = os.path.join(basis, d)
            z = os.path.join(ROOT, os.path.relpath(q, quelle))
            os.makedirs(os.path.dirname(z), exist_ok=True)
            shutil.copyfile(q, z)


def main():
    assets()

    wf = '.github/workflows/flutter-build.yml'

    # ── Kern: Name, Organisation, fest eingebauter Server + Key ──
    cfg = 'libs/hbb_common/src/config.rs'
    patch(cfg, 'pub static ref APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());',
          f'pub static ref APP_NAME: RwLock<String> = RwLock::new("{APP_NAME}".to_owned());')
    patch(cfg, 'pub static ref ORG: RwLock<String> = RwLock::new("com.carriez".to_owned());',
          f'pub static ref ORG: RwLock<String> = RwLock::new("{ORG}".to_owned());')
    patch(cfg, 'pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];',
          f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{SERVER}"];')
    patch(cfg, 'pub const RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";',
          f'pub const RS_PUB_KEY: &str = "{KEY}";')

    # ── Sichtbarer Name in allen übersetzten Texten ──
    patch('src/lang.rs',
          '                let app_name = crate::get_app_name();\n                if !app_name.contains("RustDesk") {',
          f'                // Cogswell Support: sichtbarer Name (technischer Name ohne „!")\n'
          f'                let app_name = "{DISPLAY_NAME}".to_owned();\n                if !app_name.contains("RustDesk") {{')

    # ── Fenstertitel (Flutter) ──
    patch('flutter/lib/common.dart',
          'String getWindowName({WindowType? overrideType}) {\n  final name = bind.mainGetAppNameSync();',
          "String getWindowName({WindowType? overrideType}) {\n"
          f"  // Cogswell Support: sichtbarer Name im Fenstertitel\n  const name = '{DISPLAY_NAME}';")

    # ── Farben: cogswell.de statt RustDesk-Blau ──
    patch('flutter/lib/common.dart', 'static const Color accent = Color(0xFF0071FF);', f'static const Color accent = Color({ACCENT});')
    patch('flutter/lib/common.dart', 'static const Color accent50 = Color(0x770071FF);', f'static const Color accent50 = Color({ACCENT_50});')
    patch('flutter/lib/common.dart', 'static const Color accent80 = Color(0xAA0071FF);', f'static const Color accent80 = Color({ACCENT_80});')
    patch('flutter/lib/common.dart', 'static const Color idColor = Color(0xFF00B6F0);', f'static const Color idColor = Color({ID_COLOR});')
    patch('flutter/lib/common.dart', 'static const Color button = Color(0xFF2C8CFF);', f'static const Color button = Color({BUTTON});')
    patch('flutter/lib/common.dart', '  return Color(0xFF2C8CFF);', f'  return Color({BUTTON});')

    # ── Design „Cogswell Hell" (wie CXHUB/cogswell.de) ──
    # Helle Flächen #f4f4f4, Ink-Text #191c1f, Petrol #276a87 als einziger
    # Akzent (6:1 auf Weiß), Primärknopf als schwarze Ink-Pille, Haarlinien.
    cd = 'flutter/lib/common.dart'
    patch(cd, f'static const Color accent = Color({ACCENT});', f'static const Color accent = Color({PETROL});')
    patch(cd, f'static const Color accent50 = Color({ACCENT_50});', f'static const Color accent50 = Color({PETROL_50});')
    patch(cd, f'static const Color accent80 = Color({ACCENT_80});', f'static const Color accent80 = Color({PETROL_80});')
    patch(cd, f'static const Color button = Color({BUTTON});', f'static const Color button = Color({INK});')
    # Logo-Cyan hat auf Weiß nur 2,3:1 — die ID steht in Petrol.
    patch(cd, f'static const Color idColor = Color({ID_COLOR});', f'static const Color idColor = Color({PETROL});')
    patch(cd, 'static const Color grayBg = Color(0xFFEFEFF2);', 'static const Color grayBg = Color(0xFFF4F4F4);')
    patch(cd, 'static const Color border = Color(0xFFCCCCCC);', 'static const Color border = Color(0xFFE2E2E7);')
    patch(cd, 'static const Color hoverBorder = Color(0xFF999999);', 'static const Color hoverBorder = Color(0xFFC9C9CD);')
    patch(cd, 'hoverColor: Color.fromARGB(255, 224, 224, 224),', 'hoverColor: Color(0xFFEDEDF0),')
    # Dialoge: 28 px wie Modals im CXHUB, Haarlinie statt grauer 1-px-Kante
    patch(cd,
          '        borderRadius: BorderRadius.circular(18.0),\n        side: BorderSide(\n          width: 1,\n          color: grayBg,',
          '        borderRadius: BorderRadius.circular(28.0),\n        side: BorderSide(\n          width: 0.5,\n          color: Color(0xFFE2E2E7),')
    patch(cd,
          '            fillColor: grayBg,\n            filled: true,\n            isDense: true,\n            border: OutlineInputBorder(\n              borderRadius: BorderRadius.circular(8),\n            ),',
          '            fillColor: grayBg,\n            filled: true,\n            isDense: true,\n            border: OutlineInputBorder(\n              borderRadius: BorderRadius.circular(10),\n              borderSide: BorderSide(color: Color(0xFFE2E2E7), width: 0.5),\n            ),\n            enabledBorder: OutlineInputBorder(\n              borderRadius: BorderRadius.circular(10),\n              borderSide: BorderSide(color: Color(0xFFE2E2E7), width: 0.5),\n            ),\n            focusedBorder: OutlineInputBorder(\n              borderRadius: BorderRadius.circular(10),\n              borderSide: BorderSide(color: accent, width: 1.5),\n            ),')
    patch(cd,
          "        titleLarge: TextStyle(fontSize: 19, color: Colors.black87),\n"
          "        titleSmall: TextStyle(fontSize: 14, color: Colors.black87),\n"
          "        bodySmall: TextStyle(fontSize: 12, color: Colors.black87, height: 1.25),\n"
          "        bodyMedium:\n            TextStyle(fontSize: 14, color: Colors.black87, height: 1.25),",
          "        titleLarge: TextStyle(fontSize: 19, color: Color(0xFF191C1F), fontWeight: FontWeight.w600),\n"
          "        titleSmall: TextStyle(fontSize: 14, color: Color(0xFF191C1F)),\n"
          "        bodySmall: TextStyle(fontSize: 12, color: Color(0xFF505A63), height: 1.25),\n"
          "        bodyMedium:\n            TextStyle(fontSize: 14, color: Color(0xFF191C1F), height: 1.25),")
    patch(cd,
          "        backgroundColor: MyTheme.accent,\n        shape: RoundedRectangleBorder(\n          borderRadius: BorderRadius.circular(8.0),\n        ),\n      ),\n    ),\n"
          "    outlinedButtonTheme: OutlinedButtonThemeData(\n      style: OutlinedButton.styleFrom(\n        backgroundColor: grayBg,\n        foregroundColor: Colors.black87,\n        shape: RoundedRectangleBorder(\n          borderRadius: BorderRadius.circular(8.0),\n        ),",
          "        backgroundColor: MyTheme.button,\n        foregroundColor: Colors.white,\n        elevation: 0,\n        padding: EdgeInsets.symmetric(horizontal: 18),\n        shape: StadiumBorder(),\n      ),\n    ),\n"
          "    outlinedButtonTheme: OutlinedButtonThemeData(\n      style: OutlinedButton.styleFrom(\n        backgroundColor: Colors.white,\n        foregroundColor: Color(0xFF191C1F),\n        side: BorderSide(color: Color(0xFFC9C9CD), width: 0.5),\n        padding: EdgeInsets.symmetric(horizontal: 18),\n        shape: StadiumBorder(),")
    patch(cd, 'primary: Colors.blue, secondary: accent, background: grayBg),', 'primary: accent, secondary: accent, background: grayBg),')
    patch(cd, '      primary: Colors.blue,\n      secondary: accent,', '      primary: Color(0xFF4D90AD),\n      secondary: accent,')
    patch(cd, '    border: Color(0xFFCCCCCC),\n    border2: Color(0xFFBBBBBB),', '    border: Color(0xFFE2E2E7),\n    border2: Color(0xFFC9C9CD),')
    patch(cd, '    highlight: Color(0xFFE5E5E5),', '    highlight: Color(0xFFEDEDF0),')

    # Suchfeld „Entfernten Rechner steuern": Karte mit Haarlinie, 20 px Radius
    cp = 'flutter/lib/desktop/pages/connection_page.dart'
    patch(cp,
          "          borderRadius: const BorderRadius.all(Radius.circular(13)),\n          border: Border.all(color: Theme.of(context).colorScheme.background)),",
          "          borderRadius: const BorderRadius.all(Radius.circular(20)),\n          border: Border.all(color: MyTheme.border, width: 0.5)),")
    patch(cp,
          "                    border: Border.all(color: Theme.of(context).dividerColor),\n                    borderRadius: BorderRadius.circular(8),",
          "                    border: Border.all(color: Theme.of(context).dividerColor),\n                    borderRadius: BorderRadius.circular(14),")

    # ── macOS-Installationsfenster: Name + Cogswell-Hintergrund ──
    patch(wf, 'create-dmg --icon "CogswellSupport.app" 200 190',
          f'create-dmg --volname "{DISPLAY_NAME}" --background ./res/dmg-hintergrund.png --icon-size 112 --icon "CogswellSupport.app" 200 190',
          anzahl=None)

    # ── Windows ──
    rc = 'flutter/windows/runner/Runner.rc'
    patch(rc, 'VALUE "FileDescription", "RustDesk Remote Desktop" "\\0"', f'VALUE "FileDescription", "{DISPLAY_NAME} Fernwartung" "\\0"')
    patch(rc, 'VALUE "ProductName", "RustDesk" "\\0"', f'VALUE "ProductName", "{DISPLAY_NAME}" "\\0"')
    patch('flutter/windows/runner/main.cpp', 'std::wstring app_name = L"RustDesk";', f'std::wstring app_name = L"{APP_NAME}";')

    # ── macOS ──
    patch('flutter/macos/Runner/Configs/AppInfo.xcconfig', 'PRODUCT_NAME = RustDesk', f'PRODUCT_NAME = {APP_NAME}')
    patch('flutter/macos/Runner/Configs/AppInfo.xcconfig', 'PRODUCT_BUNDLE_IDENTIFIER = com.carriez.flutterHbb', f'PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID}')
    patch('flutter/macos/Runner/Info.plist', '<string>com.carriez.rustdesk</string>', f'<string>{BUNDLE_ID}</string>')
    # Das Xcode-Projekt setzt die Kennung selbst (überschreibt AppInfo.xcconfig);
    # sonst meldet sich die App als com.carriez.rustdesk und teilt sich mit
    # einem installierten RustDesk die Mac-Berechtigungen.
    patch('flutter/macos/Runner.xcodeproj/project.pbxproj', 'PRODUCT_BUNDLE_IDENTIFIER = com.carriez.rustdesk;',
          f'PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID};', anzahl=3)
    patch('flutter/macos/Runner/Info.plist', '<string>rustdesk</string>', f'<string>{APP_NAME.lower()}</string>')

    # macOS: Bundle heißt jetzt wie APP_NAME — Build-Skript und Workflow
    # hatten „RustDesk.app" fest verdrahtet (u. a. Kopieren des Dienstes).
    patch('build.py', "./build/macos/Build/Products/Release/RustDesk.app/Contents/MacOS/')",
          f"./build/macos/Build/Products/Release/{APP_NAME}.app/Contents/MacOS/')")
    patch('build.py', '--volname \\"RustDesk Installer\\"', f'--volname \\"{DISPLAY_NAME} Installer\\"')
    patch('build.py', '--icon RustDesk.app 200 190 --hide-extension RustDesk.app rustdesk.dmg ./build/macos/Build/Products/Release/RustDesk.app',
          f'--icon {APP_NAME}.app 200 190 --hide-extension {APP_NAME}.app rustdesk.dmg ./build/macos/Build/Products/Release/{APP_NAME}.app')
    patch('.github/workflows/flutter-build.yml', 'RustDesk.app', f'{APP_NAME}.app', anzahl=None)

    # ── Linux: Menüeintrag ──
    patch('res/rustdesk.desktop', 'Name=RustDesk\n', f'Name={DISPLAY_NAME}\n')
    patch('res/rustdesk.desktop', 'Comment=Remote Desktop\n', 'Comment=Cogswell Fernwartung\n')
    patch('res/rustdesk-link.desktop', 'Name=RustDesk\n', f'Name={DISPLAY_NAME}\n')

    # ── Android ──
    man = 'flutter/android/app/src/main/AndroidManifest.xml'
    patch(man, 'android:label="RustDesk"', f'android:label="{DISPLAY_NAME}"')
    patch(man, 'android:label="RustDesk Input"', f'android:label="{DISPLAY_NAME} Eingabe"')
    patch(man, '<data android:scheme="rustdesk" />', f'<data android:scheme="{APP_NAME.lower()}" />')
    patch('flutter/android/app/build.gradle', 'applicationId "com.carriez.flutter_hbb"', f'applicationId "{BUNDLE_ID}"')
    # Adaptive Icon: Ink-Grund hinter der Marke (upstream weiß)
    patch('flutter/android/app/src/main/res/values/ic_launcher_background.xml',
          '<color name="ic_launcher_background">#ffffff</color>',
          '<color name="ic_launcher_background">#191c1f</color>')

    # ── Linux: Fenstertitel ──
    patch('flutter/linux/my_application.cc', 'gtk_header_bar_set_title(header_bar, "rustdesk");', f'gtk_header_bar_set_title(header_bar, "{DISPLAY_NAME}");')
    patch('flutter/linux/my_application.cc', 'gtk_window_set_title(window, "rustdesk");', f'gtk_window_set_title(window, "{DISPLAY_NAME}");')

    # ── Konten-API: eigener Server (RustDesk Server Pro) statt admin.rustdesk.com ──
    # Ohne gesetzte Option fiel der Client auf den RustDesk-Dienst zurück —
    # Anmeldung, Adressbuch und Heartbeat wären dorthin gegangen.
    patch('src/common.rs', '    "https://admin.rustdesk.com".to_owned()\n}',
          f'    // Cogswell Support: eigene Konsole (HTTPS über nginx)\n    "{API_SERVER}".to_owned()\n}}')
    # Keine Update-Prüfung gegen api.rustdesk.com — Updates kommen von uns.
    patch('src/common.rs',
          'pub async fn do_check_software_update() -> hbb_common::ResultType<()> {\n',
          'pub async fn do_check_software_update() -> hbb_common::ResultType<()> {\n'
          '    // Cogswell Support: keine Update-Hinweise auf RustDesk-Downloads\n'
          '    if is_custom_client() {\n        return Ok(());\n    }\n')

    # ── Links: cogswell.de statt rustdesk.com ──
    for datei in ('flutter/lib/desktop/pages/desktop_setting_page.dart',
                  'flutter/lib/desktop/pages/install_page.dart',
                  'flutter/lib/mobile/pages/settings_page.dart'):
        patch(datei, 'https://rustdesk.com/privacy.html', DATENSCHUTZ, anzahl=None)
    for datei in ('flutter/lib/desktop/pages/desktop_home_page.dart',
                  'flutter/lib/mobile/pages/connection_page.dart'):
        patch(datei, 'https://rustdesk.com/download', DOWNLOAD, anzahl=None)
    patch('flutter/lib/desktop/pages/desktop_setting_page.dart',
          "launchUrlString('https://rustdesk.com');", f"launchUrlString('{WEBSITE}');")
    # „Powered by RustDesk" auf der Startseite ausblenden
    patch('flutter/lib/common.dart',
          'if (bind.mainGetBuildinOption(key: "hide-powered-by-me") == \'Y\') {',
          'if (true) { // Cogswell Support: kein „Powered by"-Hinweis')

    # ── Windows: Metadaten (Explorer „Details“, UAC-Dialog, Taskleiste) ──
    COPY = 'Copyright © 2026 Cogswell IT · auf Basis von RustDesk (AGPL-3.0)'
    for toml in ('Cargo.toml', 'libs/portable/Cargo.toml'):
        patch(toml, 'LegalCopyright = "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved."', f'LegalCopyright = "{COPY}"')
        patch(toml, 'ProductName = "RustDesk"', f'ProductName = "{DISPLAY_NAME}"')
        patch(toml, 'FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{DISPLAY_NAME} Fernwartung"')
        patch(toml, 'description = "RustDesk Remote Desktop"', f'description = "{DISPLAY_NAME} Fernwartung"')
    patch('libs/portable/Cargo.toml', 'OriginalFilename = "rustdesk.exe"', f'OriginalFilename = "{APP_NAME}.exe"')

    # ── Windows: Programmdatei heißt wie die App (Dienst, Autostart, MSI) ──
    # Wie der Client-Generator von RustDesk: nach dem Flutter-Build
    # rustdesk.exe → CogswellSupport.exe; Portable-Hülle und MSI starten diese.
    # Umbenannt wird vor dem Signieren, damit die Signatur den endgültigen
    # Namen trägt.
    wf = '.github/workflows/flutter-build.yml'
    patch(wf,
          '      - name: Build self-extracted executable\n'
          '        shell: bash\n'
          "        if: env.UPLOAD_ARTIFACT == 'true'\n",
          '      - name: Programmdatei umbenennen\n'
          '        shell: bash\n'
          "        if: env.UPLOAD_ARTIFACT == 'true'\n"
          f'        run: mv ./rustdesk/rustdesk.exe ./rustdesk/{APP_NAME}.exe\n\n'
          + SIGNIER_SCHRITT.format(titel='Programmdateien', ordner='rustdesk', filter='exe,dll') +
          '      - name: Build self-extracted executable\n'
          '        shell: bash\n'
          "        if: env.UPLOAD_ARTIFACT == 'true'\n")
    patch(wf, '          python3 ./generate.py -f ../../rustdesk/ -o . -e ../../rustdesk/rustdesk.exe\n',
          f'          python3 ./generate.py -f ../../rustdesk/ -o . -e ../../rustdesk/{APP_NAME}.exe\n')
    patch(wf, '          python preprocess.py --arp -d ../../rustdesk\n',
          f'          python preprocess.py --arp -d ../../rustdesk --app-name {APP_NAME} -m "Cogswell IT"\n')
    patch(wf, '          mv ./rustdesk-msi-template/rustdesk.exe ./rustdesk-msi-template/RDAPPNAM.exe\n',
          f'          mv ./rustdesk-msi-template/{APP_NAME}.exe ./rustdesk-msi-template/RDAPPNAM.exe\n')
    # Download-Dateien (selbst-entpackende EXE + MSI) signieren und prüfen.
    patch(wf,
          '          path: ./msi-template\n\n      - name: Sign rustdesk self-extracted file\n',
          '          path: ./msi-template\n\n' + SIGNIER_SCHRITT.format(titel='Download-Dateien', ordner='SignOutput', filter='exe,msi') +
          """      - name: Signatur prüfen
        if: env.UPLOAD_ARTIFACT == 'true' && env.TRUSTED_SIGNING_ENDPOINT != ''
        shell: pwsh
        run: |
          Get-ChildItem ./SignOutput/* -Include *.exe,*.msi | ForEach-Object {
            $sig = Get-AuthenticodeSignature $_.FullName
            Write-Host "$($_.Name): $($sig.Status) — $($sig.SignerCertificate.Subject)"
            if ($sig.Status -ne 'Valid') { throw "Signatur fehlt oder ist ungueltig: $($_.Name)" }
          }

      - name: Sign rustdesk self-extracted file
""")
    patch(wf, '  SIGN_BASE_URL: "${{ secrets.SIGN_BASE_URL }}-2"\n',
          '  # Windows-Signatur über Azure Artifact Signing. Fehlt das Secret, werden\n'
          '  # die Signier-Schritte übersprungen und der Build bleibt unsigniert.\n'
          '  TRUSTED_SIGNING_ENDPOINT: "${{ secrets.TRUSTED_SIGNING_ENDPOINT }}"\n'
          '  SIGN_BASE_URL: "${{ secrets.SIGN_BASE_URL }}-2"\n')

    # ── macOS: Notarisierung darf den Release nicht verhindern ──
    # Scheitert sie (Apple-Schlüssel abgelaufen o. ä.), wird die signierte DMG
    # trotzdem veröffentlicht; der Lauf zeigt eine Warnung.
    patch(wf,
          '          rcodesign notary-submit --api-key-path ${{ github.workspace }}/rustdesk.json  --staple rustdesk-${{ env.VERSION }}.dmg\n',
          '          rcodesign notary-submit --api-key-path ${{ github.workspace }}/rustdesk.json  --staple rustdesk-${{ env.VERSION }}.dmg \\\n'
          '            || echo "::warning::Notarisierung fehlgeschlagen — DMG ist signiert, aber nicht notarisiert"\n')

    # ── Android: interne Texte (Benachrichtigung, Bedienungshilfe) ──
    patch('flutter/android/app/src/main/res/values/strings.xml',
          '<string name="app_name">RustDesk</string>', f'<string name="app_name">{DISPLAY_NAME}</string>')
    patch('flutter/android/app/src/main/res/values/strings.xml',
          'when RustDesk screen sharing is established', f'when {DISPLAY_NAME} screen sharing is established')

    if fehler:
        print('Branding NICHT vollständig angewendet:')
        for f in fehler:
            print('  -', f)
        sys.exit(1)
    print(f'Branding „{DISPLAY_NAME}" angewendet (Server {SERVER}).')


if __name__ == '__main__':
    main()
