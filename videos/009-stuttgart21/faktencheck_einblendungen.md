# Faktencheck Einblendungen, Thumbnails, Titel, Beschreibung – Stuttgart 21 (Stand 12.12.2026)

Geprüft: beats.py (Dict B), main.py (MOP und Titelkarte), Thumbnail-Texte, Titel-Varianten, /home/claude/mw-work/009/description.txt. Der Sprechtext ist nicht Teil dieser Prüfung (siehe faktencheck_skript.md).
„ja“ = korrekt; „teilweise“ = Kern stimmt, Text ungenau oder missverständlich; „nein“ = falsch oder nicht belegt. Korrektur „–“ = keine Änderung nötig.

Quellen-Kürzel (zusätzlich zu faktencheck_skript.md):
- DB-PM 2026: https://www.deutschebahn.com/de/presse/pressestart_zentrales_uebersicht/Stuttgart-21-Deutsche-Bahn-stellt-Inbetriebnahmeplan-neu-auf--13956556 (Stufenplan, 14,5 Mrd., +3 Mrd.)
- DB-Faktenblatt: https://www1.deutschebahn.com/resource/blob/9912060/7f5297e5d89905fbda2f7f02a2e844b4/Faktenblatt_Stuttgart_21-data.pdf („acht zu- bzw. abführende Gleise“ statt „fünf“; 59 km / rund 51 km Talkessel; 8 statt 27 min; 100 ha)
- EBO § 7 Abs. 2: https://www.gesetze-im-internet.de/ebo/BJNR215630967.html (Bahnhofsgleise „soll“ bei Neubauten 2,5 ‰ nicht überschreiten)
- Tagesspiegel 20.12.2023 („rund elf Milliarden“): https://www.tagesspiegel.de/jetzt-sind-es-elf-milliarden-euro-bahn-informiert-uber-weitere-mehrkosten-von-stuttgart-21-10958221.html
- Herrenknecht: https://herrenknecht.com/en/newsroom/pressreleasedetail/about-turn-for-suse-in-the-filder-tunnel (10,82 m, rund 120 m, rund 2.000 t, 155 m, 3,4 km Oströhre)
- kessel.tv: https://kessel.tv/blaue-deeskalation-das-stuttgart-21-grundwassermanagement/ („in der Regel“ 4,5 m, über Hauptverkehrsstraßen 5,5 m; 17 km)
- Baunetz: https://www.baunetzwissen.de/gerueste-und-schalungen/objekte/verkehr/gleishalle-im-neuen-hauptbahnhof-stuttgart-7720215 (je Stütze rund 32.000 Stäbe, rund 11.000 Formen; über 80 Schalkörper je Kelch; 3 Abschnitte)
- ingenieur.de Lichtaugen: https://www.ingenieur.de/technik/fachbereiche/bau/einmalig-die-lichtaugen-und-kelchstuetzen-von-stuttgart-21/ (23 × 21 m, 4 × 17,5 m; 12 m)
- baulinks 14.08.2025 (alle 27 Lichtaugen sichtbar): https://www.baulinks.de/webplugin/2025/1113.php4
- StZ 02.07.2024 (Lichtaugen-Arbeiten laufen auch nach Eröffnung weiter): https://www.stuttgarter-zeitung.de/lokales/stuttgart/stuttgart-21-drei-von-27-lichtaugen-am-hauptbahnhof-sind-enthuellt-78906077.html
- StZ 19.04.2025 (Probebetrieb mit Zügen im Tiefbahnhof vor Eröffnung geplant): https://www.stuttgarter-zeitung.de/lokales/stuttgart/tage-der-offenen-baustelle-run-auf-s-21-baustelle-probebetrieb-ab-oktober-79130743.html
- Presseportal/RP 26.08.2010 (Frei Otto vor rund einem Jahr ausgestiegen, Sicherheitsbedenken, Baustopp): https://www.presseportal.de/pm/30621/1670631
- ingenieur.de 27.06.2026, Überschrift „Deutschlands größtes Bahnprojekt“: https://www.ingenieur.de/technik/fachbereiche/bau/stuttgart-21-deshalb-ist-deutschlands-groesstes-bahnprojekt-so-kompliziert/ (nur Titel geprüft, Seite nicht abrufbar)
- Deine Bahn 03/2022 (ETCS L2 ohne Signale, Sperrsignale bleiben): https://Digitale-Schiene-Deutschland.de/Downloads/deine-bahn_2022-03-028-ETCS%20Level%202%20ohne%20-Signale-%20in%20einem%20gro%C3%9Fen%20Knoten.pdf
- Weitere Kürzel (IM BW, LTO, Schwäbische, Tagesspiegel 19.11.2025, Kontext, Ingenhoven, DB-PDF Kelch 2023, Bezug 24, Gastel): siehe faktencheck_skript.md

