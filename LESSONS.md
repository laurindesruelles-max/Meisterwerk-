# Meisterwerk – Lernbuch (wird bei JEDEM Video gelesen und ergänzt)

> **Seit 20.11.2026 zuerst lesen:** `HANDWERK.md` (Regeln für alle Kanäle) und `EFFEKTE.md` (Handschrift und erlaubte Effekte dieses Kanals, von Laurin abgenommen). Bei Widerspruch gelten diese beiden Dateien.


Kanal: Meisterwerk (@meisterwerktv, Channel-ID UCscOIxeOlEDuGjAmtuxLFMw), deutsch.
Nische: „Wie die Dinge wirklich gebaut werden“ – Fertigung, Maschinen, Megaprojekte (Hochhäuser, Flugzeuge, Tunnel …) in 3D.

## Feste Regeln aus Laurins Feedback
- **THEMEN (Laurin 29.11.2026): Die nächsten Videos sollen MEGAPROJEKTE sein, keine kleinen Bauteile** (nicht mehr Kugellager/Kolben/Blattfeder). Beispiel: der Bau des Burj Khalifa – berühmte Wolkenkratzer, Brücken, Tunnel, Staudämme, Häfen, Riesenschiffe, aktuelle Großbaustellen. Alle 3 Themenvorschläge Megaprojekte; gilt vor der alten Quote 50/25/25.
- **LÄNGE: JEDES Video MUSS über 8 Minuten lang sein (ganz wichtig, Laurin 15.11.2026).** Ziel 8:30–10:00. Skript ≥ 1.250 Wörter; vor dem Rendern die Summe der Sprachdauern + Pausen prüfen und bei Bedarf Kapitel ergänzen.
- **Keine KI-Videoclips** (Higgsfield-Credits knapp). Alle bewegten Szenen in Blender (Cycles CPU). KI-Bilder (gpt_image_2_6, 0,25 Credits) sparsam für Stimmungsbilder/Geschichte erlaubt.
- **Stimme**: Harrison (voice_id 573e5163-59b3-4926-aab1-951ef2985f81) mit `elevenlabs_v4` (Parameter `dialogue`, `prompt` als Platzhalter). NICHT text2speech_v2 – spricht Deutsch falsch aus. Zahlen/Jahre im Sprechtext ausschreiben („neunzehnhundertdreiundvierzig“), Abkürzungen lautschriftlich („Hundert-C-R-Sechs“, „F A G“). Kosten ≈ 1,15 Credits pro 210 Zeichen.
- **Sounds**: Bei ALLEN Text-Einblendungen der Kamera-Klick (`shutter`; clink/mclick/tick/slap sind bereits auf shutter umgestellt). Daten/Orte als Tastatur-Typing (key0–7). Schläge (boom/stamp) bei Pressen/Stanzen, hiss beim Abschrecken. NIEMALS selbst synthetisierte Metall-/Surr-/Sirenen-Sounds. Seit 16.11.2026: Jede sichtbare Bewegung bekommt ihr echtes CC0-Geräusch (assets/sfx/SOUNDS.md, engine/clip_sounds.py), kein Rausch-/Wind-Teppich.
- **Look im Video**: helles Studio (warmgrau), Orange-Akzente (255,92,12), Inter-Schrift, weiße Pills mit Klick, große Zahlen mit Panel, Kapitelkarten „KAPITEL N“.
- **Thumbnail**: NICHT hell/brav. Stil der Nischen-Hits: dunkler Hintergrund, glühender Stahl/Funken/dramatisches Gegenlicht, EIN Motiv, 2 Zeilen, max. 3–4 Wörter, weiß + gelb mit dicker schwarzer Kontur, Schockzahl oder Frage („20 TONNEN / FÜR 1 KUGEL?!“). Render in Blender (engine/thumbscene.py) + engine/thumb3.py. **Seit 09.12.2026 (Laurin): Thumbnails dürfen mit Higgsfield erstellt werden** (KI-Bildgenerierung, z. B. Motiv in Blender-Optik oder fotorealistisch, 2–3 Varianten) – Text weiter per engine/thumb3.py-Stil (weiß/gelb, dicke Kontur). Das Bild muss zeigen, was im Video vorkommt (kein irreführendes Motiv), keine realen Personen/Logos; wirkt es wie ein echtes Foto, Laurin auf die KI-Kennzeichnung hinweisen. Credits im Rahmen von 35–45 je Video halten.
- **Titel**: Neugier/Geheimnis/Superlativ wie bei Goldsmith, nicht beschreibend. Laurin wählte „Ohne diese deutsche Erfindung würde die Welt stillstehen“ statt „20 Tonnen für eine Kugel: So entsteht ein Kugellager“. 3–4 Titel mit vidiq_score_title prüfen, Laurin wählen lassen.
- **Ende jedes Videos (Pflicht)**: Kommentar-Frage („Welches Bauteil sollen wir als Nächstes auseinandernehmen? Schreib es in die Kommentare.“) + „Abonniere Meisterwerk und aktiviere die Glocke“. Endkarte mit Kommentar-Feld, Abonnieren-Button, wackelnder Glocke.
- **Beschreibung**: Kapitel mit Zeitstempeln, Kommentar-Frage, Abo-Hinweis und IMMER eine Quellenliste (jede Zahl belegt).
- **Hook**: überraschender Einstieg aus Geschichte/Alltag (Bomber 1943 → „Und das hier.“ → Kugel), dann Titelkarte. Ab 19.11.2026 zusätzlich die „Hook-Regeln“ unten.

