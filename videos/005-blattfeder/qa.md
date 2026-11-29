# Prüfbericht – 005-blattfeder (2026-11-29)

## 0. Hook, Bild-Drehbuch, 60-%-Check
- Thema: „Diese Stahlplatte ist tausend Grad heiß … ist sie eine Blattfeder und trägt einen Lkw“ in 0–6 s gesagt; glühende Stahlplatte im ersten Bild (Thumbnail-Motiv glühende Feder) ✓
- Offene Frage: „Wie also baut man ein Stück Metall, das sich eine Million Mal verbiegen lässt?“ bei ≈ 22 s – Ziel ≤ 15 s verfehlt (davor Eskalationstreppe Schlagloch → Tausende Male am Tag → 1 Mio. im Prüfstand)
- Versprechen: „Am Ende weißt du, warum dieser Kugelhagel sie um ein Vielfaches länger leben lässt“ ✓
- Hook-Länge bis Titelkarte: 52 s (122 Wörter) – 7 s über Ziel 45 s
- Rahmen: glühende Platte (0:00) kehrt bei ≈ 9:58 als fertige schwarze Feder an derselben Stelle zurück ✓; Lkw über Bodenwelle (Hook) kehrt in 507 und 608 zurück ✓
- Bild-Drehbuch `bilddrehbuch.json`: engine/bilddrehbuch.py → **0 Fehler**, 131 Einstellungen, 12,5 Ereignisse/Min (Warnungen: Einstellungen 6–7,7 s mit Kamerafahrt; dreimal Callout hintereinander)
- Rehook am Kapitelende (108, 208, 311, 411, 507) ✓; Auflösung Kugelhagel in Kapitel 4 ✓
- Fun-Facts: Holz zwischen Blättern, Elliott 1804, 15 t an 1 cm², GFK 18 statt 67 kg, Corvette/Volvo, Messer aus Federn ✓
- Echte Clips (Pixabay, 2–3,5 s, 5 Stück): 27916 Ofenglut, 14276 Schmiedefeuer, 52888 Baustelle, 8357 Autobahn, 143326 Schmied – mit Grade/Vignette/Grain

## 1. Technik (automatisch, engine/qa.py)
- [x] OK: Länge 10:37 (Minimum 8:00)
- [x] OK: Bild 1920x1080
- [x] OK: Tonspur vorhanden
- [x] OK: Lautheit -14.1 LUFS (Ziel -14 ±2,5)
- [x] OK: Spitzenpegel -2.1 dBFS (max. −0,5)
- [x] OK: Schwarzbilder mitten im Video: keine
- [x] OK: Standbild-Stellen (≥4 s ohne Bewegung): 3 bei 248.7, 267.4, 547.0 s (Motion-Balken nach dem Einlaufen) – akzeptiert
- [x] Upload-Kopie 198 MB (crf 22)
- [x] Kontaktbogen `qa_frames.jpg` + Zwischen-Kontaktbögen angesehen. Behoben: Makro-Oberfläche (Boden auf Blockoberseite → schwarz; dann überbelichtet → neu mit Kratzern), Lkw-Feder hinter dem Rad (Cutaway), Kutschen-Match-Cut, Glut-Emission ≤ 1, box()-Größe ins Mesh (Skalierungs-Keyframes zerstörten Quader). Lkw-/Kutschen-Shots per Gamma aufgehellt.
- [x] Stimme Harrison, elevenlabs_v4, 59 Blöcke, Tempo 1,05; ASR-Abgleich (faster-whisper small): **95,4 %**
- [x] 2D-Motion-Graphics: 12 Clips (counter ×3, bars ×6, flow, stack, map, flip) – Pflicht ≥ 8 ✓

## 1b. Ton (doku-ohren)
- earshot critique (Profil fern/Simplicissimus/Netflix): **launch-grade – 23/23, 0 critical, 0 major** (zuerst 1 major „final moment −5,5 LU“ → Schluss-Akzent mit Kapitel-Sound + Musik +8 dB → behoben)
- sk.py check: −14,1 LUFS, TP −1,9 dBTP, 123 Schnitte, 94 % mit Onset ±100 ms
- Gemini (gemini-3-flash-preview): Vorschau 0–2:30 **PREMIUM**; Vollvideo **OK** (zweimal). Umgesetzt: Ofen-Atmo leiser + Hochpass, Ölbad mit Thud/Sub-Drop, Kugelhagel mit Einzelaufschlägen, Presse mit Treffer, Swell vor 410 raus, Schluss mit Audio-Logo, Reibung mit anderem Knarz-Sound. Offen: Kutsche „zu trocken“, Musik „überdramatisch“ (feste Kanalmusik), Atmo-Leere bei 8:48.
- Musik-Abstand zur Stimme (8-s-Fenster): 20 s 10,9 dB · 95 s 10,5 · 200 s 10,5 · 300 s 12,2 · 420 s 13,7 · 540 s 6,4 (Kapitelkarte, Musik ohne Stimme)
- Musik: ein Track je Kapitel ab Kapitelkarte, Ducking ~9 dB, Swells +5 dB (h4, 208, 305, 404, 507), Musikpausen vor 309 und 405 mit Treffer; Effekte ≈ 7,7/Min inkl. Kapitelkarten; Kapitel-Sound industrial_electromagnetic_launcher_01 je Kapitelkarte
### Sound-Casting (Gemini, 28.11.2026)
Runde 1: Kugelhagel fs842650 PREMIUM (genommen) · fs508990 OK · Lkw fs37929 PREMIUM (genommen) · fs257033 PREMIUM · Knarzen fs481787 PREMIUM (genommen) · fs610182 PREMIUM (Reibung) · Bruch fs518731 CHEAP · Kutsche fs191741 PREMIUM (genommen) · fs479797 OK
Runde 2: Bruch fs562198 OK · fs726486 PREMIUM (genommen) · fs877703 CHEAP · Säge fs188446 PREMIUM · Ofen fs390562 OK · fs395883 PREMIUM (genommen) · Stanze fs232598 CHEAP · Hydraulik fs866648 PREMIUM (als Stanzschlag) · fs708004 PREMIUM · Abschrecken fs541035 PREMIUM · fs194635 OK