## 1. beats.py (Dict B)

| Ort | Text | stimmt? | Quelle | Korrektur (exakter Ersatztext) |
|---|---|---|---|---|
| h1 plate | 28 KELCHE / WEISSBETON · UNTER DER ERDE | ja | DB-PDF Kelch 2023; Ingenhoven | – |
| h2 laser | 3. JUNI 2023 · STUTTGART | ja | DB-PDF Kelch 2023 | – |
| h2 plate | ≈ 100 / MISCHERLADUNGEN | ja | DB-PDF Kelch 2023 | – |
| h3 plate | DEZ. 2031 / ERSTER ZUG (AKTUELLER PLAN) | teilweise | DB-PM 2026 (Dez. 2031 Eröffnung Hbf, Fernverkehr und großer Teil Regionalverkehr); StZ 19.04.2025 (Probefahrten mit Zügen im Tiefbahnhof vor Eröffnung geplant) | Nicht der erste Zug überhaupt, sondern die Eröffnung: sub="ERÖFFNUNG (AKTUELLER PLAN)" |
| h5 laser | KELCH FÜR KELCH | ja | – | – |
| 101 laser | STUTTGART · TALKESSEL | ja | – | – |
| 102 plate | 16 GLEISE / KOPFBAHNHOF | ja | Ingenhoven | – |
| 102 call | PRELLBOCK | ja | – | – |
| 103 laser | UM 90° GEDREHT | teilweise | Stadt Stuttgart: „um rund 90°“ | text="UM RUND 90° GEDREHT" |
| 103 plate | ≈ 12 m / UNTER DER ERDE | ja | ingenieur.de (12 m); Stadt Stuttgart (rund 11 m), „≈“ deckt das ab | – |
| 104 laser/call | DURCHGANGSBAHNHOF / TUNNEL UNTER DEN HÜGELN | ja | DB-Faktenblatt | – |
| 105 plate | ≈ 100 HEKTAR / WERDEN FREI | ja | DB-Faktenblatt (100 ha) | – |
| 107 call | ZULAUFGLEISE | ja | DB-Faktenblatt | – |
| 108 laser/call | BAUGRUBE / GRUNDWASSER | ja | StZ Grundwassermanagement | – |
| 201 plate | ≈ 44 MIO. LITER / MINERALWASSER PRO TAG | ja | Stadt Mineralwasser | – |
| 201 call | MINERALWASSER | ja | – | – |
| 202 plate | 13 / ANERKANNTE HEILQUELLEN | ja | Stadt Mineralwasser (13 staatlich anerkannte Heilquellen) | – |
| 203 call | PUMPE / DRUCK VON UNTEN | ja (Schema) | StZ Grundwassermanagement | – |
| 204 laser | 17 KM LEITUNGEN | ja | kessel.tv (17 km, davon 12 km sichtbar) | – |
| 204 plate | 4,5 m / ÜBER DER STRASSE (MEIST) | teilweise | kessel.tv: „in der Regel“ 4,5 m Höhe, über Hauptverkehrsstraßen aber 5,5 m. „Über der Straße“ passt gerade zu den Straßenquerungen nicht. | sub="AUF STELZEN (MEIST)" |
| 205 call | BRUNNEN | ja | StZ Grundwassermanagement | – |
| 207 laser | UNTER DEN HÜGELN … | ja | – | – |
| 301 plate | ≈ 59 KM / TUNNELRÖHREN | ja | DB-Faktenblatt | – |
| 301 laser | ≈ 51 KM IM TALKESSEL | ja | DB-Faktenblatt („rund 51 Kilometer Tunnelröhren im Stuttgarter Talkessel“) | – |
| 302 plate | > 150 m / HÖHENUNTERSCHIED | ja | Herrenknecht (155 m) | – |
| 303 laser | TUNNELBOHRMASCHINE „SUSE“ | ja | Herrenknecht | – |
| 303 plate | 10,8 m / DURCHMESSER · ≈ 2.000 t | ja | Herrenknecht (10,82 m; rund 2.000 t) | – |
| 304 laser | ZERLEGT · GEWENDET | ja | Herrenknecht | – |
| 304 plate | 3,4 KM / ZURÜCK IN DER 2. RÖHRE | ja | Herrenknecht (3,4 km Oströhre) | – |
| 305 laser/call | ANHYDRIT / WASSER → GIPS | ja | StZ Anhydrit | – |
| 306 plate | BIS + 60 % / VOLUMEN | ja | ingenieur.de Probleme | – |
| 306 call | SOHLE HEBT SICH | ja | StZ Anhydrit | – |
| 307 | FILDERTUNNEL / DAMMRING | ja | StZ Anhydrit | – |
| 308 | FEUERBACHER TUNNEL / KNAUTSCHZONE | ja | StZ Anhydrit | – |
| 309 laser | DIE HALLE | ja | – | – |
| 401 call | LICHTAUGEN | ja | DB-PDF Kelch 2023 | – |
| 402 laser | FREI OTTO · SEIFENHAUT | ja | ingenieur.de Lichtaugen; Ingenhoven | – |
| 402 call | MINIMALFLÄCHE | ja | Seifenhaut bildet Minimalflächen (Formfindungsprinzip) | – |
| 403 plate | 28 KELCHE / JE ≈ 32 m BREIT | ja | DB-PDF Kelch 2023 | – |
| 403 plate | BIS 12 m / HOCH | ja | DB-PDF Kelch 2023 | – |
| 404 plate | 40 cm / SCHALE ZWISCHEN DEN KELCHEN | ja | Ingenhoven | – |
| 404 dim | ≈ 35 m SPANNWEITE | ja | Ingenhoven | – |
| 405 call | LICHTAUGE | ja | – | – |
| 405 plate | BIS 21 m / DURCHMESSER | ja | ingenieur.de Lichtaugen (23 Regel-Lichtaugen 21 m, 4 flache 17,5 m) | – |
| 405b plate | ≈ 15 °C / LUFT AUS DEN TUNNELN | ja | Ingenhoven („ganzjährig ca. 15 Grad warme Tunnelströmung“) | – |
| 406 laser | KEINE GERADE FLÄCHE | ja | – | – |
| 501 laser | 8-ACHS-ROBOTER · HOLZ | ja | Züblin | – |
| 501 call | BRETTSPERRHOLZ | ja | Baunetz | – |
| 502 plate | > 80 / SCHALUNGSKÖRPER JE KELCH | ja | Baunetz („über 80 großformatige Schalkörper“ je Kelch) | – |
| 502 plate | > 1.000 m² / SCHALUNG | ja | Bezug 24 (über 1.000 m² je Kelch) | – (optional sub="SCHALUNG JE KELCH") |
| 503 plate | BIS 350 t / STAHL JE KELCH | ja | DB-PDF Kelch 2023 | – |
| 503 plate | ≈ 32.000 / STÄBE · ≈ 11.000 FORMEN | ja | Baunetz (je Stütze) | – |
| 504 plate | BIS 800 m³ / BETON JE KELCH | ja | DB-PDF Kelch 2023 (510–800 m³) | – |
| 504 laser | 3 ABSCHNITTE | ja | Baunetz (Fuß, Kelch, Ring) | – |
| 506 call | BAUGRUND | ja | ingenieur.de Lichtaugen (Zweifel am Baugrund); RP 2010 nennt nur „Sicherheitsbedenken“ | – |
| 507 laser | DAS DACH STEHT · SEIT 2023 | ja | DB-PDF Kelch 2023 (Rohbau aller Kelche fertig) | – |
| 601 call | GEFÄLLE | ja | – | – |
| 602 plate | ≈ 15 ‰ / GEFÄLLE | ja | Bundestag hib (15,1 ‰) | – |
| 602 plate | > 6 m / AUF 420 m BAHNSTEIG | ja | 420 m × 15 ‰ = 6,3 m; Ingenhoven ca. 6,5 m | – |
| 603 laser | GENEHMIGT (EBA) | ja | Gastel (Planfeststellungsbeschluss EBA 28.01.2005); ingenieur.de Probleme | – |
| 604 laser | SCHLOSSGARTEN | ja | LTO | – |
| 606 laser | HALLE · TUNNEL · BRÜCKEN | ja | – | – |
| 701 laser | DIGITALER KNOTEN STUTTGART | ja | DB-Faktenblatt | – |
| 701 call | SIGNALE FALLEN WEG | teilweise | Deine Bahn 03/2022: ETCS L2 ohne Signale, aber Sperrsignale und ETCS-Tafeln bleiben | text="HAUPTSIGNALE FALLEN WEG" |
| 702 laser | ETCS · PER FUNK | ja | Deine Bahn 03/2022 (ETCS Level 2, Funk) | – |
| 702 call | FÜHRERSTAND | ja | – | – |
| 703 plate | ZULASSUNG? / NEUE STELLWERKSTECHNIK | ja | Tagesspiegel 19.11.2025 | – |
| 705 laser | MÄNGEL BEI PLANUNG | ja | DB-PM 2026 | – |
| 707 call | ÜBER DAS DACH | ja | DB-PM 2026 (Weg über das Dach ab Dez. 2027) | – |
| 708 laser | DEZEMBER 2031 | ja | DB-PM 2026 | – |