## Produktion (Erfahrungswerte 15.11.2026)
- 001 war nur 7:20 – zu kurz. Ab 002 mindestens 8:30 (Intro 80 s + 5–6 Kapitel, ~1.250–1.400 Wörter).
- Blender: 960×540, 4–6 Samples + Denoiser ≈ 5–7 s/Frame auf 2 Kernen. Clips 72–192 Frames. ~900 Frames ≈ 1,5 h → im Hintergrund mit nohup rendern, Fortschritt pollen, NIE parallel zwei Blender-Prozesse.
- Freigestellte Renders (film_transparent) werden im Compositor auf den Studio-Hintergrund gesetzt; Glühen beim Härten per Farbkorrektur im Compositor (clip „ofen“).
- Compositor (PIL → ffmpeg) ≈ 10 Min. für 6 Min. Video. Audio: Stimme + Musik je Kapitel (Ducking unter Stimme) + SFX, Endmix loudnorm −14 LUFS.
- Kanal ist (noch) nicht verifiziert → eigene Thumbnails werden abgelehnt, bis Laurin den Kanal mit einer zweiten Telefonnummer bestätigt (seine Nummer hat das Limit von 2 Kanälen/Jahr erreicht). Max. 15 Min. Videolänge bis dahin.
- Upload: Higgsfield media_upload (curl PUT) → cloudfront-URL → vidiq_video_upload / vidiq_upload_image (url) → vidiq_social_post_draft_create (YOUTUBE, categoryId 28) → erst nach Laurins „ja“ veröffentlichen. Upload-Links von mcp.vidiq.com sind vom Sandbox-Proxy blockiert, daher immer über Higgsfield-cloudfront.

## Produktion (Erfahrungswerte 17.11.2026, Video 002)
- Skript mit ~1.370 Wörtern (Zahlen ausgeschrieben) ergab 10:09 Sprechzeit, mit Kapitelkarten und Pausen 11:02. Für 8:30–10:00 reichen ~1.150–1.250 Wörter.
- Sprachdateien pro Satzblock (59 Stück) in 6er-Batches: jeder Batch dauert ~25 s. Satzanfänge per silencedetect → `timing.json`; Einblendungen hängen an „Satz k“ statt an festen Sekunden.
- Blender 5.x: `frame_step = 2` halbiert die Renderzeit, der Compositor blendet die Zwischenframes. ~4–6 s/Frame auf 2 Kernen, ~780 Frames ≈ 75 Min.
- Cutaway-Röhren (arc_seg um die X-Achse): offener Bogen muss zur Kamera zeigen (Kamera bei −y → Winkel −160°…100°). Zu helle Materialien wirken im AgX-Look weiß: Fels/Beton dunkler (0,1–0,4 linear), studio(k≈0,8).
- Ein Bohrkopf in einer Felswand ist von der Seite unsichtbar – für Erklärszenen eine eigene Frontansicht rendern (Szene „kopf“).
- Viele Inhalte (Profil, Querschnitt, Draufsicht, Karte, Zeitstrahl, Balken) als 2D-Diagramme in PIL (`diagrams.py`) – schneller und klarer als 3D.
- Container kann mitten im Lauf neu starten: Hintergrundjobs mit `setsid nohup`, Video in Teilen rendern (`main.py part X t0 t1`), danach per concat zusammensetzen.
- Thumbnails: Kamera-Keyframes aus übernommenen Szenen vorher mit `cam.animation_data_clear()` löschen.
- Vor dem Upload IMMER `git pull` (Laurin ändert Regeln auch während eines Laufs) und `engine/qa.py` laufen lassen. Diagramm-Standbilder fallen in der QA durch → leichter Push-in (+4,5 % pro Segment) auf jedem Bild.
- Separater Faktencheck-Agent fand 3 echte Fehler (Zusammenhänge, nicht Zahlen): Längenvergleich nur fürs System gültig, Vorfall falscher Störungszone zugeordnet, Teilzahl als Gesamtzahl. Kausal-/Vergleichssätze besonders prüfen.

