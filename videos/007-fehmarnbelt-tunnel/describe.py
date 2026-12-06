import json, os
T = json.load(open("/home/claude/mw-work/007/timeline.json"))
def ts(t): t = int(t); return f"{t // 60}:{t % 60:02d}"
ch = "\n".join(["0:00 73.000 Tonnen, die schwimmen"] + [f"{ts(c['t0'])} Kapitel {c['num']}: {c['title']}" for c in T["cards"] if c["kind"] == "chapter"])
CF = "/home/claude/mw-work/007/credits.txt"
CREDITS = open(CF).read().strip() if os.path.exists(CF) else "Geräusche CC0."
D = f"""Ein Stück Tunnel, 217 Meter lang und 73.000 Tonnen schwer – und es schwimmt. Zwischen Fehmarn und Lolland entsteht der längste Absenktunnel der Welt: 18 Kilometer, zusammengesetzt aus 89 Betonelementen, die an Land gegossen, über die Ostsee geschleppt und am Meeresgrund auf einen halben Zentimeter genau aneinandergedockt werden. Wir bauen den Fehmarnbelt-Tunnel in 3D nach – vom 18 km langen Graben über die Tunnelfabrik in Rødbyhavn und den Trick mit Archimedes bis zu dem Moment, in dem die Ostsee selbst die Elemente zusammenpresst. Und wir zeigen, warum Ende 2026 erst ein kleiner Teil davon am Grund liegt.

Kapitel
{ch}

Welches Megaprojekt sollen wir als Nächstes auseinandernehmen? Schreib es in die Kommentare!
Abonniere Meisterwerk und aktiviere die Glocke, damit du kein Video verpasst.

Quellen\n• Femern Faktenblatt August 2026 – https://femern.com/media/slyl0hys/2608_faktenblatt_fehmarnbelt-tunnel_august2026.pdf\n• Femern Factsheet April 2026 – https://femern.com/media/lxjaphla/2604_factsheet_fehmarnbelt-tunnel_april2026.pdf\n• Femern Projektstatus – https://femern.com/the-tunnel/project-status/\n• Femern, Erster Teil betoniert (07/2023) – https://femern.com/de/presse/aktuelles/erster-teil-betoniert/\n• Femern, Erstes Element abgesenkt (05/2026) – https://femern.com/press/news/the-first-element-of-the-fehmarnbelt-tunnel-successfully-immersed/\n• Femern, Erster Kilometer (09/2026) – https://femern.com/press/news/the-fehmarnbelt-tunnel-is-approaching-its-first-kilometre/\n• Femern, Spezialelement verschoben (11/2026) – https://femern.com/press/news/immersion-of-special-element-postponed\n• Femern, Baggerarbeiten abgeschlossen (04/2024) – https://femern.com/press/news/dredging-works-on-the-fehmarnbelt-tunnel-trench-completed\n• Femern, Auftragnehmer – https://femern.com/the-construction/the-contractors-on-the-fehmarnbelt-tunnel\n• tunnel-online, Schalung – https://www.tunnel-online.info/en/artikel/fehmarnbelt-tunnel-10-000-tons-of-special-formwork-delivered-3973892.html\n• tunnel-online, Element 2 „Lund“ – https://www.tunnel-online.info/en/artikel/second-element-for-the-fehmarnbelt-tunnel-successfully-immersed-4399434.html\n• ingenieur.de, Ostsee presst Tunnel zusammen – https://www.ingenieur.de/wie-die-ostsee-selbst-den-fehmarnbelt-tunnel-zusammenpresst-853dceda-3063-4b27-97d0-33141ecb5a81/\n• dpa/Yahoo (01/2026) – https://www.yahoo.com/news/articles/major-tunnel-between-german-danish-151344342.html\n• Boskalis Magazin, Magnor – https://magazine.boskalis.com/issue04/magnificent-magnor\n• Museum Lolland-Falster – https://museumlollandfalster.dk/en/nye-resultater-fra-femern-udgravningerne/\n• Ritzau, Cyberangriff – https://via.ritzau.dk/pressemeddelelse/15228635/entreprenor-pa-femern-baelt-projektet-genoptager-arbejdet-efter-cyberangreb?lang=da\n• dagensbyggeri (Verzögerung, Gründe) – https://dagensbyggeri.dk/byggeri-og-anlaeg/femern-forbindelsen-forsinket-igen-aabner-allertidligst-i-2032/\n• Sund & Bælt, Budget – https://sundogbaelt.dk/en/about-us/finance-economics/construction-costs/finance-of-the-fehmarnbelt-link/\n• ADAC (7,1 Mrd. €) – https://www.adac.de/news/fehmarnbelt-tunnel/\n• t-online, Fehmarnsundtunnel bis 2035 – https://www.t-online.de/region/kiel/id_101472132/bund-rechnet-bis-2035-mit-fehmarnsundtunnel.html\n• Ramboll, Öresund (20 Elemente) – https://www.ramboll.com/de-de/projekte/verkehrsinfrastruktur/feste-oresund-verbindung-verbindungen-starken

3D-Animation: eigene Blender-Szenen, vereinfacht, Schema-Darstellungen sind gekennzeichnet. Echte Clips: Pixabay (Pixabay Content License).
Musik: eigene Meisterwerk-Tracks. Stimme: KI (ElevenLabs).
{CREDITS}
"""
open("/home/claude/mw-work/007/description.txt", "w").write(D)
print(D)
print(len(D), "Zeichen")
