# Prüfbericht – 010 Drei-Schluchten-Damm (15.12.2026)

## 1. Technik (engine/qa.py, FINAL.mp4)
- [x] Länge 10:34 (Minimum 8:00; Ziel 8:30–10:00 leicht überschritten, wie 007–009)
- [x] 1920×1080, Tonspur, −14,3 LUFS, Spitzen −3,3 dBFS (nach AAC), keine Schwarzbilder, keine Standbild-Stellen
- [x] Upload-Kopie 175 MB (CRF 21, < 299 MB)
- [x] Kontaktbogen `qa_frames.jpg` angesehen: kein abgeschnittener Text; „µs“ wurde in einem Balken-Titel zu „MS“ (Großschreibung) → Titel „MIKROSEKUNDEN“; Flip „175 m“ wurde „175 M“ → „175 METER“
- [x] 15 Motion-Clips (Pflicht ≥ 8), 7 Pixabay-Clips (≤ 1/Min.)
- [x] Bild-Drehbuch (`engine/bilddrehbuch.py`): 132 Einstellungen, 12,7 Ereignisse/Min, 0 Fehler
- Hook: Thema im ersten Bild (Mauer im Jangtse) und erster Satz (≤ 5 s), offene Frage „NASA … länger“ bei ≈ 0:20, Fragen-Kaskade ≈ 0:27–0:42, Versprechen „am Ende klären wir, wie viel länger der Tag wirklich wird“, Titelkarte bei 0:51 (Regel 30–45 s: etwas zu lang)
- 60-%-Check: keine Stelle > 20 s ohne neues Bild-Ereignis (Drehbuch max. 8 s)
- ASR-Abgleich (faster-whisper small) gegen das Skript: 94,1 % (Zahlen als Ziffern zählen als Abweichung). Fund: „sechs Hundertstel“ wurde als „sechshundertstel“ gesprochen → Block 706 neu eingesprochen („null Komma null sechs Mikrosekunden“), danach korrekt erkannt.

## 2. Ton
- earshot critique gegen doku_profil: **launch-grade, 22/23, 0 critical, 0 major** (minor: Stereobreite gering) → `qa_earshot.txt`. Erster Mix hatte „loudest 3 s zu niedrig“ (major) → Titelkarte als Höhepunkt (+30 dB Musik-Akzent, Kapitel-Sound lauter), Limiter 0,7.
- Gemini (gemini-3.8-flash, 3-flash-preview lieferte 429) Vorschau 0:00–2:30: **PREMIUM** → `gemini_vorschau.txt`
- Musik unter Sprache (RMS, 6 Stellen): 20,7 / 17,9 / 19,8 / 18,6 / 22,5 / 19,9 dB unter der Stimme (Ziel ≥ 16)
- Effekte 7,0/Min, Kapitel-Sound `industrial_electromagnetic_launcher_01` auf jeder Kapitelkarte + Schluss-Akzent, Typenschild mit `text_click`
- 20 Rollen per Freesound + Gemini-Casting, nur PREMIUM eingebaut (`casting_urteile/*_urteil.txt`, Liste `sounds_010.md`)

## 3. Fakten (separate Agenten)
- Sprechtext VOR dem Einsprechen geprüft: 12 Blöcke geändert (u. a. NASA-Rechnung im Konjunktiv, „kühlt“ statt „ohne dass er reißt“ – es gab Risse an der Hochwasserentlastung, „So kalt wie ein Kühlschrank“, „die meisten Turbinen“ – 6 stehen im Berg, „Nebenfluss“, „Mitgeplant“, Sumatra-Vergleich „laut derselben NASA-Mitteilung“) → `faktencheck_skript.md`
- Einblendungen/Titel/Thumbnails geprüft: 1 Fehler („≈ 400 t bewegen die Motoren“ → „tragen die Antriebe nur noch“) + 3 irreführende Stellen (Stauraum bei Vollstau, Hochwasser statt Welle, Balken Stausee + / Beben −) + Titel 3 nicht verwenden → alles umgesetzt → `faktencheck_einblendungen.md`
- Nach dem Faktencheck geändert: Block 706 („null Komma null sechs Mikrosekunden“, Satz „Sechzig Milliardstel“ gestrichen, weil ASR „Milliarden“ hörte)

## 4. Recht (Sorgfalt, keine Rechtsberatung)
- [x] Umsiedlung, Kosten, Erdrutsch, Kritik am Hochwasserschutz neutral und mit Quelle (Rechnungshof, offizielle Angaben vs. Kritiker)
- [x] Personen nur historisch/namentlich (Sun Yat-sen, Mao Zedong, B. F. Chao), keine Bilder realer Personen
- [x] Firmen (Krebs+Kiefer, Lahmeyer) nur beschreibend als Planer; keine Logos
- [x] Titel/Thumbnail: „Bremst … die Erde?“ als Frage – das Video beantwortet sie ehrlich (nur rechnerisch, nicht messbar)
- [ ] **KI-Kennzeichnung:** Thumbnails sind fotorealistische KI-Bilder → Laurin entscheidet über „Veränderte oder synthetische Inhalte“ (Video selbst: 3D-Animation, eindeutig nicht real)

## 5. Lizenzen
| Material | Quelle | Lizenz |
|---|---|---|
| Stimme | ElevenLabs v4 (Harrison) über Higgsfield | Higgsfield-Abo |
| Thumbnail-Motive | Higgsfield gpt_image_2_6 | Higgsfield-Abo |
| Musik | assets/music (5 eigene Meisterwerk-Tracks) | siehe assets/music/LIZENZEN.md |
| Geräusche | Freesound (sounds_010.md), assets/sfx, sound-bibliothek (text_click: Laurin; Launcher/Grinding/Impact: SFXMint CC0) | CC0 / CC BY (Namensnennung in der Beschreibung) |
| Echte Clips | Pixabay 217868, 348144, 7951, 148541, 216619, 237979, 8947 | Pixabay Content License |
| 3D | eigene Blender-Szenen (prozedural) | eigen |
| Schrift | Inter | SIL OFL |
