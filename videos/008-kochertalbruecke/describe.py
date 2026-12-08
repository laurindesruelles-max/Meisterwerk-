import json, os
T = json.load(open("/home/claude/mw-work/008/timeline.json"))
def ts(t): t = int(t); return f"{t // 60}:{t % 60:02d}"
ch = "\n".join(["0:00 Die höchste Brücke Deutschlands"] + [f"{ts(c['t0'])} Kapitel {c['num']}: {c['title']}" for c in T["cards"] if c["kind"] == "chapter"])
CF = "/home/claude/mw-work/008/credits.txt"
CREDITS = open(CF).read().strip() if os.path.exists(CF) else "Geräusche CC0."
D = f"""Auf der A6 in Hohenlohe sollen rund um das Kochertal alle Brücken abgerissen und neu gebaut werden – alle bis auf eine: die Kochertalbrücke, mit 185 Metern die höchste Brücke Deutschlands. Wir bauen sie in 3D nach: wie 1976 bis 1979 acht hohle Betontürme mit Kletterschalung in den Himmel wuchsen, wie der Überbau im Freivorbau über bis zu 138 Meter weite Felder wuchs, und welcher Trick einen nur 8,6 Meter schmalen Kasten eine 31 Meter breite Autobahn tragen lässt. Und wir zeigen, warum diese Brücke instand gesetzt statt abgerissen wurde – mit neuen Spanngliedern, bis zu 28 Pressen und Lagern, die bis zu 9.000 Tonnen tragen.

Kapitel
{ch}

Welches Megaprojekt sollen wir als Nächstes auseinandernehmen? Schreib es in die Kommentare!
Abonniere Meisterwerk und aktiviere die Glocke, damit du kein Video verpasst.

Quellen
• Wikipedia: Kochertalbrücke – https://de.wikipedia.org/wiki/Kochertalbr%C3%BCcke
• Regierungspräsidium Stuttgart: 40 Jahre Kochertalbrücke (2019) – https://rp.baden-wuerttemberg.de/rps/presse/artikel/15072019-verkehr-a6-kochertalbruecke-bei-geislingen-wird-40-jahre-alt/api/pdf
• Structurae: Kocher Viaduct – https://structurae.net/en/structures/kocher-viaduct
• Meyder/Hascher, Denkmalpflege in Baden-Württemberg 3/2010 – https://journals.ub.uni-heidelberg.de/index.php/nbdpfbw/article/view/11517/5371
• Ulrich-Finsterwalder-Ingenieurbaupreis 2017, Dokumentation – https://www.ernst-und-sohn.de/sites/default/files/uploads/service/info/ipb-2017_dokumentation_web.pdf
• LAP-Consult: Kochertalbrücke Geislingen – https://www.lap-consult.com/projekte/detail/kochertalbruecke-geislingen
• mageba Referenzblatt Kochertalbrücke – https://www.mageba-group.com/cz/data/docs/de_CZ/5091/Refsheet-Kochertalbr%C3%BCcke-ch-en.pdf
• Heidelberg24 (2024) – https://www.heidelberg24.de/deutschland/baden-wuerttemberg/fakten-bundesland-hoechste-bruecke-deutschland-baden-wuerttemberg-rekord-92868877.html
• RP Stuttgart: Planfeststellung A6 Kupferzell–Ilshofen (2019) – https://rp.baden-wuerttemberg.de/rps/presse/artikel/a-6-ausbau-im-streckenabschnitt-zwischen-kupferzell-und-ilshofen/wolpertshausen-/-regierungspraesidium-hat-planfeststellungsverfahren-eingeleitet/api/pdf
• Erläuterungsbericht Planfeststellung A6-4 – https://uvp-verbund.de/documents-ige-ng/igc_bw/73A9A788-07DC-4EB6-824B-BD189A520572/Unterlage%201%20-%20Erl%C3%A4uterungsbericht.pdf
• Stuttgarter Zeitung (2025): Ausbau der A6 – https://www.stuttgarter-zeitung.de/lokales/baden-wuerttemberg/marode-infrastruktur-ausbau-der-a6-soll-fahrt-aufnehmen-78893371.html
• transport-online (04/2026): Instandsetzung mit zweiphasiger Verkehrsführung – https://transport-online.de/news/a6-kochertalbruecke-instandsetzung-mit-zweiphasiger-verkehrsfuehrung-188057.html
• Heilbronner Stimme: A6-Ausbau, Baustart ab 2031 – https://www.stimme.de/hohenlohe/a6-hohenlohe-sechsspuriger-ausbau-2031-2036-patrick-schnieder-autobahn-gmbh-planfeststellung-art-5178356
• echo24 (2019): Kochertalbrücke von innen – https://www.echo24.de/baden-wuerttemberg/a6-kochertalbruecke-garantiert-noch-nicht-gesehen-12819964.html
• verkehrsrundschau (2023): Sprengung der Rahmede-Talbrücke – https://www.verkehrsrundschau.de/nachrichten/transport-logistik/sprengung-der-rahmede-talbruecke-am-7-mai-3361408
• Bundesregierung (12/2025): Eröffnung Talbrücke Rahmede – https://www.bundesregierung.de/breg-de/aktuelles/eroeffnung-talbruecke-rahmede-2401114
• BUND Kurzinfo marode Autobahnbrücken (2024) – https://bund.net/fileadmin/user_upload_bund/publikationen/mobilitaet/kurzinfo-marode-autobahn-bruecken-bund.pdf
• ZDFheute: Kirchturm-Rekord Ulm/Barcelona – https://www.zdfheute.de/panorama/kirchturm-ulm-barcelona-rekord-100.html
• National Park Service: Statue of Liberty Statistics – https://home.nps.gov/stli/learn/historyculture/statue-statistics.htm

3D-Animation: eigene Blender-Szenen, vereinfacht, Schema-Darstellungen sind gekennzeichnet. Echte Clips: Pixabay (Pixabay Content License).
Musik: eigene Meisterwerk-Tracks. Stimme: KI (ElevenLabs).
{CREDITS}
"""
open("/home/claude/mw-work/008/description.txt", "w").write(D)
print(D)
print(len(D), "Zeichen")