## Video-Log
| # | Video | Datum | Ergebnis | Erkenntnis |
|---|---|---|---|---|
| 001 | Ohne diese deutsche Erfindung würde die Welt stillstehen (Kugellager) | 15.11.2026 (f3e_nM6sLgk) | (offen) | Pilot. Sounds mehrfach getauscht (Kamera-Klick), Stimme auf elevenlabs_v4 gewechselt, Thumbnail-Stil auf dunkel/dramatisch geändert, Endkarte mit Kommentar + Glocke ergänzt. |
| 002 | Warum Europa für 11,7 Milliarden ein Loch durch die Alpen bohrt (Brenner-Basistunnel) | geplant 18.11.2026 18:00 (BugCEN8HKO0) | (offen) | Megaprojekt-Format, 11:05. Laurin wählte Titel 4 (vidIQ 76, nicht den Top-Score 82) und Thumbnail 3 „11,7 MRD. € / FÜR EIN LOCH?!“ – Geld-Schockzahl + Frage schlägt Längenangabe. |
| 004 | Warum ist ein Kolben nicht rund? (Titel-Vorschlag, Laurin wählt) | Entwurf für 24.11.2026 18:00 | (offen) | „So entsteht“, 10:04, Thema 1 ohne Antwort von Laurin (Fallback nach 2 h). Mischform: 72 Blender-Shots exakt in Shot-Länge (12 fps → 24 fps), Overlays Typenschild/Laser-Gravur/Bemaßung/Callout/Taktuhr, Zahnrad-Kapitelmarken, 2D-Stahlträger-Diagramme. earshot 23/23 launch-grade, Gemini Ton PREMIUM. |
| 005 | Warum man diese Lkw-Feder mit Millionen Stahlkugeln beschießt (Titel-Vorschlag, Laurin wählt) | geplant 30.11.2026 18:00 (c-1NgQBTRrk) | (offen) | „So entsteht“, 10:37, Thema 1 ohne Antwort (Fallback nach 2 h). 64 Blender-Shots (6.264 Bilder, ≈ 8 h), 12 Motion-Clips, 5 Pixabay-Clips. earshot 23/23 launch-grade; Gemini Vorschau PREMIUM, Vollvideo OK. |
| 006 | Wie baut man 828 Meter auf Sand? Der Burj Khalifa (Titel-Vorschlag, Laurin wählt) | geplant 03.12.2026 18:00 | (offen) | Erstes reines Megaprojekt nach dem Schwerpunkt-Wechsel, 9:49, Thema 1 ohne Antwort (Fallback nach 2 h). 58 Blender-Shots (≈ 5.460 Bilder, ≈ 6,5 h), 13 Motion-Clips, 6 Pixabay-Clips, 16 neue Freesound-Sounds (alle Gemini-PREMIUM). Faktencheck fand 1 echten Fehler im Sprechtext (Kranlast stammte aus einem Jeddah-Artikel) und 3 in Einblendungen. |
| 007 | Der längste Absenktunnel der Welt: So versenkt man 18 km Tunnel in der Ostsee (Titel-Vorschlag, Laurin wählt) | Entwurf für 07.12.2026 18:00 | (offen) | Megaprojekt Fehmarnbelt-Tunnel, 10:25, Thema 1 ohne Antwort (Fallback nach 2 h). 69 Blender-Shots (≈ 4.250 Bilder, ≈ 7 h), 20 Motion-Clips, 7 Pixabay-Clips, 13 neue Freesound-Sounds (Gemini-PREMIUM). earshot launch-grade 22/23, Gemini Vorschau PREMIUM. Faktencheck: 11 Korrekturen im Sprechtext, 10 in Einblendungen/Thumbnail/Titel. Auffällig: Video 006 (Burj Khalifa) steht nicht auf dem Kanal. |
| 008 | Warum Deutschlands höchste Brücke nicht abgerissen wird (Titel-Vorschlag, Laurin wählt) | Entwurf für 10.12.2026 18:00 | (offen) | Megaprojekt Kochertalbrücke, 10:05, Thema 1 ohne Antwort (Fallback nach 2 h). Recherche drehte die Geschichte: kein Ausbau der Brücke, sondern „die Einzige, die bleibt“. 55 Blender-Shots (≈ 3.640 Bilder, ≈ 3,3 s/Bild), 17 Motion-Clips, 7 Pixabay-Clips, 14 neue Freesound-Sounds (Gemini-PREMIUM). earshot launch-grade 22/23, 0 major; Gemini Vorschau PREMIUM. Faktencheck: 7 Korrekturen Sprechtext, 11 in Einblendungen/Titel/Beschreibung. 006 und 007 stehen weiterhin nicht auf dem Kanal (Entwürfe unveröffentlicht). |
| 009 | Stuttgart 21: 14,5 Milliarden – und noch hält hier kein Zug (Titel-Vorschlag, Laurin wählt) | Entwurf für 14.12.2026 18:00 | (offen) | Megaprojekt Stuttgart 21, 10:32, Thema 1 ohne Antwort (Fallback nach 2 h). 57 Blender-Jobs (≈ 2.700 Bilder bei 6 fps, ≈ 4 h), 22 Motion-Clips, 7 Pixabay-Clips, 18 neue Freesound-Sounds (Gemini-PREMIUM). earshot launch-grade 22/23, 0 major; Gemini Vorschau PREMIUM. Faktencheck: 19 Korrekturen Sprechtext (vor dem Einsprechen), 13 in Einblendungen/Titel/Thumbnail/Beschreibung. Thumbnails erstmals mit Higgsfield-KI-Bild. 006, 007 und 008 stehen weiterhin nicht auf dem Kanal (Entwürfe unveröffentlicht). |
| 010 | Bremst dieser Damm die Erde? So baute China die Mauer im Jangtse (Titel-Vorschlag, Laurin wählt) | Entwurf für 17.12.2026 18:00 | (offen) | Megaprojekt Drei-Schluchten-Damm, 10:34, Thema 1 ohne Antwort (Fallback nach 2 h). 52 Blender-Shots (≈ 2.800 Bilder bei 6 fps, ≈ 4,5 h), 15 Motion-Clips, 7 Pixabay-Clips, 20 Freesound-Rollen (Gemini-PREMIUM). earshot launch-grade 22/23, 0 major; Gemini Vorschau PREMIUM. Faktencheck: 12 Korrekturen Sprechtext (vor dem Einsprechen), 4 in Einblendungen + Titel 3 verworfen. 006–009 stehen weiterhin nicht auf dem Kanal (letztes öffentliches Video 30.11.). |
- Musik (Laurin 17.11.2026): KEINE neuen Tracks pro Video erzeugen – nur die feste Bibliothek in assets/music nutzen. Neue Tracks nur auf ausdrücklichen Wunsch (kostet Credits).
- music_tension aus der Bibliothek gelöscht (Laurin 17.11.2026: zu anstrengend) – nicht mehr verwenden.
- BEWEGUNG statt Standbild (Laurin 17.11.2026): In Video 001 waren am Anfang die Flugzeuge nur Standbilder. Ab jetzt muss sich alles,
  was sich in echt bewegt, auch im Video bewegen (Flugzeuge fliegen, Maschinen laufen, Bänder fahren, Teile werden gepresst/gedreht) –
  als echte 3D-Animation in Blender, besonders im Hook/Cold Open. Viele animierte Szenen, kaum Stills.
  Echte Texturen/Modelle/HDRIs von Poly Haven (engine/assets.py, CC0, wie bei Goldsmith) für Rumpf, Metall, Hallenböden, Himmel.
  KI-Bilder höchstens als Ergänzung und dann mit Bewegung (2.5D-Parallaxe/Licht-Effekte aus goldsmith-pipeline engine/depth25d.py + cinemagraph.py).
  Schnell-Modus für mehr Animation: Cycles 4 Samples, 67 % Auflösung (≈4,4 s/Frame, kaum sichtbarer Unterschied).

