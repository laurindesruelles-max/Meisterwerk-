# Faktencheck Einblendungen 010 – Drei-Schluchten-Damm

Stand: 15.12.2026. Geprüft wurden: beats.py (B und D2), main.py (MOP, Titelkarte), script.py (Kapitelnamen CH), shots.py (Bildbeschreibungen), Titel- und Thumbnail-Kandidaten. Grundlage sind recherche.md und faktencheck_skript.md, dazu eigene Prüfung per Web (Al Jazeera 2020, SKF „The big lift“, China Daily 16.06.2003, CAE 2001 zur Schleusenböschung).
Legende: ja / teilweise / nein. Unter „Korrektur“ steht ein Vorschlag nur dort, wo eine Änderung nötig oder sinnvoll ist.

## Nötige Änderungen (Kurzliste)

| Datei · Stelle | alt | neu | Grund |
|---|---|---|---|
| beats.py · 607 (2. Schild) | big „≈ 400 t“, sub „BEWEGEN DIE MOTOREN“ | big „≈ 400 t“, sub „TRAGEN DIE ANTRIEBE NUR NOCH“ (oder „REST FÜR DIE ANTRIEBE“) | SKF: Ritzel und Zahnstangen „only carry about 400 tonnes“. Bewegt wird die ganze Masse (Trog plus Gegengewicht, rund 31.000 t). Nur der Lastüberschuss von etwa 400 t liegt auf den Antrieben. „Bewegen“ verwechselt Last bzw. Kraft mit bewegter Masse. |
| main.py · MOP „tag“ | bars [„Stausee“, 0.06], [„Beben 2004“, 2.68]; title „MIKROSEKUNDEN“ | Balkennamen „Stausee: + 0,06 (länger)“ und „Beben 2004: − 2,68 (kürzer)“, oder title „ÄNDERUNG DER TAGESLÄNGE (BETRAG, µs)“ | Das Beben hat den Tag verkürzt, der Stausee verlängert ihn. Zwei gleichartige Balken legen dieselbe Richtung nahe. Die Größe der Werte stimmt. |
| beats.py · h2 (Schild) | sub „WASSER IM STAUSEE“ | sub „STAURAUM BEI VOLLSTAU“ (oder „FASST DER STAUSEE“) | 39,3 Mrd. m³ ist das Gesamtvolumen beim Stauziel 175 m. In der Hochwassersaison wird auf 145 m abgesenkt, dann liegt weit weniger Wasser im See. |
| beats.py · 703 | sub „WELLE FLUSSABWÄRTS (OFFIZIELL)“ | sub „HOCHWASSER FLUSSABWÄRTS (OFFIZIELL)“ | Al Jazeera/Reuters: „cut downstream floodwaters by 34 percent, officials said“. Von einer Wellenspitze ist dort nicht die Rede. Kleine Präzisierung, keine Fehlaussage. |
| Titel (3) | „Der Damm, der die Erde langsamer dreht – …“ | nicht verwenden, oder „Der Damm, der rechnerisch die Erde bremst – …“ | Als Tatsache formuliert. Es ist aber eine Modellrechnung (NASA 2005, „would“), der Effekt ist nicht messbar. |

Empfohlen, aber nicht zwingend:
- beats.py 605: Laser „KREBS+KIEFER · LAHMEYER“ → „PLANUNG: KREBS+KIEFER · LAHMEYER“. So ist die Rolle klar (Generalplaner im Joint Venture, gebaut haben chinesische Firmen). Die Schreibweise „Krebs+Kiefer“ ist richtig.
- beats.py 706: sub „TAG (RECHNUNG)“ → „LÄNGERER TAG (RECHNUNG)“ und Maßlinie „≈ 2 cm POLVERSCHIEBUNG“ → „≈ 2 cm POL (RECHNUNG)“. Dann ist auch der Polwert als Rechnung gekennzeichnet.
- beats.py 602: „BIS 170 m / TIEF IN DEN GRANIT“ ist vertretbar (CAE 2001: Aushub bis 170 m tief, unten 68 m senkrecht). Genauer wäre sub „FELSWAND · DAVON 68 m SENKRECHT“.
- beats.py 202: Callout „LÄNGSDAMM“ → „LÄNGSFANGDAMM“ (Fachbegriff, Waterpower 1998).
- beats.py h4: „113 m / HÖHENUNTERSCHIED FÜR SCHIFFE“ → „BIS 113 m“, wie in Block 601. Der Höhenunterschied hängt vom Wasserstand ab.
- main.py MOP „china“: Der Punkt „DREI SCHLUCHTEN“ liegt bei 111,0° O / 30,82° N. Das ist der Damm bei Sandouping, die Schluchten selbst reichen von Fengjie (≈ 109,5° O) bis Yichang. Besser „DAMM · SANDOUPING“ oder „DREI-SCHLUCHTEN-DAMM“. Außerdem nennen shots.py 102 und beats.py D2 („Messpunkte … Yichang“) Yichang, die MOP-Karte zeigt aber Shanghai. Drehbuch und Grafik sollten übereinstimmen.
- shots.py 603: „die Stemmtore schwenken auf, das Wasser sinkt“ – andere Reihenfolge nötig: Erst gleicht sich der Wasserstand aus, dann öffnen die Tore („das Wasser sinkt, die Stemmtore schwenken auf“).