## 2. Fakten (zwei unabhängige Agenten: Sprechtext vor dem Einsprechen, Einblendungen + Beschreibung nach dem Schnitt)
| Aussage | Quelle | stimmt? | Korrektur (umgesetzt) |
|---|---|---|---|
| Corvette „sitzt seit Jahrzehnten“ | Wikipedia Corvette leaf spring | nein | „saß jahrzehntelang“ |
| 30 % leichter „als Feder aus vielen Lagen“ | Schomäcker | teilweise | „als herkömmliche Trapezfeder“ |
| Zugseite = Unterseite | Mechanik | nein | „eine Seite, meist die Oberseite“ |
| „ein Versuch“ 250.000 vs. > 1 Mio. | Shot Peener 1982016 | teilweise | „steht in einem Fachartikel“ |
| Bahn: 1 Mio. für jede Feder | UIC 517 | teilweise | „Norm für neu entwickelte Blattfedern“ |
| > 1.500 N/mm² | Saarstahl | teilweise | „1.400 bis 1.700“ |
| Mo/V „Spuren“ | Saarstahl | nein | „kleine Zugaben“ |
| Lenker „der Luftbalg trägt“ | DBU | teilweise | „den Großteil der Last trägt der Luftbalg“ |
| 1,4 Mio. „entstehen“ | DBU (Bedarf) | teilweise | „werden gebraucht“; Einblendung „Bedarf … Auflieger/Anhänger“ |
| Einblendung „UM 1650“ | Wikipedia | nein | „MITTE 17. JH.“ |
| Einblendung „≈ 0,5 mm“ | Shot Peener 2022053 | teilweise | „≈ 0,6 mm“ |
| „≈ 15 t BIS ZUM BRUCH“ | Rechnung | teilweise | „Traglast bis zum Bruch · 1 cm² (≈ 150 kN)“, Maß „10 × 10 mm“ |
| „> 830 °C“ / Uhr 30 / 60 MIN | Saarstahl, Canara | teilweise | „830–860 °C“, „(etwa)“, „(ein Hersteller)“ |
| „BIS 32 t, beladen“ | StVZO § 34 | teilweise | „zulässig (StVZO)“ |
| Karte „LONDON 1804“ | Wikipedia/Grace's | teilweise | „1804 · PATENT“ |
| Balken Steifigkeit/Legierung/Gewicht | Rechnung/Saarstahl/Schomäcker | teilweise | „× steifer als 1 dünnes Blatt“, „Auswahl“, „laut Hersteller“, „ca.“ |
| doppelter Zähler 505 | – | – | Overlay-Zähler gestrichen |
| übrige (1.000 °C, 32 t, 8 t je Vorderachse, Elliott 1804, Kutschen Mitte 17. Jh., 27 : 3, 430–500 °C, 3× Setzen, GFK 18/67 kg, Volvo XC90, Messer) | Beschreibung | ja | – |
- Hinweis: „Londoner Kutschenbauer“ im Sprechtext nur knapp gedeckt (Firma in Westminster; Grace's nennt Surrey) – stehen gelassen.

## 3. Recht (Sorgfalt, keine Rechtsberatung)
- [x] Keine Logos; Lkw, Kutsche, Sportwagen generisch; Corvette/Volvo nur beschreibend; Hinweis „unabhängig produziert“ in der Beschreibung
- [x] Pixabay-Clips ohne erkennbare Marken (127958 mit Bagger-Logo und 33 Clydesdales verworfen); keine erkennbaren Gesichter
- [x] Personen: nur Obadiah Elliott (historisch, belegt)
- [x] Titel/Thumbnail versprechen nichts Unbelegtes

## 4. Lizenzen
| Material | Lizenz |
|---|---|
| Stimme | ElevenLabs v4 über Higgsfield |
| Musik | assets/music (eigene Tracks, LIZENZEN.md) |
| Sounds | Freesound CC0: 842650 heklei, 481787 Crinkem, 610182 holisoysilvi, 726486 JoMungus, 395883 jokallset, 866648 Andriejus · CC BY (in Beschreibung): 37929 THE_bizniss (3.0), 191741 Owl (4.0), 188446 dheming (4.0), 708004 Luan-Van-Den-Berg (4.0), 541035 Clearwavsound (3.0) · Lizenzen per Freesound-API geprüft · sound-bibliothek/assets/sfx |
| Echte Clips | Pixabay Content License: 27916, 14276, 52888, 8357, 143326 |
| 3D | eigene Blender-Szenen |
| Schrift | Inter (SIL OFL) |

## 5. YouTube
- [x] Keine KI-Bilder/-Clips → „Veränderte oder synthetische Inhalte“: Nein
- [x] Beschreibung mit Kapiteln, Kommentar-Frage, Abo/Glocke, Quellen; keine < oder > (erster Entwurf scheiterte an „> 1 Mio.“ → „über“)

## Ergebnis: Technik OK · Ton launch-grade · Fakten korrigiert · Entwurf geplant für Mo 30.11.2026 18:00 – wartet auf Laurins „ja“