## Ton & Musik mit audiokit (Laurin 18.11.2026)
Problem: Soundeffekte oft unpassend/billig, Musik zu gleichförmig – Laurin schaut die eigenen Videos nicht zu Ende. vidIQ-Auswertung 18.11.: größter Absprung in den ersten ~30 s; Musik läuft 1,5–3 Min. gleich durch, kein Spannungsaufbau vor Enthüllungen; Passagen von 25–60 s ohne neuen Reiz.
- `setup.sh` lädt audiokit (Repo sound-mediathek) nach /home/claude/audiokit. Die Engine nutzt es automatisch und schreibt `ton_bericht.txt` – Bericht in qa.md übernehmen.
- Sounds werden vor dem Mischen aufgeräumt: gleiche Lautheit, Einblendungs-Sounds nicht im Dauerfeuer, max. 2 Sounds gleichzeitig, keine Endlos-Schleifen, defekte Dateien fliegen raus. Geräusche zu sichtbarer Bewegung bleiben.
- Musik nach Spannungskurve: Wechsel der Stelle/des Tracks spätestens alle ~60–80 s, Anschwellen vor Enthüllungen/Zahlen, Bogen pro Kapitel, Pegel automatisch unter der Stimme. Weiterhin nur die eigene Musik-Bibliothek, keine neuen Tracks.
- Im Skript Enthüllungen klar formulieren (Zahl, „aber“, „doch“, Frage → Antwort): daraus baut die Spannungskurve.
- Bericht meldet Lücken > 22 s ohne neuen Reiz → dort Bild/Effekt/Schnitt ergänzen, bevor gerendert wird.

## Hook-Regeln (Laurin 19.11.2026 – gilt ab dem nächsten Video)
Grundlage: Auswertung erfolgreicher Ausreißer-Videos in allen 5 Nischen (vidIQ), Hook-Studie mit über 4.000 Hooks aus Videos mit über 1 Mio. Aufrufen, Aprilynne Alters Intro-Formel. Es gibt keinen einzelnen besten Hook-Typ – aber alle erfolgreichen Hooks haben diesen Aufbau:
1. **Thema in 0–5 s gesagt UND gezeigt** – genau das, was Titel und Thumbnail versprechen; das Thumbnail-Motiv ist im ersten Bild zu sehen. Kein Datum, kein Logo, keine Vorrede als erster Satz.
2. **Offene Frage / Rätsel spätestens bei 10–15 s.** Die Antwort kommt frühestens im letzten Drittel.
3. **Konkretes Versprechen vor Hook-Ende** (was man am Ende weiß, wie viele Punkte, wer dahintersteckt).
4. **Bestes Material zuerst:** die stärkste Animation / das stärkste Bild gehört in den Hook.
5. **Kurz:** Hook-Länge siehe Kanal-Regel unten. Kontext erst danach, nicht vorne stapeln.
6. **Rehook:** Jedes Kapitel endet mit einer neuen offenen Frage.

**Prüfung vor dem Rendern** (in qa.md eintragen): Sekunde, ab der das Thema klar ist (≤ 5), Sekunde der offenen Frage (≤ 15), Versprechen ja/nein, Hook-Länge (Wörter ÷ 2,4 = Sekunden).
**Nach 48 h:** Retention bei 30 s per vidIQ (audience_retention) ins Video-Log. Ziel ≥ 70 %. Unter 50 % → beim nächsten Video den Alternativ-Typ unten nehmen.
**Meisterwerk-Hook:** **„Unmögliche Frage“** („Wie kann man … bohren, ohne …?“ / „Warum stürzt … nicht ein?“) **oder Szene mit Wendung** (etwas Unmögliches beschreiben – „Und doch schwimmt es.“ – dann auflösen, was es ist). Bauteil/Projekt aus dem Titel spätestens bei 5 s im Bild (Brenner-Hook 002 war gut, aber das Thema kam erst nach ~25 s). Zahlen als greifbarer Vergleich („länger als zwei Fußballfelder“). „du“ ist hier nicht nötig. **Länge bis Titelkarte 30–45 s.**

## Sound-Bibliothek aus Laurins Sammlung (19.11.2026)
- setup.sh lädt `bibliothek/meisterwerk/` (NUR die Effekte dieses Kanals) + `bibliothek/gemeinsam/` (Foley, Atmos, Waffen) nach /home/claude/sfx-bibliothek/bibliothek. Liste: `bibliothek/meisterwerk/LISTE.md` im Repo sound-mediathek.
- **Reihenfolge bei der Sound-Wahl:** 1. eigene assets/sfx (abgenommen) → 2. Bibliothek (`import bibliothek as BIB; BIB.pick("meisterwerk", "whoosh", seed=<video-ordner>)`, `BIB.suche("auto")`) → 3. Hugging Face/SFXMint nur, wenn nichts passt.
- `seed` = Video-Ordner: so wechseln die Sounds von Video zu Video, ohne dass es zufällig klingt. Alle Bibliotheks-Sounds sind geprüft (audit.py), Memes/geschützte/kommerzielle Sounds sind aussortiert.
- Nie Effekte aus fremden Kanal-Ordnern nehmen; `reserve/` nur nach Rückfrage bei Laurin.

