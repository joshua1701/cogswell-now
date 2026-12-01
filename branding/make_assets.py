#!/usr/bin/env python3
"""Erzeugt alle Icons und Logos für Cogswell Support.

Aufruf:  python3 branding/make_assets.py [schriftdatei]
Ergebnis: branding/assets/<zielpfad im Repo> — apply.py kopiert von dort.

Die Marke wird hier geometrisch gezeichnet (Entwurf H1): das sechseckige
Cogswell-C in Cyan auf Ink, darin ein weißer Mauszeiger. Koordinaten im
120er-Raster, gezeichnet mit 4-facher Überabtastung.
"""
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
FONT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, 'source', 'wordmark-font.ttf')
OUT = os.path.join(HIER, 'assets')

NAME = 'Cogswell Support'
INK = (25, 28, 31, 255)          # #191c1f — Kachelgrund
CYAN = (0, 184, 255, 255)        # #00B8FF — Cogswell-Logo
WEISS = (255, 255, 255, 255)
SCHWARZ = (0, 0, 0, 255)

ZEIGER = [(52, 42), (52, 79), (60.5, 71.5), (66.5, 84.5), (73, 81.5), (67, 68.5), (78.5, 68.5)]


def hexagon(r, cx=60, cy=60):
    from math import cos, sin, radians
    return [(cx + r * cos(radians(a)), cy - r * sin(radians(a))) for a in (90, 30, -30, -90, -150, 150)]


def c_maske(s):
    """Sechseckiges C (Band 12 breit, Mittellinie r=40, rechts offen) als Maske."""
    k = s / 120
    m = Image.new('L', (s, s), 0)
    d = ImageDraw.Draw(m)
    d.polygon([(x * k, y * k) for x, y in hexagon(46)], fill=255)
    d.polygon([(x * k, y * k) for x, y in hexagon(34)], fill=0)
    # Öffnung: rechtwinklig abgeschnittene Arme an den rechten Ecken
    d.polygon([(x * k, y * k) for x, y in [(83.05, 60), (194.6, -133.2), (400, -133.2), (400, 60)]], fill=0)
    d.polygon([(x * k, y * k) for x, y in [(83.05, 60), (400, 60), (400, 253.2), (194.6, 253.2)]], fill=0)
    return m


def zeiger_maske(s):
    k = s / 120
    m = Image.new('L', (s, s), 0)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in ZEIGER], fill=255)
    return m


