# Windows-Signatur einrichten (Azure Artifact Signing)

Warum: Ohne Signatur warnt Windows bei jedem Download („wird häufig nicht
heruntergeladen") und bei jedem Start („Der Computer wurde durch Windows
geschützt"). Der Ruf einer unsignierten Datei baut sich nie auf — jede neue
Version fängt wieder bei null an.

Der Build ist vorbereitet: Sobald die fünf Secrets gesetzt sind, signiert er
die Programmdateien, die Download-EXE und das MSI und prüft die Signatur
anschließend selbst. Fehlen die Secrets, läuft alles wie bisher weiter.

## 1. Bei Microsoft einrichten (einmalig)

0. **Wichtig:** Microsoft hat den Dienst umbenannt. Er hieß „Trusted Signing"
   und heißt jetzt **Artifact Signing**. Unter dem alten Namen findest du im
   Portal nichts.

1. Erst den Dienst für dein Abonnement freischalten:
   Azure-Portal → **Abonnements** → dein Abonnement → **Ressourcenanbieter**
   → in der Liste `Microsoft.CodeSigning` suchen → **Registrieren**.
   Ohne diesen Schritt taucht der Dienst in der Suche nicht auf.

2. Azure-Portal → oben nach **Artifact Signing Accounts** suchen →
   **Erstellen**. Region **West Europe** (Endpunkt dann
   `https://weu.codesigning.azure.net`), Tarif **Basic** (ca. 10 $/Monat).
   Der Kontoname muss weltweit eindeutig sein, 3–24 Zeichen, Beginn mit
   einem Buchstaben, z. B. `cogswellsigning`.
3. Im Konto → **Identity validations** → **Organization** → **New Identity**
   → **Public** anlegen:
   Cogswell IT mit Anschrift, Handelsregister-Nummer und einer Mailadresse auf
   der eigenen Domain. Microsoft prüft das; das dauert meist 1–5 Werktage.
   Wichtig: Die Firma muss seit mindestens drei Jahren nachweisbar bestehen.
   Gebraucht werden: Firmenname laut Handelsregister, Anschrift, Webseite,
   Handelsregister-Nummer und zwei Mailadressen auf der eigenen Domain.
   Zusätzlich musst du dich persönlich per Ausweis über die Microsoft-
   Authenticator-App ausweisen. Dauer: 1 bis 20 Werktage.

4. Nach der Freigabe → **Certificate profiles** → **Create** →
   Typ **Public Trust**, die geprüfte Identität auswählen. Namen merken.

## 2. Zugang für den Build anlegen (du)

Im Azure-Portal → **Microsoft Entra ID** → **App-Registrierungen** → **Neu**:

1. Name z. B. `cogswell-support-build`. Nach dem Anlegen notieren:
   **Anwendungs-ID (Client)** und **Verzeichnis-ID (Mandant)**.
2. **Zertifikate & Geheimnisse** → **Neuer geheimer Clientschlüssel** →
   Wert sofort kopieren (wird nur einmal angezeigt).
3. Zurück im Artifact-Signing-Konto → **Zugriffssteuerung (IAM)** →
   **Rollenzuweisung hinzufügen** → Rolle **Artifact Signing Certificate
   Profile Signer** → die App `cogswell-support-build` auswählen.

## 3. Secrets setzen (du, im Terminal)

Fünf Werte, keiner davon landet im Code:

```bash
gh secret set AZURE_TENANT_ID            -R joshua1701/cogswell-now   # Verzeichnis-ID
gh secret set AZURE_CLIENT_ID            -R joshua1701/cogswell-now   # Anwendungs-ID
gh secret set AZURE_CLIENT_SECRET        -R joshua1701/cogswell-now   # geheimer Clientschlüssel
gh secret set TRUSTED_SIGNING_ENDPOINT   -R joshua1701/cogswell-now   # https://weu.codesigning.azure.net
gh secret set TRUSTED_SIGNING_ACCOUNT    -R joshua1701/cogswell-now   # Name des Artifact-Signing-Kontos
gh secret set TRUSTED_SIGNING_PROFILE    -R joshua1701/cogswell-now   # Name des Zertifikatsprofils
```

Jeder Befehl fragt den Wert anschließend ab; nichts steht in der Befehlszeile
und nichts im Verlauf.

Den Endpunkt zeigt das Portal im Konto unter „Account URI". Für West Europe
ist das `https://weu.codesigning.azure.net`.

## 4. Danach

Build neu starten:

```bash
gh workflow run "Cogswell Support Release" -R joshua1701/cogswell-now --ref cogswell-1.5.3
```

Der Schritt „Signatur prüfen" bricht ab, wenn etwas nicht signiert wurde —
ein grüner Build heißt also: Die Dateien sind wirklich signiert.

## Was die Signatur bewirkt

* Der Download läuft ohne Warnung durch.
* Beim Start steht statt „Unbekannter Herausgeber" der Firmenname.
* Die Signatur ist mit einem Zeitstempel versehen: Sie bleibt gültig, auch
  wenn das Zertifikat später ausläuft.