## 2. main.py (MOP und Titelkarte)

| Ort | Text | stimmt? | Quelle | Korrektur (exakter Ersatztext) |
|---|---|---|---|---|
| Titelkarte | STUTTGART 21 – Der Bahnhof unter der Stadt | ja | Stadt Stuttgart (rund 11 m tief) | – |
| kosten | KOSTEN STUTTGART 21 · MRD. EURO: 1995 2,5 / 2009 4,5 / 2023 11 / 2026 14,5 | ja | Kontext (1995: 2,502 Mrd. €); heise/Tagesspiegel (2009: 4,526 Mrd.); Tagesspiegel 20.12.2023 („rund elf Milliarden“); DB-PM 2026 (14,5 Mrd.). Alle Werte sind Schätzungen/Prognosen des jeweiligen Jahres, nominal. | – (optional label="KOSTENSCHÄTZUNGEN STUTTGART 21") |
| fragen | 12 METER unter der Stadt / MINERALWASSER darunter / KEIN ZUG bis 2031 / WIE? | ja | ingenieur.de (12 m); Stadt Mineralwasser; DB-PM 2026 | – (optional „bis Ende 2031“) |
| gleise | BAHNSTEIGGLEISE · ANZAHL: Kopfbahnhof 16 / Durchgangsbahnhof 8 | ja | Ingenhoven | – |
| zulauf | ZULAUFGLEISE · GLEISE IN DEN BAHNHOF: bisher 5 / künftig 8 | teilweise | DB-Faktenblatt: „fünf zu- bzw. abführende Gleise“ → „acht zu- bzw. abführende Gleise“. „In den Bahnhof“ unterschlägt die abführenden. | "title": "ZU- UND ABFÜHRENDE GLEISE" |
| quellen | HEILQUELLENSCHUTZGEBIET · STUTTGART; Pins HAUPTBAHNHOF, BAD CANNSTATT | ja | Stadt Mineralwasser; Koordinaten plausibel (Hbf 48,784/9,181; Bad Cannstatt 48,805/9,214) | – |
| kreislauf | GRUNDWASSERMANAGEMENT: ABPUMPEN → REINIGEN → BRUNNEN → ZURÜCK IN DEN BODEN | ja | StZ Grundwassermanagement | – |
| wasser | GRUNDWASSER · MIO. KUBIKMETER (RUND): zuerst erwartet 3 / nach neuen Bohrungen 6,8 | ja | StZ Grundwassermanagement | – |
| filder | FILDERTUNNEL · 9,5 KM · HBF – FLUGHAFEN; Pins HAUPTBAHNHOF, FLUGHAFEN | ja (vereinfacht) | Herrenknecht (rund 9,5 km). Der Tunnel endet auf der Filderebene vor dem Flughafen, Linie zum Flughafen-Pin ist Schema. Koordinaten plausibel. | – |
| fahrzeit | HBF – FLUGHAFEN · MINUTEN (RUND): heute 27 / künftig 8 | ja | DB-Faktenblatt | – |
| tunnel | Alle Tunnel im Talkessel … / TUNNEL IM KESSEL → GEGRABEN / OKTOBER 2022 · NACH 9 JAHREN | ja | Schwäbische 05.10.2022 | – |
| wettbewerb | WETTBEWERB 1997: INGENHOVEN Architekt · Sieger / SCHALENDACH 28 Kelchstützen / FREI OTTO Formfindung / EIN DACH AUS KELCHEN | ja | Ingenhoven | – |
| kelche | KELCHSTÜTZEN 28 · OKT. 2018 – JUNI 2023 · RUND 5 MONATE JE KELCH | ja | Bezug 24 (rund 5 Monate, erste Stütze Okt. 2018); Züblin; DB-PDF Kelch 2023 (Juni 2023). Hinweis: erster Kelch brauchte 1,5 Jahre, „rund“ deckt den Regelfall. | – |
| otto | Frei Otto … / FREI OTTO → AUSSTIEG 2009 / BEDENKEN WEGEN DES BAUGRUNDS | ja (Grund sekundär belegt) | RP/Presseportal 26.08.2010 (Ausstieg vor rund einem Jahr, Sicherheitsbedenken); ingenieur.de Lichtaugen (Baugrund) | – |
| promille | GLEISNEIGUNG IM BAHNHOF · PROMILLE: Regelwert (EBO) 2,5 / Stuttgart 21 (rund) 15 | teilweise | EBO § 7 Abs. 2: Bahnhofsgleise „sollen“ bei Neubauten 2,5 ‰ nicht überschreiten. Das ist ein Soll-Höchstwert, kein „Regelwert“ (klingt nach üblichem Wert). | Balkentext "Höchstwert laut EBO (Soll)" statt "Regelwert (EBO)" |
| schlossgarten | 30. SEPTEMBER 2010 · SCHLOSSGARTEN; Pins HAUPTBAHNHOF, SCHLOSSGARTEN | ja | LTO | – |
| urteil | Fünf Jahre später … / POLIZEIEINSATZ → RECHTSWIDRIG / VERWALTUNGSGERICHT STUTTGART, 2015 | ja | Schwäbische (VG Stuttgart 18.11.2015) | – |
| abstimmung | VOLKSABSTIMMUNG 27.11.2011 · AUSSTIEG DES LANDES?: Ja 41,1 / Nein 58,9 | ja | IM BW | – |
| nein | Nein heißt hier … / NEIN → WEITERBAUEN / DAS LAND BLEIBT IM PROJEKT | ja | IM BW | – |
| absage | 19. November 2025 … / ERÖFFNUNG DEZ. 2026 → ABGESAGT / BAHNCHEFIN EVELYN PALLA | ja | Tagesspiegel 19.11.2025 | – |
| plus | GESAMTKOSTEN (PROGNOSE 2026) 14,5 MRD. € / RUND 3 MRD. MEHR ALS ZUVOR | ja | DB-PM 2026 | – |
| vergleich | KOSTEN · MRD. EURO: Schätzung 1995 2,5 / Prognose 2026 14,5 | ja | Kontext; DB-PM 2026 (nominal, ohne Inflation) | – |
| stufen | STUFENPLAN: 2027 · WEG ÜBER DAS DACH / 2030 · FLUGHAFEN / 2031 · HAUPTBAHNHOF / 2033 · PFAFFENSTEIGTUNNEL | ja | DB-PM 2026 (Dez. 2027 Fußverbindung über das Dach; Dez. 2030 Fernbahnhof Flughafen; Dez. 2031 neuer Hbf; Dez. 2033 Pfaffensteigtunnel) | – |
| D2 309/506/604/704/705 | GEGRABEN OKT. 2022; AUSSTIEG 2009; 30. SEPTEMBER 2010; POLIZEIEINSATZ/RECHTSWIDRIG; ABGESAGT; GESAMTKOSTEN | ja | wie oben | – |
| Schema-Hinweis | Schema – Höhe 10-fach überhöht | nicht prüfbar (Render-Geometrie) | – | – |