## Vollständige Tabelle

| Stelle | Text | stimmt? | Korrektur | Quelle |
|---|---|---|---|---|
| main.py Titelkarte | DREI-SCHLUCHTEN-DAMM / Die Mauer im Jangtse | ja | – | – |
| script.py CH 1 | Ein Traum seit 1919 | ja | – | NatGeo 2006; Wahby 2003 |
| script.py CH 2 | Einen Strom umleiten | ja | – | Waterpower 1998 |
| script.py CH 3 | Beton mit Eis | ja | – | Waterpower 2003 (Scheibeneis) |
| script.py CH 4 | Das größte Kraftwerk | ja (nach installierter Leistung, 22,5 GW. Medog/Yarlung Tsangpo ist noch im Bau) | – | Engineering/CAE; POWER |
| script.py CH 5–7 | Der Preis / Ein Fahrstuhl für Schiffe / Bremst er die Erde? | ja (CH 7 als Frage, die das Kapitel ehrlich beantwortet) | – | – |
| beats h1 | 2.309 m · LÄNGE DER MAUER | ja (Länge der Dammachse. Wikipedia nennt 2.335 m inkl. Anschlüssen) | – | Engineering/CAE; CTG |
| beats h2 | JANGTSE · STAUSEE | ja | – | – |
| beats h2 | 39,3 MRD. m³ · WASSER IM STAUSEE | teilweise (Wert ist das Gesamtvolumen bei 175 m, nicht der Dauerinhalt) | sub „STAURAUM BEI VOLLSTAU“ | Engineering/CAE; China Daily 2006 |
| beats h3 | NASA-RECHNUNG · 2005 | ja | – | NASA/JPL 10.01.2005 |
| beats h4 | 113 m · HÖHENUNTERSCHIED FÜR SCHIFFE | ja (Höchstwert) | optional „BIS 113 m“ | China Daily 2003; Guinness |
| beats h5 | SCHICHT FÜR SCHICHT | ja | – | – |
| beats 101 | DIE DREI SCHLUCHTEN | ja | – | – |
| beats 105 | SANDOUPING · HUBEI; INSEL ZHONGBAODAO | ja | – | Wahby 2003 |
| beats 106 | GEWICHTSSTAUMAUER; DRUCK WÄCHST MIT DER TIEFE | ja | – | Wasserbau-Grundwissen |
| beats 107 | 181 m · HÖHE · KRONE AUF 185 m ÜBER DEM MEER | ja (181 m über der Gründung, Krone auf 185 m Höhe. China rechnet hier mit einem eigenen Höhenbezug, „über dem Meer“ ist die übliche Vereinfachung) | – | Niu 2016; Sina/Changjiang 2019 („坝顶高程185m … 最大坝高181m“) |
| beats 201 | 3 BAUPHASEN · 1993 – 2009 | ja (I 1993–97, II 1998–2003, III 2003–09) | – | Waterpower 1998; Wahby 2003 |
| beats 202 | UMLEITUNGSKANAL; LÄNGSDAMM | ja | optional „LÄNGSFANGDAMM“ | Waterpower 1998 |
| beats 203 | 8. NOVEMBER 1997 | ja | – | Waterpower 1998; Engineering/CAE |
| beats 204 | BIS 60 m · WASSERTIEFE | ja | – | Engineering/CAE |
| beats 206 | BIS 74 m · HÖHE DER FANGDÄMME | ja (Höchstwert Fangdamm Phase II) | – | Waterpower 1998 |
| beats 207 | BAUGRUBE | ja | – | Waterpower 1998 |
| beats 301–303 | HYDRATATIONSWÄRME; RISS; SCHEIBENEIS | ja | – | Waterpower 2003; Engineering/CAE |
| beats 304 | ≈ 7 °C · BETON AUS DER MISCHANLAGE; KÜHLROHRE | ja (Mittel 6,8 °C) | – | Engineering/CAE; Waterpower 2003 |
| beats 305 | FÖRDERBAND | ja | – | Wahby 2003 |
| beats 306 | 5,48 MIO. m³ · BETON IM JAHR 2000 | ja | – | Engineering/CAE |
| beats 307 | ≈ 28 MIO. m³ · BETON · ≈ 11 CHEOPS-PYRAMIDEN | ja (28 ÷ 2,6 = 10,8. Je nach Abgrenzung 26,4 bis 28 Mio. m³, das „≈“ deckt das ab) | – | Engineering/CAE; IEEE Spectrum |
| beats 308 | 20. MAI 2006; 185 m · KRONE ÜBER DEM MEER | ja | – | China Daily 20.05.2006 |
| beats 401 | NOV. 2002 · KANAL ZU; JUNI 2003: DER SEE STEIGT | ja (06.11.2002; Einstau ab 01.06.2003) | – | China Daily 06.11.2002; POWER |
| beats 402 | DRUCKROHR; ≈ 10 m (Laufrad) | ja (Alstom-Laufrad 10 m bzw. 10,4 m, VGS 9,7 m) | – | POWER |
| beats 403 | 32 × 700 MW · HAUPTMASCHINEN | ja | – | Engineering/CAE; POWER |
| beats 406 | ≈ 57 % · AUSLASTUNG 2020 | ja. Nachgerechnet: 22,5 GW × 8.784 h = 197,6 TWh; 111,8 ÷ 197,6 = 56,6 % → ≈ 57 % (nur mit 32 × 700 MW = 22,4 GW: 56,8 %) | – | Waterpower 04.01.2021 (111,795 TWh); eigene Rechnung |
| beats 501 | 13 · 140 · 1.350 · STÄDTE · KLEINSTÄDTE · DÖRFER | ja (POWER. Andere Zählung bei Taipei Times: 12 Städte/Kreisstädte, 114 Gemeinden, weil anders abgegrenzt) | – | POWER |
| beats 501 | Taktuhr bis 175 m · WASSERSPIEGEL | ja (Stauziel) | – | Engineering/CAE |
| beats 503 | STEIN FÜR STEIN | ja | – | Irish Times 1997 |
| beats 504 | BAIHELIANG · FULING; SEIT 763 · WASSERSTANDS-INSCHRIFTEN; ≈ 40 m UNTER WASSER | ja | – | China Daily 18.05.2009 |
| beats 505 | QIANJIANGPING · JULI 2003; > 20 MIO. m³ · RUTSCHMASSE | ja (14.07.2003) | – | IAEG 2006; landslides.org |
| beats 601 | BIS 113 m | ja | – | China Daily 2003 |
| beats 602 | 5 STUFEN · 2 SPUREN | ja | – | Engineering/CAE |
| beats 602 | BIS 170 m · TIEF IN DEN GRANIT | ja („maximum excavation 170 m deep“, davon 68 m senkrechte Wand. Granit laut Wahby 2003) | optional sub „FELSWAND · DAVON 68 m SENKRECHT“ | CAE 2001 (engineering.org.cn/sscae/EN/Y2001/V3/I5/22); Waterpower 2001 |
| beats 603 | 280 m · KAMMERLÄNGE | ja | – | Wahby 2003; Niu 2016 |
| beats 603 | 24 × 867 t · SCHLEUSENTORE | ja („24 lock gates, each weighing 867 tons“) | – | China Daily 16.06.2003 |
| beats 605 | KREBS+KIEFER · LAHMEYER | ja (Schreibweise richtig; Joint Venture Krebs+Kiefer International und Lahmeyer International als Generalplaner 2004–2007). Rolle fehlt im Bild | optional „PLANUNG: KREBS+KIEFER · LAHMEYER“ | kuk.de; ingenieur.de 2016 |
| beats 605 | 120 m · TROG · 18 m BREIT · 3,5 m TIEF | ja (Nutzmaße; 3,5 m Wassertiefe) | – | K+K; Maritime Executive |
| beats 607 | 256 SEILE · GEGENGEWICHTE ≈ 15.500 t | ja | – | SKF („15,500-tonne counterweight“, „256 ropes via 128 double-rope pulleys“) |
| beats 607 | ≈ 400 t · BEWEGEN DIE MOTOREN | nein (Last verwechselt mit bewegter Masse) | sub „TRAGEN DIE ANTRIEBE NUR NOCH“ | SKF („pinions and toothed racks only carry about 400 tonnes of total weight instead of 15,500“) |
| beats 608 | RITZEL · ZAHNSTANGE; 8 MIN · HUB; SEIT 2016 | ja (8 min reiner Hub; Probebetrieb ab 18.09.2016) | – | SKF; Maritime Executive; K+K |
| beats 701 | 22,15 MRD. m³ · HOCHWASSER-SCHUTZRAUM | ja | – | Engineering/CAE |
| beats 702 | AUGUST 2020; 75.000 m³/s · ZUFLUSS (SPITZE) | ja | – | Al Jazeera 21.08.2020; China Daily 20.08.2020 |
| beats 703 | − 34 % · WELLE FLUSSABWÄRTS (OFFIZIELL) | teilweise (Zahl und „offiziell“ stimmen, die Quelle sagt aber „floodwaters“, nicht „Welle“) | sub „HOCHWASSER FLUSSABWÄRTS (OFFIZIELL)“ | Al Jazeera/Reuters 21.08.2020 („cut downstream floodwaters by 34 percent, officials said“) |
| beats 704 | B. F. CHAO · NASA · 2005 | ja (Benjamin Fong Chao, NASA Goddard) | – | NASA/JPL 10.01.2005 |
| beats 704 | ≈ 40 km³ · WASSER (NASA-ANNAHME) | ja (passt zu 39,3 Mrd. m³) | – | NASA/JPL 2005 |
| beats 705 | ARME AUSSEN → LANGSAMER | ja | – | Physik (Drehimpuls) |
| beats 706 | + 0,06 µs · TAG (RECHNUNG) | ja | optional „LÄNGERER TAG (RECHNUNG)“ | NASA/JPL 2005 („would increase the length of day by only 0.06 microseconds“) |
| beats 706 | ≈ 2 cm POLVERSCHIEBUNG | ja, aber ohne Hinweis, dass es eine Rechnung ist | optional „≈ 2 cm POL (RECHNUNG)“ | NASA GSFC/EurekAlert 2005 („would shift the pole … about two centimeters“) |
| beats 708 | DREI-SCHLUCHTEN-DAMM | ja | – | – |
| D2 102 | Messpunkte Chongqing, Drei Schluchten, Yichang | Widerspruch zur Grafik (MOP zeigt Shanghai statt Yichang) | Drehbuch an MOP angleichen oder Yichang ergänzen | – |
| MOP fragen | STROM ABSPERREN über 70.000 m³/s; BETON KÜHLEN 28 Mio. m³; SCHIFF HEBEN 113 m | ja | – | Engineering/CAE; Al Jazeera |
| MOP china | IDEE 1919 · SUN YAT-SEN | ja | – | NatGeo 2006; Wahby 2003 |
| MOP china | Punkte CHONGQING (106,55/29,56), SHANGHAI (121,47/31,23) | ja (Lage korrekt) | – | Koordinaten geprüft |
| MOP china | Punkt DREI SCHLUCHTEN (111,0/30,82) | teilweise (das ist der Dammstandort Sandouping, nicht die Schluchten) | Label „DAMM · SANDOUPING“ / „DREI-SCHLUCHTEN-DAMM“ | Lage des Damms 30,82° N, 111,0° O |
| MOP mao | GEDICHT 1956 → STEINMAUERN STROMAUFWÄRTS · EIN GLATTER SEE | ja | – | Mao, „Schwimmen“ (Juni 1956) |
| MOP abstimmung | VOLKSKONGRESS 3.4.1992 · Ja 1767 · Nein 177 · Enthaltung 664 | ja (Nature 1992: 664; Probe nennt 644. Nein + Enthaltung = 841 = 32 % der Abstimmenden) | – | Nature 356 (1992); Probe International |
| MOP schuett | 194.000 m³ · SCHÜTTUNG AN EINEM TAG · REKORD | ja | – | Engineering/CAE |
| MOP rekord | BETON-REKORD 2000 · 22.000 m³ an einem Tag | ja | – | Engineering/CAE |
| MOP turbinen | 32 × 700 MW · HAUPTMASCHINEN · DAZU 2 × 50 MW | ja | – | Engineering/CAE |
| MOP reaktoren | INSTALLIERTE LEISTUNG: Reaktorblock 1.400 MW, Damm 22.500 MW | ja (1.400 MW als typischer Block angenommen) | – | Engineering/CAE |
| MOP itaipu | ITAIPU 2016 → 111,8 TWh · DREI SCHLUCHTEN 2020 · ITAIPU 103,1 TWh | ja (TWh = Energie, richtig) | – | Waterpower 04.01.2021 |
| MOP menschen | UMSIEDLUNG BIS 2009 · 1,27 MIO. MENSCHEN | ja (bis Juni 2009) | – | Taipei Times 14.09.2009 |
| MOP kosten | geplant 180 / Ende 2011 207,9 Mrd. Yuan | ja (nominal) | – | China Daily 08.06.2013 |
| MOP schleusen | 5 STUFEN · RUND 3 STUNDEN | ja (Quellen: 2,5 bis 4 h) | – | China Daily 2003; SKF; Maritime Executive |
| MOP trog | ≈ 15.500 t · 120 × 18 × 3,5 m | ja | – | Engineering/CAE; SKF; K+K |
| MOP stauziel | 175 m · ÜBER DEM MEER · ERSTMALS ERREICHT (Okt. 2010) | ja (26.10.2010) | – | POWER |
| MOP tag | TAGESLÄNGE (NASA-RECHNUNG): Stausee 0,06 µs, Beben 2004 2,68 µs | teilweise (die Beträge stimmen, die Richtung ist aber entgegengesetzt: Stausee verlängert, Beben verkürzt) | Vorzeichen/„länger“ bzw. „kürzer“ in die Balkennamen schreiben | NASA/JPL 2005 („shortened … by about 2.68 microseconds“) |
| shots h1–h5, 101–107 | Bildbeschreibungen | ja (schematisch; Dom 157 m korrekt) | – | Planet Wissen |
| shots 102 | „Karte: … Yichang, Shanghai“ | Abweichung zur Grafik (siehe D2 102) | angleichen | – |
| shots 201–308 | Bildbeschreibungen | ja | – | – |
| shots 401–406 | Bildbeschreibungen | ja | – | – |
| shots 501–506 | Bildbeschreibungen | ja (503 „hangaufwärts“ ist ein Schema. Der Zhang-Fei-Tempel wurde rund 30 km flussaufwärts versetzt, das ist aber keine falsche Aussage) | – | Irish Times 1997 |
| shots 603 | „die Stemmtore schwenken auf, das Wasser sinkt“ | nein (falsche Reihenfolge: Stemmtore öffnen erst, wenn der Wasserstand ausgeglichen ist) | „das Wasser sinkt, dann schwenken die Stemmtore auf“ | Schleusenprinzip |
| shots 604–609 | Bildbeschreibungen | ja | – | – |
| shots 701–708 | Bildbeschreibungen | ja (704 „Wasserberg“ ist Schema; 706 sollte die 2 cm als Rechnung zeigen, siehe beats 706) | – | NASA/JPL 2005 |