- Musik (21.11.2026): 3 neue eigene Tracks (werkhalle_puls, praezision_ticken, aufbau_zeitraffer) – damit hat Meisterwerk 5 eigene Tracks. Alle drei von Gemini als PREMIUM/8 von 10 bewertet, nicht corporate, nicht episch. Unter der Stimme Höhen (Ticks) bzw. Mitten (Arpeggio) absenken. Details assets/music/MUSIK.md.

## Erzähl-Bausteine nach Wissenswert-Vorbild (Laurin 22.11.2026, gilt ab dem nächsten Video)
Referenz: Wissenswert „Wie eine Spionin den größten CEO der Welt ruinierte“ (372 Tsd. Aufrufe in 2 Tagen). Passend für Meisterwerk:
- **Fun-Facts als Würze:** alle 2–3 Min. ein überraschendes, belegtes Detail (Rekord, Kuriosität, Herkunft eines Namens), als kurze 3D-Einblendung.
- **Kurze echte Clips** (2–3 s, höchstens 1 pro Minute) zwischen den Blender-Szenen: echte Werkhalle, Funken, Kran – danach Match-Cut in die 3D-Ansicht. Nur Pixabay (`stock.py`-Muster aus Goldsmith/Unterbau, Schlüssel zur Laufzeit) oder Public Domain, ohne Marken/Logos. 3D bleibt der Kern.
- **Kaltstart als Szene mit Datum + Ort** (eingetippt mit Tastatur-Sound), dann Eskalationstreppe und 3-teiliges Versprechen.
- **Rahmen:** Das erste Bild kommt am Ende verändert zurück (z. B. fertiges Bauwerk statt Baustelle).

## Produktion (Erfahrungswerte 22.11.2026, Video 004 Kolben)
- Rechenzeit: ~5.900 Bilder 3D bei 960×540 auf 2 Kernen ≈ 8 h. Hallen-Szenen (Fensterband, DOF) und Glas/Transparenz kosten 7–10 s/Bild, dunkle Studio-Szenen 2–4 s. Samples 5–7 + Denoiser (prefilter FAST), max_bounces 3, keine Kaustiken reichen. Hallen nur, wo der Ort zählt.
- Ablauf, der funktioniert hat: Skript → Faktencheck-Agent VOR dem Einsprechen → Stimme → timeline.json → shots.py (Block → Shots mit Anteil) + beats.py (Overlay-Ereignisse) → bilddrehbuch.json automatisch daraus (gen_bilddrehbuch.py) → render_queue (idempotent, .done) → watch.py komponiert Teile, sobald ihre Shots fertig sind.
- Bild-Drehbuch: ≥ 12 Ereignisse/Min schafft man nur mit Overlay-Ereignissen (Typenschild, Laser, Maßlinie, Callout, Taktuhr) zusätzlich zu den Schnitten. Prüfskript liest „am“ als Uhrzeit (a.m.) und „6.000“ als Uhrzeit → im Drehbuch-Satz „an dem“ und Zahlen ohne Tausenderpunkt.
- earshot „loudest 3 s zu niedrig“ (major) bei durchgehender Stimme: Kapitelkarten als Musik-Akzent ohne Stimme (+13 dB) + eigener Treffer-Bus (−6 LU) lösen es → 23/23.
- Sound-Casting mit Gemini direkt (generateContent, gemini-3-flash-preview): von 9 Freesound-Kandidaten nur 5 PREMIUM; Motor/Förderband/Wasserstrahl/Bohren im 2. Durchgang ersetzt.
- Zweiter Faktencheck NACH dem Schnitt (nur Einblendungen) fand 8 Fehler, die im Sprechtext nicht vorkamen (z. B. „Ø 86,000“ täuscht Messwert vor, „12 t Druck“ statt Kraft, „−25 °C“ statt K). Einblendungen immer separat prüfen.
- 3D-Szenen, die nicht funktionierten: Makro-Spalt (Licht durch 0,04-mm-Spalt unsichtbar) → als 2D-Makro ersetzt; Thumbnail-Kameras zu nah → Motiv ganz zeigen, Glut-Emission ≤ 1 (sonst Pfirsich-Ton in AgX).
- Effektdichte landete bei ~8/Min (Ziel ~6): Szenen-Geräusche an sichtbarer Bewegung + Typenschild-Klicks summieren sich; Callouts ohne Ton, Bemaßung höchstens alle 30 s.

- **2D-Motion-Graphics (23.11.2026):** Laurin will das Handwerk der ANOM-Stilprobe (viel 2D-Animation, Bildwechsel alle 2–4 s) in jedem Kanal – als Erweiterung im eigenen Stil, nichts überschreiben. Meisterwerk: `engine/motion_mw.py` (Laser-Gravur, Typenschild, Glut-Orange). Bisherige Regeln (3D-Werkhalle, echte Fakten mit Quelle, Schema-Hinweis) bleiben.

## Lesbarkeit vor Tempo (Laurin 23.11.2026, gilt für alle Kanäle)
Laurin (Feedback zu Unterbau 004): „Manchmal kamen zu viele Animationen hintereinander bzw. zu kurz, man konnte nicht hinterherkommen mit dem, was da stand.“ Regel steht in HANDWERK.md („Lesbarkeit vor Tempo“): Text/Zahl/Datum/Grafik mindestens 4 s, jede andere Einstellung mindestens 2,5 s, höchstens eine Einblendung gleichzeitig; kurze Sätze teilen sich eine Einstellung. engine/bilddrehbuch.py prüft das jetzt (Fehler unter 4 s bzw. 2,5 s).

