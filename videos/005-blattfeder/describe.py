import json
T = json.load(open("/home/claude/mw-work/005/timeline.json"))
def ts(t): t = int(t); return f"{t // 60}:{t % 60:02d}"
ch = "\n".join(["0:00 Stahl, der eine Million Mal biegt"] + [f"{ts(c['t0'])} Kapitel {c['num']}: {c['title']}" for c in T["cards"] if c["kind"] == "chapter"])
D = f"""Eine Lkw-Blattfeder biegt sich bei jedem Schlagloch durch und springt zurück – im Prüfstand eine Million Mal. Wir zeigen in 3D, wie aus einem Stab Federstahl eine Blattfeder wird: Walzen nach einer Parabel, Federauge rollen, absichtlich krumm biegen, in Öl härten, anlassen – und zum Schluss der Kugelhagel, der die Lebensdauer vervielfacht.

KAPITEL
{ch}

Welches Bauteil sollen wir als Nächstes auseinandernehmen? Schreib es in die Kommentare!
Abonniere Meisterwerk und aktiviere die Glocke, damit du kein Video verpasst.

QUELLEN
• Saarstahl Datenblatt 52CrMoV4 (Blattfedern, Analyse, Härten 830–860 °C in Öl, Anlassen 430–500 °C, Zugfestigkeit 1.400–1.700 N/mm²) – https://www.saarstahl.com/app/uploads/2024/03/20160318101701-52CrMoV4-51CrMoV4-.pdf
• DBU-Abschlussbericht AZ 25933, Federnwerk (Ablauf Parabellenker: Zuschnitt 60–100 cm, Erwärmen ≈ 1.000 °C, Parabelwalze, Lochen, Auge rollen, Ölhärten ab 830 °C; Bedarf ≈ 1,4 Mio. Parabellenker/Jahr in Europa für Auflieger/Anhänger, je ≈ 35 kg) – https://opac.dbu.de/ab/DBU-Abschlussbericht-AZ-25933.pdf
• Canara Springs: Fertigungsprozess Blattfedern (Austenitisieren 30–35 min, Ölhärten, Anlassen 60 min, Kugelstrahlen, Setzen) – https://canarasprings.in/process/
• Schomäcker Federnwerk: Parabelfeder ≈ 30 % leichter als Trapezfeder – https://www.wirtschaftsforum.de/produkte/schomaecker-federnwerk-gmbh/parabelfeder
• The Shot Peener: Kugelstrahlen von Blattfedern (ungestrahlt höchstens 250.000, gestrahlt über 1 Mio. Lastwechsel) – https://www.shotpeener.com/library/pdf/1982016.pdf
• The Shot Peener: Spannungsstrahlen an Blattfedern (Druckeigenspannung, Wirktiefe ≈ 0,6 mm, Strahlmittel S330/S170 – nach SAE J444 ≈ 0,84 bzw. 0,43 mm Kugeldurchmesser) – https://www.shotpeener.com/library/pdf/2022053.pdf
• UIC 517 (Blattfedern für Eisenbahnfahrzeuge, Dauerversuch 1 Mio. Lastwechsel für nicht genormte Federn) – https://softbank.iust.ac.ir/Railway/Codes/UIC%20codes/UIC%201999-2007/anglais%202/e517.pdf
• StVZO § 34 (zulässiges Gesamtgewicht, Kfz mit mehr als drei Achsen 32 t) – https://www.gesetze-im-internet.de/stvzo_2012/__34.html
• Herstellerdatenblatt eines Vierachs-Kippers 8x4 (Vorderachsen je 8,0 t, Blattfedern) – https://gelecekdiyarbakir.mercedes-benz-trucks.com/content/dam/brandhub/global/files/bauma-2025/Ressenig-Fahrzeugbau-GmbH-Arocs-4153-K-8x4-4-Kipper--EN.pdf.coredownload.pdf
• eurotransport: Leichtbau (GFK-Blattfeder 18 statt 67 kg) – https://www.eurotransport.de/artikel/leichtbau-nimm-s-leicht-6642461.html
• Wikipedia: Leaf spring (Geschichte, Reibung, Holzeinlagen, Messer aus Federn, Volvo XC90) – https://en.wikipedia.org/wiki/Leaf_spring
• Wikipedia: Obadiah Elliott (Patent 1804) – https://en.wikipedia.org/wiki/Obadiah_Elliott · Grace's Guide – https://gracesguide.co.uk/Obadiah_Elliot
• Wikipedia: Corvette leaf spring – https://en.wikipedia.org/wiki/Corvette_leaf_spring
• Eigene Rechnungen (gerundet): Biegesteifigkeit ~ Dicke³ (27 : 3); 1.500 N/mm² × 100 mm² ≈ 150 kN ≈ 15 t; Parabelprofil aus gleicher Biegespannung (Dicke ~ √Abstand vom Ende).

Alle 3D-Animationen sind eigene Blender-Szenen und vereinfachte Schemata (nicht maßstäblich).
Echte Clips: Pixabay (Pixabay Content License). Sounds: Freesound – „diesel truck pass.wav“ von THE_bizniss (CC BY 3.0), „Horse carriage on city street.wav“ von Owl (CC BY 4.0), „Metal_Saw_01.wav“ von dheming (CC BY 4.0), „Hydraulic Press“ von Luan-Van-Den-Berg (CC BY 4.0), „Hot Knife Quenched in Water“ von Clearwavsound (CC BY 3.0); weitere Geräusche CC0. Musik: eigene Produktion.
Dieses Video ist unabhängig produziert und steht in keiner Verbindung zu den genannten Unternehmen; Markennamen dienen nur der Beschreibung.

#Blattfeder #Lkw #Fertigung #SoEntsteht #Meisterwerk"""
open("description.txt", "w").write(D); print(len(D))