## 3. Thumbnails

| Ort | Text | stimmt? | Quelle | Korrektur (exakter Ersatztext) |
|---|---|---|---|---|
| Thumb A | 14,5 MRD. € / KEIN ZUG?! | teilweise | DB-PM 2026. 14,5 Mrd. sind Kosten des Gesamtprojekts (Tunnel, Flughafen, Bahnhof), nicht der Halle allein. „KEIN ZUG“ ohne Zeitbezug klingt endgültig. | „14,5 MRD. € / NOCH KEIN ZUG“ |
| Thumb B | DACH FERTIG. / ZUG ERST 2031? | teilweise | DB-PDF Kelch 2023 (Rohbau Kelche fertig 2023); baulinks 08/2025 (alle 27 Lichtaugen sichtbar); StZ 07/2024 (Lichtaugen-Ausbau läuft bis nach Eröffnung). „Fertig“ ist zu stark, „steht“ ist belegt. | „DACH STEHT. / ZUG ERST 2031?“ |
| Thumb C | BAHNHOF / UNTER DER STADT | ja | Stadt Stuttgart | – |
| Motiv | KI-Bild einer Kelchstützen-Halle | ja, wenn gekennzeichnet | description.txt kennzeichnet „Thumbnail: KI-generiertes Bild“ | – |