## Produktion (Erfahrungswerte 28./29.11.2026, Video 005 Blattfeder)
- Ablauf ab Themenwahl bis Entwurf ≈ 12 h: Recherche-Agent + Skript (1 h) → Faktencheck-Agent → Stimme (59 Blöcke, 10 min) → shots/beats/Bild-Drehbuch → 66 Render-Jobs (≈ 8 h bei ≈ 12 Bildern/Min auf 2 Kernen) → Compositor in 2 parallelen Teilen (≈ 15 min) → Mix/QA/Upload.
- Vor jedem Renderlauf alle Szenen einmal als Testbild rendern (testframes.sh, ~20 min) – fand hier 10 echte Fehler (Boden über Block, Feder hinter dem Rad, Kamera in der Wand).
- lib3d.box(): Größe jetzt ins Mesh gebacken. Vorher setzte box() die Größe über scale – jeder Skalierungs-Keyframe (K(..., s=…)) machte aus Quadern Würfel.
- strip(): Mittellinie als 2-Tupel (x, z) übergeben, der Winkel wird numerisch berechnet. 3-Tupel (x, 0, z) wurde als (x, z, Winkel) gelesen.
- Lkw-Feder sitzt innen hinter dem Rad: für Nahaufnahmen Cutaway (Räder auf Kameraseite ausblenden). Dunkle Fahrzeug-Szenen im Compositor per Gamma (EXPO) aufhellen.
- Motion-Clips (Remotion/Chrome) brauchen ≈ 4 min je Clip und bremsen Blender stark – vor oder nach dem Rendern bauen, nicht parallel.
- Zweiter Faktencheck nach dem Schnitt fand wieder 13 Punkte nur in Einblendungen (Scheinpräzision „UM 1650“, t statt kN, Bedarf statt Produktion, 0,5 statt 0,6 mm). Einblendungen immer separat prüfen.
- YouTube-Beschreibung: auch „> 1 Mio.“ wird als „<>“ abgelehnt → „über“ schreiben.
- sound-bibliothek sk.py: Freesound-Lizenz-URLs (creativecommons.org/publicdomain/zero …) wurden nicht erkannt → norm_license lokal ergänzt (im sound-bibliothek-Repo noch nicht committet). Direkte Freesound-Suche mit einfachen Ein-Wort-Begriffen liefert bessere Kandidaten als die Satzsuche.
- Gemini schwankt: dieselbe Fassung bekam für 0–2:30 PREMIUM und für das ganze Video OK. Konkrete Fundstellen umsetzen, Gesamtnote nicht überbewerten.

## Produktion (Erfahrungswerte 01./02.12.2026, Video 006 Burj Khalifa – erstes Megaprojekt nach dem Schwerpunkt-Wechsel)
- **Parametrischer Turm statt Einzelmodell:** Ein `Tower`-Baustein (Y-Grundriss aus Prismen, 27 Rücksprünge im Uhrzeigersinn, Stahlspitze, `grow(Hc, Hg)` für Beton/Glas getrennt) trug über 30 Shots (Zeitraffer, Kräne, Pumpe, Messung, Spitze). Megaprojekte immer so modular bauen: ein Bauwerk-Baustein, viele Varianten.
- **Nishita-Himmel überbelichtet am Tag:** Belichtung nach Sonnenhöhe setzen (über 40° −2,0, über 15° −1,6, über 6° −0,9) und Mittags-Szenen im Compositor per Gamma abdunkeln (EXPO je (Szene, Variante)). Dämmerung (Sonne 1,5° bzw. knapp unter dem Horizont) sieht am besten aus und rendert schnell (≈ 5 s/Bild).
- **Schwarze Flächen in Cycles = deckungsgleiche, überlappende Flächen** (z. B. drei Flügel und der Kern enden auf derselben Höhe). Jedem Teil eine winzige Höhen-Verschiebung geben (+0,012 je Flügel, +0,04 Kern).
- **Remotion-Clips liefen unter Blender-Last kaputt (Bild 3×3 gekachelt)**, ohne Fehlermeldung. Motion-Clips nur bauen, wenn Blender NICHT läuft, `concurrency: 1` in engine/motion/render.mjs, danach je Clip 4 Bilder als Kontaktbogen ansehen.
- **earshot/sk.py-Modelle:** Download über den HF-Xet-Server ist vom Proxy gesperrt → `HF_HUB_DISABLE_XET=1` setzen; `torch/transformers/librosa` ins es-venv installieren (das Extra „listen“ gibt es nicht mehr).
- **Freesound direkt über die API** (`sort=downloads_desc`, Filter CC0/CC BY, HQ-Vorschau) lieferte schneller brauchbare Kandidaten als `sk.py find`; danach Casting mit Gemini je Rolle (3–4 Varianten). 16 von 16 Rollen bekamen einen PREMIUM-Sound.
- **Faktencheck:** Kran-Hublast „32 t“ stammte aus einem Artikel über den Jeddah Tower – Zahlen aus Fachpresse immer auf das richtige Bauwerk prüfen. Bauzustand zu einem Datum nachrechnen („noch fehlen über 200 m“ war falsch: im September 2008 stand der Turm schon bei 688 m).
- Bild-Drehbuch: Die Teilungsregel in gen_bilddrehbuch.py (lange Einstellungen in Kamera-Nahfahrten teilen, Textbilder ≥ 4,3 s) brachte die Ereignisdichte ohne Lesbarkeitsfehler auf 12,6/min.
- Gemini zur Vorschau: Stimme und Ducking PREMIUM, Geräusche „OK – etwas Stock-Library“; Beton klang nach Wasser → leiser, Atmo-Bus bekommt leichten Hall (aecho) und weniger Hochpass (55 Hz) für mehr Tiefe.

