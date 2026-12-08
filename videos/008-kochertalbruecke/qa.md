# Prüfbericht – 008-kochertalbruecke (2026-12-08)

## 1. Technik (automatisch, engine/qa.py)
- [x] OK: Länge 10:04 (Minimum 8:00)
- [x] OK: Bild 1920x1080
- [x] OK: Tonspur vorhanden
- [x] OK: Lautheit -14.2 LUFS (Ziel -14 ±2,5)
- [x] OK: Spitzenpegel -1.8 dBFS (max. −0,5)
- [x] OK: Schwarzbilder mitten im Video: keine
- [x] OK: Standbild-Stellen (≥4 s ohne Bewegung): 0 
- [x] OK: Dateigröße 629 MB (Info – Upload-Kopie muss < 299 MB sein)
- [x] Kontaktbogen `qa_frames.jpg` angesehen: keine abgeschnittene Schrift; unpassender Pixabay-Clip (Wüstenstraße, 5:47) ersetzt. Schwarzbild-Scan aller 3.637 Renderbilder: Nachtfahrt (Kamera im Gelände) neu gerendert, 1 Einzelbild ersetzt.
- [x] Motion-Clips: 17 (Pflicht ≥ 8), Kontaktbogen geprüft. Pixabay-Clips: 7 (≤ 1/min).
- [x] Bild-Drehbuch: `engine/bilddrehbuch.py` 0 Fehler, 137 Einstellungen, 13,8 Ereignisse/Min.
- [x] Hook: Thema in 0–5 s gesagt und gezeigt („Das ist die höchste Brücke Deutschlands“ + Brücke im Bild), offene Frage bis 15 s („Jede, bis auf eine“ bei ~0:27; Teaser „Höher als jeder Kirchturm“ bei 0:05), Versprechen in h5 („Wir bauen sie nach. Pfeiler für Pfeiler“), Titelkarte bei 0:48 (Regel 30–45 s, knapp drüber).
- [x] 60-%-Check: keine Stelle > 20 s ohne neue Bewegung/Enthüllung/Frage (Drehbuch max. 6 s ohne Ereignis).

## Ton (doku-ohren)
- earshot critique gegen doku_profil: **launch-grade, 22/23, 0 critical, 0 major** (1. Durchlauf: Schluss 2,9 LU zu leise → Schluss-Akzent Kapitel-Sound auf Treffer-Bus, Musik +9 dB am Ende, Ausblendung 0,3 s statt 1,2 s).
- sk.py check: 119 Schnitte, 98 % mit Geräusch innerhalb 100 ms, 2 ohne Treffer (3:06, bewusst ruhig). Bildbogen qa_sound/sheet.png.
- Musik unter Sprache an 8 Stellen gemessen (pyloudnorm, Stimme vs. Musik-Stem): 17,9 – 26,9 dB (Ziel ≥ 16).
- Effekte 7,5/Min (Ziel ~6, Laser-Schleifen auf 35 s Abstand reduziert); Kapitel-Sound industrial_electromagnetic_launcher_01 genau einmal je Karte + Schluss-Akzent. Musik je Kapitel ein Track: Hook coldopen_tension, 1 aufbau_zeitraffer, 2 werkhalle_puls, 3 praezision_ticken, 4 werkhalle_puls, 5 coldopen_tension, 6 industrial_drive, 7 aufbau_zeitraffer.
- Sound-Casting Gemini (gemini-3-flash-preview, 3 Runden): 14 Rollen PREMIUM; Werkhallen-Atmo alle CHEAP → vorhandenes amb_factory.
- Gemini hört Vorschau 0:00–2:30: **PREMIUM** (Stimme 10/10, Musik 9/10, Geräusche 8/10). Umgesetzt: Lkw-Vorbeifahrt lauter, Beton +2 dB.

