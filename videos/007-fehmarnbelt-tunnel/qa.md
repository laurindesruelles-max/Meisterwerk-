# Prüfbericht – 007-fehmarnbelt-tunnel (2026-12-06)

## 1. Technik (automatisch, engine/qa.py)
- [x] OK: Länge 10:25 (Minimum 8:00)
- [x] OK: Bild 1920x1080
- [x] OK: Tonspur vorhanden
- [x] OK: Lautheit -14.0 LUFS (Ziel -14 ±2,5)
- [x] OK: Spitzenpegel -1.3 dBFS (max. −0,5)
- [x] OK: Schwarzbilder mitten im Video: keine (erster Durchlauf fand 2 Stellen: Kamera in Grabenböschung bzw. durch Hallenwand → 4 Shots neu gerendert)
- [x] OK: Standbild-Stellen (≥4 s ohne Bewegung): 0
- [x] Upload-Kopie 272 MB (< 299 MB)
- [x] Kontaktbogen `qa_frames.jpg` angesehen: keine abgeschnittene Schrift, keine leeren Folien. Titelkarte war abgeschnitten → Schrift passt sich jetzt automatisch an.
- [x] Motion-Clips: 20 (Pflicht ≥ 8), alle Kontaktbögen geprüft; 3 Karten neu gezoomt (Beschriftungen überlappten).
- [x] Bild-Drehbuch: `engine/bilddrehbuch.py` 0 Fehler, 132 Einstellungen, 12,9 Ereignisse/Min.
- [x] Hook: Thema in den ersten 5 s gezeigt und gesagt („Das ist ein Stück Tunnel … und es schwimmt“), offene Frage bis 15 s („Dort soll es versinken … auf einen halben Zentimeter genau“), Versprechen in h5. **Abweichung:** Titelkarte erst bei 0:51 (Regel 30–45 s).
- [x] 60-%-Check: keine Stelle > 20 s ohne neue Bewegung/Enthüllung/Frage (Drehbuch-Prüfung max. 6 s ohne Ereignis).

## Ton (doku-ohren)
- earshot critique gegen doku_profil: **launch-grade, 22/23, 0 critical, 0 major** (1 minor: fast Mono). Erster Durchlauf: lautester Moment nur +2,4 LU → Titelkarte als Höhepunkt (+24 dB Musik-Akzent, Kapitel-Sound lauter), Limiter 0,78 → +4,2 LU.
- sk.py check: 147 Schnitte, 93 % mit Geräusch-Einsatz innerhalb 100 ms, 6 ohne Treffer (bewusst ruhig). Bildbogen `qa_sound/sheet.png`.
- Musik unter Sprache an 7 Stellen gemessen (pyloudnorm, Stimme vs. Musik-Stem): 17,0 – 23,3 dB (Ziel ≥ 16). industrial_drive (Kap. 3) dafür −2,5 dB.
- Effekte 6,9/Min; Kapitel-Sound industrial_electromagnetic_launcher_01 genau einmal je Karte; Musik je Kapitel ein Track (Hook coldopen_tension, 1 aufbau_zeitraffer, 2 werkhalle_puls, 3 industrial_drive, 4 praezision_ticken, 5 coldopen_tension, 6 aufbau_zeitraffer).
- Sound-Casting Gemini (gemini-3-flash-preview, 4 Runden, cast_g1–g4): 13 Rollen PREMIUM besetzt; OK/CHEAP verworfen (u. a. Hydraulik, Betonmischer, Strom-aus, Ankerkette).
- Gemini hört Vorschau 0:00–2:30: **PREMIUM** (Stimme PREMIUM, Ducking sauber). Hinweise: Schlepper-Motor etwas „stock“, Bagger 1:25 etwas videospielhaft – nicht geändert.
- Aussprache-Check Gemini: Rødby („Rödbü“), Ivy, GINA, EU, Eiffeltürme korrekt.

