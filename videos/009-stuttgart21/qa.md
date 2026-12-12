# Prüfbericht – 009 Stuttgart 21 (12.12.2026)

## 1. Technik (engine/qa.py, FINAL.mp4)
- [x] Länge 10:32 (Minimum 8:00; Ziel 8:30–10:00 leicht überschritten – frühere Folgen 10–11 Min.)
- [x] 1920×1080, Tonspur, −14,1 LUFS, Spitzen −1,6 dBFS, keine Schwarzbilder, keine Standbild-Stellen
- [x] Kontaktbogen `qa_frames.jpg` + Callout-Bogen geprüft: abgeschnittene Texte (Balkenbeschriftung „Durchgangsbahnhof“, Callouts „Tunnel unter den Hügeln“, „Hauptsignale fallen weg“) gefunden und behoben
- [x] Upload-Kopie < 299 MB (CRF 21)
- [x] 22 Motion-Clips (Pflicht ≥ 8), 7 Pixabay-Clips (≤ 1/Min.)
- [x] Bild-Drehbuch (`engine/bilddrehbuch.py`): 134 Einstellungen, 12,9 Ereignisse/Min, 0 Fehler
- Hook: Thema im ersten Bild (Kelch-Halle) und erster Satz, Frage bei 0:37 („Wie baut man …?“), Titelkarte bei 0:51 (Regel 30–45 s: etwas zu lang)
- 60-%-Check: keine Stelle > 20 s ohne neues Bild-Ereignis (Drehbuch max. 6 s)

## 2. Ton
- earshot critique gegen doku_profil: **launch-grade, 22/23, 0 critical, 0 major** (minor: Stereobreite gering) → `qa_earshot.txt`
- Gemini (gemini-3-flash-preview) Vorschau 0:00–2:30: **PREMIUM**; umgesetzt: Titel-Musikspitze −2 dB, Wasser-Atmo leiser → `gemini_vorschau.txt`
- Musik unter Sprache (pyloudnorm, 6 Stellen): 17,5 / 19,4 / 19,3 / 25,4 / 19,3 / 18,9 dB unter der Stimme (Ziel ≥ 16)
- Effekte 7,5/Min (nach Reduktion von 10,2), Kapitel-Sound `industrial_electromagnetic_launcher_01` auf jeder Kapitelkarte + Schluss-Akzent
- 18 neue Szenen-Sounds per Freesound + Gemini-Casting, alle PREMIUM (`casting/*_urteil.txt`, Liste `sounds_009.md`)

## 3. Fakten (separate Agenten)
- Sprechtext VOR dem Einsprechen geprüft: 19 Blöcke geändert (u. a. Frei Otto 2009 statt „kurz vor seinem Tod“, Kopfbahnhof-Kreuzungen gestrichen, Eierschalen-Vergleich korrigiert, Polizeieinsatz neutral + Urteil 2015) → `faktencheck_skript.md`
- Einblendungen/Titel/Thumbnails/Beschreibung NACH dem Schnitt geprüft: 13 Änderungen umgesetzt (u. a. „Höchstwert laut EBO“, „Hauptsignale“, „zu- und abführende Gleise“, Thumbnail „NOCH KEIN ZUG“, „DACH STEHT“, Titel ohne „teuerster Bahnhof“) → `faktencheck_einblendungen.md`

## 4. Recht (Sorgfalt, keine Rechtsberatung)
- [x] Deutsche Bahn, Evelyn Palla, Ingenhoven, Frei Otto nur mit belegten Tatsachen (Quellen in der Beschreibung)
- [x] Proteste 2010 neutral: Polizeieinsatz, Zahl „laut Innenministerium“, Urteil VG Stuttgart 2015; keine Bilder realer Personen
- [x] Keine Logos (Zug generisch rot/weiß, Pixabay-Clips ohne Marken)
- [x] Titel/Thumbnail: Kosten als Gesamtprojekt-Prognose, „noch kein Zug“ belegt (Eröffnung Dez. 2031 laut DB)
- [ ] **KI-Kennzeichnung:** Thumbnail ist ein fotorealistisches KI-Bild → Laurin entscheidet über „Veränderte oder synthetische Inhalte“ (Video selbst: 3D-Animation, eindeutig nicht real)

## 5. Lizenzen
| Material | Quelle | Lizenz |
|---|---|---|
| Stimme | ElevenLabs v4 (Harrison) über Higgsfield | Higgsfield-Abo |
| Thumbnail-Motiv | Higgsfield gpt_image_2_6 | Higgsfield-Abo |
| Musik | assets/music (5 eigene Meisterwerk-Tracks) | siehe assets/music/LIZENZEN.md |
| Geräusche | Freesound (sounds_009.md), assets/sfx, sound-bibliothek | CC0 / CC BY (Namensnennung in der Beschreibung) |
| Echte Clips | Pixabay 183342, 2969, 38246, 135892, 41826, 52890, 9005 | Pixabay Content License |
| 3D | eigene Blender-Szenen (prozedural) | eigen |
| Schrift | Inter | SIL OFL |