## 4. Titel-Varianten

| Ort | Text | stimmt? | Quelle | Korrektur (exakter Ersatztext) |
|---|---|---|---|---|
| Titel 1 | 14,5 Milliarden für einen Bahnhof, in dem kein Zug hält | nein (irreführend) | DB-PM 2026: 14,5 Mrd. = Gesamtwertprognose des Projekts Stuttgart 21 (rund 59 km Tunnelröhren, Flughafenbahnhof, Strecken), nicht „für einen Bahnhof“. „kein Zug hält“ klingt endgültig. | „Stuttgart 21: 14,5 Milliarden – und noch hält hier kein Zug“ |
| Titel 2 | Stuttgart 21: Das Dach ist fertig – warum fährt hier erst 2031 ein Zug? | teilweise | „Dach fertig“ s. Thumb B. Probefahrten mit Zügen im Tiefbahnhof waren vor der Eröffnung geplant (StZ 19.04.2025); belegt ist nur: planmäßig halten Züge ab Dez. 2031 (DB-PM 2026). | „Stuttgart 21: Das Dach steht – warum hält hier erst 2031 ein Zug?“ |
| Titel 3 | Wie man einen Hauptbahnhof unter eine Stadt baut (Stuttgart 21) | ja | – | – |
| Titel 4 | Der teuerste Bahnhof Deutschlands: So wird Stuttgart 21 wirklich gebaut | nein (nicht belegt) | Kein Beleg für „teuerster Bahnhof“; die 14,5 Mrd. betreffen das Gesamtprojekt. Belegt ist die Bezeichnung „Deutschlands größtes Bahnprojekt“ (ingenieur.de 27.06.2026, Überschrift). | „Deutschlands größtes Bahnprojekt: So wird Stuttgart 21 wirklich gebaut“ |