## Neue Sounds (Freesound)
| Rolle | Datei | Urheber | Quelle | Lizenz |
|---|---|---|---|---|
| a_wind | 210523_1598_FR_StrongWind.wav | kevp888 | freesound.org/s/573289 | CC BY 4.0 |
| a_verkehr | R20-09-Distant Highway.wav | craigsmith | freesound.org/s/479563 | CC0 |
| e_lkw | Renault Master F3500 dCi135 Exterior Passby Slow Speed Low RPM Mono Follow.wav | Soundholder | freesound.org/s/425850 | CC BY 3.0 |
| a_tal | The sound of a babbling brook | hoshisato | freesound.org/s/853672 | CC0 |
| a_kran | Machine/Mech | Rickplayer | freesound.org/s/531420 | CC0 |
| e_hydraulik | Machine_Manual_Pallet_Jack_Lift_Mechanism_Sequence_Stereo | Nox_Sound | freesound.org/s/877387 | CC0 |
| e_spreng | Muffled Distant Explosion | NenadSimic | freesound.org/s/149966 | CC0 |
| e_einsturz | building_collapse05_loud.wav | onteca | freesound.org/s/197775 | CC BY 3.0 |
| a_nacht | car_pass_01_070812.wav | volivieri | freesound.org/s/39010 | CC BY 4.0 |
| e_fuge | Car Going Over Bridge Joints | ibiles1 | freesound.org/s/508058 | CC0 |
| a_innen | TUNNELL.WAV | lollosound | freesound.org/s/386997 | CC0 |
| e_seil | toy ratchet.wav | monotraum | freesound.org/s/376195 | CC0 |
| e_beton | Concrete Mixer | Breviceps | freesound.org/s/464647 | CC0 |
| a_baustelle | Building site interior ambience  | peridactyloptrix | freesound.org/s/221922 | CC0 |
| a_halle | amb_factory | Meisterwerk-Bestand | mw-work/sfx | Bestand |

## 2. Fakten
- Sprechtext: unabhängiger Faktencheck vor dem Einsprechen → 7 Korrekturen (faktencheck_skript.md): Leonhardt „entworfen“ statt „gebaut“, Millau-Rekord, Schalung ohne „Stahl und Holz“, Sondervorschlag Wayss & Freytag (Kausalität gestrichen), Prüfregel bundesweit, 2026 Übergänge instand gesetzt (nicht neu), Baustart „frühestens 2031“.
- Einblendungen/Titel/Thumbnails/Beschreibung: zweiter Faktencheck (faktencheck_einblendungen.md) → 3 Fehler + 8 Grenzfälle korrigiert (Maßlinien für Höhen → Typenschild/Callout, „BUND 2022“ → BMDV, „über 4.000“, „bis zu“ 28 Pressen / 138 m, Millau eröffnet 2004, Leonhardt „maßgeblich beteiligt“, „FERTIG 1979“, „gerettet statt gesprengt“ aus der Beschreibung genommen, Titel 4 entschärft).
- Weggelassen (Empfehlung Recherche): Suizide vor dem Schutzgitter 1990.

## 3. Recht
- Nur belegte Tatsachen zu Firmen (Züblin/Dywidag/Wayss & Freytag, Leonhard Weiss nicht genannt), keine Logos, keine echten Personen im Bild. Rahmede: belegte Daten (Sperrung 12/2021, Sprengung 7.5.2023).
- Thumbnail „UND SIE BLEIBT?!“ gedeckt durch Planfeststellung (Neubau sämtlicher Brücken mit Ausnahme der Kochertalbrücke).

## 4. Lizenzen + YouTube
- Stimme: ElevenLabs (Harrison) über Higgsfield. Musik: eigene Tracks (assets/music, LIZENZEN.md). Effekte: Bestand + Freesound (Tabelle oben, CC-BY-Namen in der Beschreibung).
- Pixabay-Videos 35970, 40812, 42483, 3522, 247587, 46010, 18083 – Pixabay Content License (keine Marken/Logos erkennbar; 70856 Wüstenstraße wegen Unpassendheit ersetzt).
- 3D: eigene Blender-Szenen (prozedurale Materialien, keine externen Modelle). Schriften Inter (OFL).
- KI-Kennzeichnung: Stimme KI; 3D-Bilder sind erkennbar animiert, keine realistisch wirkenden KI-Aufnahmen → „Veränderte oder synthetische Inhalte“: Nein (Laurin entscheidet).