## Produktion (Erfahrungswerte 05./06.12.2026, Video 007 Fehmarnbelt-Tunnel)
- **Wasser in Blender:** feines Displace-Gitter (2,4 km, 300×300) + Kräuselung als Bump im Material (Noise in Weltkoordinaten, zwei Lagen) sieht echt aus. Den Horizont mit 4 flachen Randflächen füllen – **kein Boolean-Loch** (ein Boolean auf der 80-km-Fläche verdoppelte die Renderzeit jedes Bildes).
- **Unterwasser billig:** Mist-Pass + Compositor-Mix in Wasserfarbe (Blender 5: `scene.compositing_node_group`, `CompositorNodeRLayers`, `ShaderNodeMix`) statt Volumen; Look „AgX – High Contrast“. Wasseroberfläche von unten nur als flache, leicht leuchtende Platte.
- **Kameras unter Wasser/in Hallen gegen Geometrie prüfen:** Testbild in der Mitte reicht nicht – Kamera fuhr am Ende in die Grabenböschung bzw. am Anfang durch die Hallenwand (Schwarzbilder). Nach dem Rendern alle Bilder auf Helligkeit < 1,5 scannen (Skript in qa) und Kamerapfade gegen Wände/Böschungen rechnen.
- **Renderzeit:** 4 Samples statt 6 und ab der Hälfte 8 statt 12 fps (minterpolate auf 24 fps, fps je Shot in shots.json → prep liest sie) brachten den Render von ≈ 9 h auf ≈ 7 h, ohne sichtbaren Unterschied bei langsamen Kamerafahrten. Hallen-Szenen bleiben die teuersten (≈ 8 s/Bild).
- **Übersichtskarten in 3D:** Bei Sonne > 25° wird Land in AgX beige (überbelichtet) → Belichtung −2,4. Elemente/Linien über der Wasseroberfläche und leuchtend anlegen, unter halbdurchsichtigem Wasser verschwinden sie.
- **Sounds sichern:** Die 16 Freesound-Sounds aus 006 lagen nur im Arbeitsordner und waren weg – für 007 neu gesucht und gecastet (13 PREMIUM). Freesound-Schlüssel nur per Umgebungsvariable beim Start (Datei mit Schlüssel wird blockiert). Ohne Schreibrecht auf sound-bibliothek die Liste in qa.md festhalten.
- **earshot „loudest 3 s zu niedrig“:** gemessen wird nach AAC – eigene Messung (pyloudnorm) lag 0,6 LU höher. Titelkarte als klarer Höhepunkt (+24 dB Musik-Akzent, Kapitel-Sound lauter) und Limiter 0,78 statt 0,7 → +4,2 LU, TP −1,0 dB.
- **Zweiter Faktencheck (Einblendungen) fand wieder 10 Punkte**, u. a. ein irreführendes Thumbnail („7 Mrd. € im Meer versenkt“ klingt nach Verschwendung). Geld-Schockzahlen nur, wenn die Aussage stimmt.
- Hook mit 0:51 bis zur Titelkarte etwas zu lang (Regel 30–45 s) – nächstes Mal Eskalationstreppe kürzer.

## Produktion (Erfahrungswerte 08./09.12.2026, Video 008 Kochertalbrücke)
- **Container wird zurückgesetzt, sobald der Zug endet:** Zweimal stand die Render-Queue nach Zugende still (uptime 0 min). Erinnerungen per send_later halfen nicht. Lösung: während des Renderns im Zug bleiben und alle ~9,5 min mit `sleep` pollen. Die Queue ist idempotent und lief nach jedem Neustart weiter.
- **Talwelt aus einem Höhenprofil:** Ein Geländegitter mit Querprofil G(d) (Talgrund bis Hochebene) plus Mäander, Wald als Partikel-Instanzen (Kegel/Kugel, 40.000 Stück) nur an den Hängen (Vertex-Gruppe), Felder oben per Voronoi. Die Talenden laufen weit draußen auf Hochebenen-Niveau aus, sonst sieht man in Talrichtung ins Leere. ≈ 3–4 s/Bild bei 960×540, 4 Samples.
- **Brücke modular:** Pfeiler als gekrümmter Loft, Hohlkasten, Platte und Schrägstreben per Array-Modifier (Anzahl keyframebar → „Flügel wachsen“), Freivorbau-Arme als Mesh 0…1 mit scale.x. Gespiegelte Kamera (Variante mit Endung 2) gibt eine zweite Einstellung ohne neue Szene.
- **Kameras gegen das Gelände prüfen:** Nachtfahrt und Thumbnail A lagen anfangs unter dem Hang (schwarz). Testbild nur in der Mitte reicht nicht → nach dem Rendern alle Bilder auf Helligkeit scannen (fand zusätzlich ein Einzelbild).
- **Tageslicht wirkt in AgX schnell flau:** Belichtung bei Sonne > 15° auf −2,4, > 6° auf −1,8. Dämmerung (Sonne 1–3°) sieht am besten aus.
- **Freesound-Suche:** Mehrwort-Suchen lieferten oft 0 Treffer → Ein-Wort-Begriffe (z. B. „winch“, „motorway“). Gemini bewertet gelegentlich falsch benannte Dateien als passend (Garagen-Raumton als „Autobahn“) – Dateinamen gegenlesen.
- **Pixabay-Clips vor dem Schnitt ansehen:** 70856 („highway aerial“) war eine Wüstenstraße (Monument Valley) → ersetzt.
- **earshot „final moment too quiet“ (major):** Schluss nicht ausblenden; Kapitel-Sound als Schluss-Akzent auf den Treffer-Bus, Musik am Ende +9 dB → 0 major.
- **Maßlinien zeichnen nur waagerecht:** Höhen als Typenschild oder Callout zeigen.