def marke(groesse, c_farbe=CYAN, z_farbe=WEISS, zoom=1.0):
    """Marke ohne Grund. zoom > 1 vergrößert sie innerhalb der Fläche."""
    s = groesse * 4
    bild = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    for maske, farbe in ((c_maske(s), c_farbe), (zeiger_maske(s), z_farbe)):
        bild.paste(Image.new('RGBA', (s, s), farbe), (0, 0), maske)
    if zoom != 1.0:
        g = int(s * zoom)
        bild = bild.resize((g, g), Image.LANCZOS)
        neu = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        neu.paste(bild, ((s - g) // 2, (s - g) // 2), bild)
        bild = neu
    return bild.resize((groesse, groesse), Image.LANCZOS)


def kachel(groesse, rand=0.0, radius=0.225, form='rund'):
    """App-Icon: Ink-Kachel mit Marke (macOS/Linux/Windows/Android)."""
    s = groesse * 4
    bild = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    innen = int(s * (1 - 2 * rand))
    off = (s - innen) // 2
    maske = Image.new('L', (innen, innen), 0)
    d = ImageDraw.Draw(maske)
    if form == 'kreis':
        d.ellipse([0, 0, innen - 1, innen - 1], fill=255)
    else:
        d.rounded_rectangle([0, 0, innen - 1, innen - 1], radius=int(innen * radius), fill=255)
    grund = Image.new('RGBA', (innen, innen), INK)
    bild.paste(grund, (off, off), maske)
    # Im Kreis etwas kleiner, damit die Ecken des C nicht anstoßen
    m = marke(innen, zoom=0.9 if form == 'kreis' else 1.0)
    bild.paste(m, (off, off), m)
    return bild.resize((groesse, groesse), Image.LANCZOS)


def silhouette(groesse, farbe, zoom=1.0):
    return marke(groesse, farbe, farbe, zoom)


def wortmarke(text_farbe, hoehe=120, breite=600):
    """Icon + Schriftzug für den Kopf der App (max. 300 × 60 @2x)."""
    bild = Image.new('RGBA', (breite, hoehe), (0, 0, 0, 0))
    s = int(hoehe * 0.82)
    icon = kachel(s)
    bild.paste(icon, (0, (hoehe - s) // 2), icon)
    schrift = ImageFont.truetype(FONT, int(hoehe * 0.36))
    d = ImageDraw.Draw(bild)
    x = s + int(hoehe * 0.18)
    _, oben, _, unten = d.textbbox((0, 0), NAME, font=schrift)
    y = (hoehe - (unten - oben)) // 2 - oben
    d.text((x, y), NAME, font=schrift, fill=text_farbe)
    rechts = x + d.textbbox((0, 0), NAME, font=schrift)[2]
    return bild.crop((0, 0, min(breite, rechts + 4), hoehe))


def dmg_hintergrund():
    """Installationsfenster macOS (800 × 400): heller Grund, Hinweis, Pfeil."""
    b, h, f = 800, 400, 2
    bild = Image.new('RGBA', (b * f, h * f), (244, 244, 244, 255))
    d = ImageDraw.Draw(bild)
    # Pfeil von der App (x 200) zum Programme-Ordner (x 600), Höhe der Icons
    y = 190 * f
    d.line([(290 * f, y), (505 * f, y)], fill=(201, 201, 205, 255), width=3 * f)
    d.polygon([(518 * f, y), (500 * f, y - 10 * f), (500 * f, y + 10 * f)], fill=(201, 201, 205, 255))
    titel = ImageFont.truetype(FONT, 22 * f)
    klein = ImageFont.truetype(FONT, 14 * f)
    for text, schrift, farbe, yy in (('Cogswell Support installieren', titel, INK, 44),
                                      ('Ziehe das Symbol in den Ordner „Programme“.', klein, (80, 90, 99, 255), 78)):
        w = d.textbbox((0, 0), text, font=schrift)[2]
        d.text(((b * f - w) // 2, yy * f), text, font=schrift, fill=farbe)
    fuss = 'Cogswell IT · Fernwartung'
    w = d.textbbox((0, 0), fuss, font=klein)[2]
    d.text(((b * f - w) // 2, 352 * f), fuss, font=klein, fill=(121, 130, 138, 255))
    return bild.resize((b, h), Image.LANCZOS)


def ziel(pfad):
    voll = os.path.join(OUT, pfad)
    os.makedirs(os.path.dirname(voll), exist_ok=True)
    return voll


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)

    # ── Allgemeine App-Icons (res/) ──
    kachel(1024).save(ziel('res/icon.png'))
    mac = kachel(1024, rand=0.098, radius=0.2237)     # Apple-Rand ca. 10 %
    mac.save(ziel('res/mac-icon.png'))
    for g, n in [(32, '32x32'), (64, '64x64'), (128, '128x128'), (256, '128x128@2x')]:
        kachel(g).save(ziel(f'res/{n}.png'))
    groessen = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    ico = kachel(256)
    ico.save(ziel('res/icon.ico'), sizes=groessen)
    ico.save(ziel('flutter/windows/runner/resources/app_icon.ico'), sizes=groessen)

    # ── Tray / Menüleiste ──
    kachel(64, radius=0.2).save(ziel('res/tray-icon.ico'), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64)])
    silhouette(48, SCHWARZ, zoom=1.15).save(ziel('res/mac-tray-light-x2.png'))
    silhouette(48, WEISS, zoom=1.15).save(ziel('res/mac-tray-dark-x2.png'))

    # ── macOS .icns ──
    with tempfile.TemporaryDirectory() as tmp:
        iconset = os.path.join(tmp, 'AppIcon.iconset')
        os.makedirs(iconset)
        for g in (16, 32, 128, 256, 512):
            mac.resize((g, g), Image.LANCZOS).save(os.path.join(iconset, f'icon_{g}x{g}.png'))
            mac.resize((g * 2, g * 2), Image.LANCZOS).save(os.path.join(iconset, f'icon_{g}x{g}@2x.png'))
        subprocess.run(['iconutil', '-c', 'icns', iconset, '-o', ziel('flutter/macos/Runner/AppIcon.icns')], check=True)

    # ── Flutter-Assets: Icon + Logo im Kopf der App ──
    kachel(512).save(ziel('flutter/assets/icon.png'))
    wortmarke(INK).save(ziel('flutter/assets/logo_light.png'))
    wortmarke(INK).save(ziel('flutter/assets/logo.png'))
    wortmarke(WEISS).save(ziel('flutter/assets/logo_dark.png'))

    # ── Android ──
    dichten = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
    for d, f in dichten.items():
        basis = f'flutter/android/app/src/main/res/mipmap-{d}'
        kachel(int(48 * f), radius=0.2).save(ziel(f'{basis}/ic_launcher.png'))
        kachel(int(48 * f), form='kreis').save(ziel(f'{basis}/ic_launcher_round.png'))
        # Adaptive Icon: 108 dp, sichtbare Zone 66 dp → Marke ca. 58 % der Fläche;
        # Grund kommt aus ic_launcher_background (Ink, per apply.py)
        marke(int(108 * f), zoom=0.75).save(ziel(f'{basis}/ic_launcher_foreground.png'))
        # Benachrichtigungs-Icon: weiße Silhouette
        silhouette(int(24 * f), WEISS, zoom=1.1).save(ziel(f'{basis}/ic_stat_logo.png'))

    # ── macOS-Installationsfenster ──
    dmg_hintergrund().save(ziel('res/dmg-hintergrund.png'))

    print('Assets erzeugt in', OUT)


if __name__ == '__main__':
    main()