## 2. Fakten (unabhängige Faktenchecks durch separate Agenten)
**Sprechtext (vor dem Einsprechen):** 11 Punkte korrigiert:
| Block | Vorher | Problem | Nachher |
|---|---|---|---|
| 102 | „Statt einer Brücke wird es ein Tunnel“ (2008) | 2008 war eine Brücke geplant, Tunnel erst 2010/11 | „Geplant ist zuerst eine Brücke. Zwei Jahre später fällt die Wahl auf einen Tunnel.“ |
| h5 | schwerer als zehn Eiffeltürme | nur Eisengerüst 7.300 t | „sieben Eiffeltürme“ (gesamt ≈ 10.100 t) |
| 401 | Ballasttanks mit Wasser | für Fehmarn nicht belegt; belegt: ≈ 4.500 t Ballastbeton | Ballastbeton |
| 506 | „zwei Jahre hinter dem Plan“ | veraltet (Mai 2026: Eröffnung in 2 Etappen) | „Autos frühestens 2032, die Bahn noch später“ |
| 409 | 40 m unter dem Meer | gilt nur maximal | „bis zu vierzig Meter“ |
| 501 | fünf Jahre nach Baubeginn auf See | ungenau | „knapp fünf Jahre nach Beginn der Baggerarbeiten“ |
| 507 | Kosten/Finanzierung | Preisstand + EU fehlten | „zu Preisen von 2015 … gut 1 Mrd. von der EU“ |
| 603 | Brücken bei Odense | geografisch falsch | „über Fünen und Jütland“ |
| 207 | „fest verbunden“ | Segmentfugen sind abgedichtete Fugen | „angeschlossen über eine abgedichtete Fuge“ |
| 503 | „mehrere Tage still“ | Erdarbeiten liefen weiter | „große Teile der Baustelle stehen tagelang still“ |
| 305 | „nach einer Stadt“ | auch Orte/Regionen | „nach einem Ort“ |
Bestätigt u. a.: 217 m, 73.000 t (Femern: über 73.500 t), 89 Elemente (79+10), 18 km, längster Absenktunnel, 15 Mio. m³ = 6 Cheops-Pyramiden, 70-t-Findling, 300 ha, Fischzäune 4700–900 v. Chr., 3 Hallen/6 Linien, 9 Abschnitte à 24 m, 3.000 m³/>8.000 t, >10.000 t Schalung/12 Schiffe/>250 Lkw, 5 Schlepper + IVY, 14 h, halber Zentimeter (Zitat Sund & Bælt), 7. Mai 2026, 4 Elemente/868 m bis 28.09., Cyberangriff 12.10., GINA-Schaden 13.11., Fehmarnsundtunnel bis 2035, 10/7 Min., 2,5 statt 5 h, Öresund 20 Elemente.

**Einblendungen/Grafiken/Titel/Thumbnails (nach dem Schnitt):** 10 Punkte korrigiert: Thumbnail 2 „7 MRD. € IM MEER VERSENKT?!“ (irreführend) → „AUF 0,5 CM GENAU VERSENKT?!“; Titel 4 → „Warum Dänemark 7 Milliarden Euro unter die Ostsee legt“; Flip „FRÜHESTENS 2032 / STRASSE · DIE BAHN NOCH SPÄTER“; „AUFTRIEB = GEWICHT DES VERDRÄNGTEN WASSERS“; „SPEZIALELEMENT · L × B × H“; Karten-Pin „RØDBYHAVN“ statt Rødby (+ Koordinaten); Sund-Label „SUNDTUNNEL: BUND RECHNET MIT 2035“; „AUF 0,5 cm GENAU“ statt „± 0,5 cm“; „ZEITWEISE 2.000+ MENSCHEN“.
- [x] Jede Zahl, jedes Datum, jeder Name geprüft; alles Unbelegte geändert. Quellen: `quellen.md` + Beschreibung.

## 3. Recht (keine Rechtsberatung – Sorgfaltsprüfung)
- [x] Firmen (Femern, FLC, Boskalis) nur mit belegten Tatsachen; Cyberangriff und GINA-Schaden nach Pressemitteilungen; keine Schuldzuweisung.
- [x] Keine Personen im Bild, keine echten Fotos.
- [x] Keine Logos/Marken im Bild; Pixabay-Clips ohne Marken (Fähre, Strand, Schlepper, Unterwasser, Zug, Betonpumpe, Schweißen – vor Einbau angesehen).
- [x] Titel/Thumbnails versprechen nichts Unbelegtes (nach Korrektur Thumbnail 2/Titel 4).

## 4. Lizenzen
| Material | Quelle | Lizenz |
|---|---|---|
| Sprecherstimme | ElevenLabs v4 (Harrison) über Higgsfield | Higgsfield-Abo |
| Musik | assets/music (eigene Meisterwerk-Tracks, LIZENZEN.md) | eigen |
| Kapitel-Sound, text_click, Laser-Schleifen, reveal_impact | sound-bibliothek | CC0 |
| a_meer (Freesound 372181, amholma), a_schlepper (253606, monotraum), a_bagger (160679, antique98), a_pumpe (628354, Urkki69), a_tunnel (563289, Cinetony), e_kies (567249, iwanPlays), e_steine (336023, adamgryu), a_winde (683806, mpuffenbarger), a_kran (340633, mickyman5000), a_halle (amb_factory) | Freesound / assets | CC0 |
| a_sturm (Freesound 347707, desdur), a_unterwasser (706096, kevp888), a_zug (328114, InspectorJ) | Freesound | CC BY 4.0 – Namensnennung in der Beschreibung |
| Echte Clips | Pixabay 34509, 219437, 252918, 37712, 15954, 41826, 12543 | Pixabay Content License |
| 3D | eigene Blender-Szenen, prozedurale Materialien | eigen |
| Karten | world-atlas (Natural Earth) | gemeinfrei |
| Schriften | Inter | SIL OFL |
- [x] Kein fremdes Material außer den gelisteten Quellen.

## 5. YouTube
- [x] Keine realistisch wirkenden KI-Bilder (stilisierte 3D-Animation) → „Veränderte oder synthetische Inhalte“: Nein nötig. KI-Stimme in der Beschreibung genannt.
- [x] Beschreibung: Quellen, Kapitel, Kommentar-Frage, Abo/Glocke, Lizenzen; keine < oder > Zeichen.
- [x] Werbefreundlich.

## Ergebnis: alles OK · YouTube-Entwurf für Mo 07.12.2026 18:00 angelegt, wartet auf Laurins „ja“