## Produktion (Erfahrungswerte 12.12.2026, Video 009 Stuttgart 21)
- **Render-Schleifen brauchen `< /dev/null`:** bpy liest stdin – in `while read …; do python3 scenes.py …; done < liste` brach die Schleife nach dem ersten Job ab. run_queue.sh/testframes.sh in 009 korrigiert.
- **Viele Objekte als ein Mesh:** Die Stadt im Talkessel (≈ 600 Blöcke + Fensterbänder) mit `bpy.ops` brauchte 100 s Szenenaufbau je Job; als bmesh-Batch (MeshBatch in 009/scenes.py) 1 s.
- **6 fps reichen** für langsame Kamerafahrten (minterpolate auf 24 fps): 2.713 statt 3.575 Bilder, Hallen-Szenen mit 28 Flächenlichtern ≈ 8–14 s/Bild, Studio/Schnitte 3–5 s/Bild. Gesamt ≈ 4 h.
- **Testbilder zeigen nur die Mitte:** Kameras an Szenen-Kanten (Erdkörper, Wände) landeten trotzdem im Objekt (halle_bau schwarz, kessel_park im Baum). Nach jeder Kamera-Änderung ein Testbild; während des Renderns Kontaktbögen der fertigen Shots ansehen und schwache Shots gezielt neu rendern (rerender.sh) – 6 Shots so verbessert.
- **Lichtauge im Schema:** Die Kelche sind als Trompete mit leuchtendem Ring zwischen Kelch-Oberkante und Dachloch gebaut (Schema). Lochränder nach dem Löschen der Gitterflächen radial auf den Kreis ziehen, sonst Sägezahn.
- **Balken-Motion-Clips:** Beschriftungen über ~14 Zeichen werden abgeschnitten („Durchgangsbahnhof“), Einheit „Mrd. €“ bricht um – kurze Beschriftungen, Einheit im Titel.
- **YouTube-Beschreibung: Grenze sind 5.000 BYTES**, nicht Zeichen (Umlaute, „•“, „–“ zählen doppelt/dreifach). describe.py gibt jetzt beides aus.
- **Effektdichte:** 10,2/min beim ersten Mix (Typenschild-Klicks alle 11 s, alle Motion-Sounds) → Typenschild-Klick-Abstand 20 s, nur erster Motion-Sound je Clip, 4 statt 6 Musikpausen → 7,5/min, earshot 0 major.
- **Faktencheck-Agent vor dem Einsprechen** lohnt sich: 19 Blöcke geändert, u. a. ein falscher Zeitpunkt (Frei Otto) und ein falscher Vergleich (Eierschale), bevor Stimme und Bild daran hingen.
- **Politische Stellen:** Proteste neutral formulieren (Polizeieinsatz + Verletztenzahl „laut Innenministerium“ + Gerichtsurteil), keine Bilder realer Personen, nur Karte und Typenschild.

## Produktion (Erfahrungswerte 15.12.2026, Video 010 Drei-Schluchten-Damm)
- **Ein Tal-Baustein für alle Shots:** `terrain_z()` (Talprofil + Insel + Schleusentrasse als numpy-Funktion), `dam()` aus 59 Säulenblöcken (Fugen, `grow_cols` für Zeitraffer), `reservoir()`/`ship_lock()`/`ship_lift()` trugen 30 Shots. Geländeschnitte (Schleuse) nur einbauen, wenn das Bauwerk im Shot steht – sonst bleibt eine beige Fläche.
- **Kameras gegen das Gelände rechnen:** 4 Testbilder waren schwarz (Kamera im Hang). Vor dem Testlauf `terrain_z(x, y)` an der Kameraposition prüfen.
- **Wasserflächen schneiden andere Szenen ab:** Die Stausee-Fläche (z = 175) lag über dem Hebewerk → Schatten/Schwarz. Wasserflächen als mehrere Rechtecke um Bauwerke herum legen. Kleine Bauwerke (Hebewerk, Schleusenkammer) besser als eigene lokale Szene statt im 18-km-Gelände.
- **Studio-Licht maßstabsfrei:** Flächenlichter mit festen Watt waren bei 20-m- und 180-m-Szenen falsch belichtet → Sonne (2 W) + schwache Gegenlicht-Sonne für alle Studio-Szenen.
- **400 Einzelobjekte mit je eigenem Material** (Sterne) kosteten 30 s Szenenaufbau → ein bmesh-Objekt, ein Material.
- **Sprachfehler, die der Text nicht zeigt:** „sechs Hundertstel“ sprach ElevenLabs „sechshundertstel“, „Milliardstel“ hörte die ASR als „Milliarden“. Dezimalzahlen ausschreiben („null Komma null sechs“), ASR-Abgleich (faster-whisper, Audio als numpy) vor dem Bildbau.
- **Motion-Grafiken schreiben Text groß:** „µs“ → „MS“, „175 m“ → „175 M“. Einheiten in Titeln/Flips ausschreiben („MIKROSEKUNDEN“, „175 METER“).
- **Bemaßung ist nur waagerecht** (wieder): senkrechte Höhen als Typenschild.
- **AAC hebt Spitzen um ≈ 2 dB:** Limiter 0,78 → nach AAC +1,1 dBFS (qa.py-Fehler). 0,6 war sicher, drückte aber die lautesten 3 s unter die Norm (earshot major) → 0,7 + Titelkarte als klarer Höhepunkt (+30 dB Musik-Akzent).
- **Gemini 3-flash-preview lieferte mehrfach 429/503** → Rückfall auf gemini-3.8-flash funktionierte (Timeout 180 s).
- **Rechenzeit:** Tal-Szenen 4–7 s/Bild, Erde (Nahaufnahme mit Atmosphäre) bis 8 s/Bild; Thumbnails in Blender übersprungen (KI-Motive).
