# Prüfbericht – 006-burj-khalifa (02.12.2026)

## 1. Technik (engine/qa.py, Endfassung)
- [x] Länge 9:48 (Minimum 8:00) · 1920×1080 · Tonspur vorhanden
- [x] Lautheit −14,1 LUFS, Spitzenpegel −2,4 dBFS
- [x] Schwarzbilder: keine (erste Fassung hatte eins bei 0:37 im dunklen Spitzen-Teaser → im Compositor aufgehellt + Zoom)
- [x] Standbild-Stellen: 1 bei 9:40 (Endkarte, gewollt)
- [x] Kontaktbogen `qa_frames.jpg` angesehen: keine Tippfehler, kein abgeschnittener Text; Endkarten-Kommentarfeld verbreitert (Text lief über); überbelichtete Mittags-Szenen per Gamma abgedunkelt
- [x] Upload-Kopie < 299 MB (3,3 Mbit/s H.264)
- [x] 13 Motion-Clips (Pflicht ≥ 8) – nach Kachel-Fehler (Remotion unter Blender-Last) ohne Last neu gebaut und Bild für Bild geprüft
- [x] 6 Pixabay-Clips (≤ 1/min), 58 Blender-Shots exakt in Shot-Länge (12 fps → 24 fps)

### Hook-Prüfung
- Thema gesagt und gezeigt: 0:00 (echter Clip Skyline + „Das ist der Burj Khalifa“) ✔ (≤ 5 s)
- Offene Frage: 0:29 „Wie also baut man 828 Meter in die Wüste?“ – Problem ab 0:07 („steht nicht auf Fels“) ✔ (Frage selbst etwas später als 15 s, Problemstellung bei 7 s)
- Versprechen: ja („am Ende weißt du, wie eine 450 t schwere Stahlnadel aus dem Turm herauswuchs“)
- Hook-Länge bis Titelkarte: 47 s (Ziel 30–45 s, knapp drüber)

### Bild-Drehbuch
`python3 engine/bilddrehbuch.py bilddrehbuch.json --kanal meisterwerk` → **OK ✅**, 122 Einstellungen, 12,6 Bild-Ereignisse/min, 0 Fehler.

### 60-%-Check
Keine Stelle > 20 s ohne neue Bewegung, Enthüllung oder offene Frage (Bild-Drehbuch: Schnitt/Overlay spätestens alle ~6 s; jedes Kapitel endet mit Rehook-Frage).

## 2. Ton (doku-ohren)
- [x] 16 neue Freesound-Sounds je Rolle im Gemini-Casting (gemini-3-flash-preview) – nur PREMIUM eingebaut; `earshot describe` für alle
- [x] earshot critique (Profil fern/Simplicissimus/Our Planet): **launch-grade, 0 critical, 0 major** (Endfassung 22/23 nach Absenken der Musik auf ≥ 16 dB unter der Stimme; Zwischenfassung 23/23; erste Fassung: Schluss-Treffer 4,6 LU zu laut → gesenkt)
- [x] sk.py check: −14,1 LUFS, 118 Schnitte, 94 % mit Ton-Ereignis innerhalb 100 ms; `qa_sound/sheet.png` angesehen
- [x] Musik unter Stimme (6 Messpunkte, 4-s-Fenster inkl. Sprechpausen): 15,9 / 16,8 / 16,4 / 14,7 / 16,8 / 19,4 dB → im Mittel ≥ 16 dB (Fenster bei 5:20 enthält eine Sprechpause mit Swell)
- [x] Ein Track je Kapitel, keine Sprünge; Kapitel-Sound industrial_electromagnetic_launcher_01 genau einmal je Kapitelkarte
- [x] Effekte ≈ 7,3/min (Ziel ~6, inkl. Motion-Ticks)
- [x] Gemini Vorschau 0–2:30: Stimme/Ducking PREMIUM, Gesamt OK (Beton „wie Wasser“ → leiser, Atmo mit Hall); Gemini Vollvideo: **PREMIUM**

