# Windows-Signatur einrichten (Azure Trusted Signing)

Warum: Ohne Signatur warnt Windows bei jedem Download („wird häufig nicht
heruntergeladen") und bei jedem Start („Der Computer wurde durch Windows
geschützt"). Der Ruf einer unsignierten Datei baut sich nie auf — jede neue
Version fängt wieder bei null an.

Der Build ist vorbereitet: Sobald die fünf Secrets gesetzt sind, signiert er
die Programmdateien, die Download-EXE und das MSI und prüft die Signatur
anschließend selbst. Fehlen die Secrets, läuft alles wie bisher weiter.

## 1. Bei Microsoft einrichten (einmalig, du)

1. Azure-Portal öffnen: <https://portal.azure.com> → „Trusted Signing Accounts"
   → **Erstellen**. Region Europa (West Europe), Tarif **Basic** (ca. 10 $/Monat).
2. Im Account → **Identity validation** → **Organization** anlegen:
   Cogswell IT mit Anschrift, Handelsregister-Nummer und einer Mailadresse auf
   der eigenen Domain. Microsoft prüft das; das dauert meist 1–5 Werktage.
   Wichtig: Die Firma muss seit mindestens drei Jahren nachweisbar bestehen.
3. Nach der Freigabe → **Certificate profiles** → **Erstellen**,
   Typ „Public Trust", die geprüfte Identität auswählen. Namen merken.

## 2. Zugang für den Build anlegen (du)

Im Azure-Portal → **Microsoft Entra ID** → **App-Registrierungen** → **Neu**:

1. Name z. B. `supportme-build`. Nach dem Anlegen notieren:
   **Anwendungs-ID (Client)** und **Verzeichnis-ID (Mandant)**.
2. **Zertifikate & Geheimnisse** → **Neuer geheimer Clientschlüssel** →
   Wert sofort kopieren (wird nur einmal angezeigt).
3. Zurück im Trusted-Signing-Account → **Zugriffssteuerung (IAM)** →
   **Rollenzuweisung hinzufügen** → Rolle **Trusted Signing Certificate
   Profile Signer** → die App `supportme-build` auswählen.

## 3. Secrets setzen (du, im Terminal)

Fünf Werte, keiner davon landet im Code:

```bash
gh secret set AZURE_TENANT_ID            -R joshua1701/cogswell-now   # Verzeichnis-ID
gh secret set AZURE_CLIENT_ID            -R joshua1701/cogswell-now   # Anwendungs-ID
gh secret set AZURE_CLIENT_SECRET        -R joshua1701/cogswell-now   # geheimer Clientschlüssel
gh secret set TRUSTED_SIGNING_ENDPOINT   -R joshua1701/cogswell-now   # z. B. https://weu.codesigning.azure.net
gh secret set TRUSTED_SIGNING_ACCOUNT    -R joshua1701/cogswell-now   # Name des Trusted-Signing-Accounts
gh secret set TRUSTED_SIGNING_PROFILE    -R joshua1701/cogswell-now   # Name des Zertifikatsprofils
```

Jeder Befehl fragt den Wert anschließend ab; nichts steht in der Befehlszeile
und nichts im Verlauf.

Den Endpunkt zeigt das Azure-Portal im Trusted-Signing-Account an
(„Account URI"). Für West Europe ist das `https://weu.codesigning.azure.net`.

## 4. Danach

Build neu starten:

```bash
gh workflow run "Support.me Release" -R joshua1701/cogswell-now --ref cogswell-1.4.9
```

Der Schritt „Signatur prüfen" bricht ab, wenn etwas nicht signiert wurde —
ein grüner Build heißt also: Die Dateien sind wirklich signiert.

## Was die Signatur bewirkt

* Der Download läuft ohne Warnung durch.
* Beim Start steht statt „Unbekannter Herausgeber" der Firmenname.
* Die Signatur ist mit einem Zeitstempel versehen: Sie bleibt gültig, auch
  wenn das Zertifikat später ausläuft.