## Titel

| Kandidat | stimmt? | Bewertung |
|---|---|---|
| (1) „Bremst dieser Damm die Erde? So baute China die Mauer im Jangtse“ | ja, als Frage | Zulässig, weil das Video die Frage ehrlich beantwortet („rechnerisch ja, messen kann man das nicht“). Zugespitzt, aber nicht falsch. |
| (2) „28 Millionen Kubikmeter Beton: Wie baut man den Drei-Schluchten-Damm?“ | ja | Faktisch am saubersten. 28 Mio. m³ ist der Projektwert (Engineering/CAE, China Daily 2006). |
| (3) „Der Damm, der die Erde langsamer dreht – Drei-Schluchten-Damm in 3D“ | teilweise / irreführend | Stellt eine nicht messbare Modellrechnung als Tatsache dar. Nicht verwenden, oder „rechnerisch“ einfügen. |
| (4) „Das größte Kraftwerk der Welt: Wie China den Jangtse absperrte“ | ja | Stimmt nach installierter Leistung (Stand Dez. 2026, Medog noch im Bau). „Absperrte“ ist der Fachbegriff für die Flusssperrung 1997. Ebenfalls sauber. |

## Thumbnails

| Kandidat | stimmt? | Bewertung |
|---|---|---|
| A „DIESER DAMM / BREMST DIE ERDE?“ | ja, als Frage | Vertretbar, wenn es zusammen mit Titel (1) läuft, weil das Video die Frage beantwortet. |
| B „28 MIO. m³ / BETON IM FLUSS“ | ja | Einheit (m³) richtig, Wert gerundet und belegt. Faktisch am saubersten. |
| C „40 MRD. TONNEN / BREMSEN DIE ERDE?“ | teilweise | 39,3 Mrd. m³ ≈ 39,3 Mrd. t; NASA rechnet mit 40 km³ ≈ 40 Mrd. t. „40“ ist also gerundet. Ohne „≈“ und ohne „Wasser“ fehlt aber, was 40 Mrd. Tonnen sind. Wenn verwendet: „40 MRD. t WASSER / BREMSEN DIE ERDE?“. |