## 3. Fakten
Faktencheck-Agent 1 (vor dem Einsprechen, Sprechtext): alle Aussagen belegt bis auf
| Aussage | Befund | Korrektur |
|---|---|---|
| Kräne heben bis 32 t | falsch (Zahl aus Artikel zum Jeddah Tower) | „bis zu 25 Tonnen“ (Emaar-Pressemitteilung) |
| Mast „von außen kaum machbar“ | unbelegte Begründung | „Statt ihn … hinaufzuhieven … wählen die Ingenieure einen anderen Weg“ |
| September 2008 überholt Warschau | teilweise (Datum des Überholens früher) | „Spätestens im September 2008“ |
| Fatwa ab 81. Stock | teilweise | „Oberhalb des 80. Stockwerks“ |
| Höhenänderung „im Laufe eines Tages“ | präzisiert | „innerhalb weniger Stunden“ |

Faktencheck-Agent 2 (nach dem Schnitt, nur Einblendungen + Beschreibung):
| Einblendung/Satz | Befund | Korrektur |
|---|---|---|
| TAIPEI 101 · 509 m | falsch | 508 m |
| „> 200 m FEHLEN“ + Sprechtext „noch fehlen über 200 m“ (Sept. 2008) | falsch (Turm war schon 688 m) | Einblendung „SPITZE > 200 m“, Satz neu eingesprochen: „Doch die Spitze ist noch nicht fertig.“ |
| ± 15 mm | Scheinpräzision | MAX. 15 mm |
| SALZIGER ALS MEERWASSER | haltbar, angeglichen | AGGRESSIVER ALS MEERWASSER |
| Beschreibung | Pfahlzahlen nur aus SOM, Quellen für Taipei 101/Warschau ergänzt | erledigt |
Alle übrigen ~45 Zahlen/Daten/Namen: belegt (Quellen in der Beschreibung).

## 4. Recht (Sorgfalt, keine Rechtsberatung)
- [x] Nur belegte Tatsachen über Unternehmen (Emaar, SOM, Samsung C&T nicht namentlich bewertet); Abu-Dhabi-Hilfe als zeitliche Abfolge, nicht als behauptete Begründung
- [x] Keine echten Fotos realer Personen; Figuren sind graue Maßstab-Figuren
- [x] Keine Logos; „Burj Khalifa“ nur beschreibend; Hersteller der Pumpen nicht genannt („deutscher Hersteller“); Hinweis „unabhängig produziert“ in der Beschreibung
- [x] Titel/Thumbnails: „828 Meter auf Sand“ ist durch Baugrund (schwacher Sandstein/Konglomerat) gedeckt; „Spitze wuchs von innen“ durch VSL/KHL belegt

## 5. Lizenzen
| Material | Quelle | Lizenz |
|---|---|---|
| Sprecherstimme Harrison | ElevenLabs v4 über Higgsfield | Higgsfield-Abo |
| Musik | assets/music (eigene Tracks: coldopen_tension, werkhalle_puls, praezision_ticken, aufbau_zeitraffer) | eigene Produktion, LIZENZEN.md |
| Kapitel-/Grafik-Sounds | text_click, stone_mill_grinding_01, industrial_electromagnetic_launcher_01, reveal_impact_01 (sound-bibliothek, Laurins Sounds); assets/sfx (clink, thud, lever, whoosh, woodtick, tick, sub_drop) | eigene/CC0 laut SOUNDS.md |
| Freesound CC0 | 235631 VKProduktion, 97397 jpnien, 770039 Vrymaa, 49297 domingus, 40702 dkelly99, 263829 edhutschek, 567249 iwanPlays, 340634 mickyman5000, 244983 ani_music, 112296 slugzilla | CC0 |
| Freesound CC BY 4.0 (Nennung in Beschreibung) | 160702 KeyKrusher, 831889 JotrainG, 343762 InspectorJ, 345313 liferecorded_archive, 257229 JavierZumer, 395820 Cell31_Sound_Productions | CC BY 4.0 |
| Pixabay-Videos | 31956, 3741, 37, 199375, 272519, 299162 | Pixabay Content License (keine Logos im Bild) |
| 3D | eigene Blender-Szenen, prozedurale Materialien | eigen |
| Schrift | Inter | SIL OFL |
| KI-Bilder | keine | – |

YouTube „Veränderte oder synthetische Inhalte“: **Nein nötig** – 3D-Animationen sind erkennbar Animation, keine realistisch wirkenden KI-Aufnahmen; KI-Stimme ist Erzählstimme (Laurin entscheidet).