## 5. Beschreibung (description.txt)

| Ort | Text | stimmt? | Quelle | Korrektur (exakter Ersatztext) |
|---|---|---|---|---|
| Absatz 1, Satz 1 | Unter Stuttgart steht ein fertiges Dach: 28 Kelchstützen aus weißem Beton, die letzte betoniert am 3. Juni 2023. | teilweise | DB-PDF Kelch 2023; StZ 07/2024 (Ausbau Lichtaugen läuft weiter). „fertiges Dach“ zu stark. | „In Stuttgart steht ein Bahnhofsdach aus 28 Kelchstützen aus weißem Beton, die letzte betoniert am 3. Juni 2023.“ |
| Absatz 1, Satz 2 | Doch ein Zug soll hier nach aktuellem Plan erst im Dezember 2031 halten – und die Kosten liegen inzwischen bei 14,5 Milliarden Euro (Prognose). | ja | DB-PM 2026 | – |
| Absatz 1, Satz 3 | … wie man einen Kopfbahnhof um 90 Grad dreht … | teilweise | Stadt Stuttgart („um rund 90°“) | „… wie man einen Kopfbahnhof um rund 90 Grad dreht …“ |
| Absatz 1, Rest | Mineralwasser geschützt; Anhydrit hebt Tunnel; Suse unter der Erde gewendet; Kelche; Zeitplan | ja | StZ; Herrenknecht; DB-PM 2026 | – |
| Kapitelmarken | 0:53 / 2:08 / 3:20 / 5:02 / 6:21 / 7:39 / 8:55 | ja | timeline.json (53,3 / 128,4 / 200,9 / 302,8 / 381,7 / 459,1 / 535,5 s) | – |
| Quellenliste | 19 Quellen | ja | URLs entsprechen faktencheck_skript.md | – (optional ergänzen: EBA-Genehmigung, Gastel https://www.matthias-gastel.de/brief-ans-eba-zur-gleisneigung-bei-stuttgart-21/) |
| Kennzeichnung | Schema-Hinweis, überhöhter Gefälle-Schnitt, Pixabay, KI-Thumbnail, KI-Stimme, Geräusch-Lizenzen | ja | – | – |

Nicht abrufbar: gesetze-im-internet.de/ebo/__7.html (Freigabe nicht erteilt; Wortlaut über die Gesamtfassung geprüft), ingenieur.de „Deutschlands größtes Bahnprojekt“ (nur Überschrift). Ob vor Dez. 2026 bereits Probefahrten im Tiefbahnhof stattfanden, ließ sich nicht klären; deshalb die Formulierungen mit „hält“ und „Eröffnung“ statt „fährt“ und „erster Zug“.
