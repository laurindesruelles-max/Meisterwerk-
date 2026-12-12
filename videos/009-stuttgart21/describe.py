import json, os
T = json.load(open("/home/claude/mw-work/009/timeline.json"))
def ts(t): t = int(t); return f"{t // 60}:{t % 60:02d}"
ch = "\n".join(["0:00 Ein Dach unter der Erde"] + [f"{ts(c['t0'])} Kapitel {c['num']}: {c['title']}" for c in T["cards"] if c["kind"] == "chapter"])
CF = "/home/claude/mw-work/009/credits.txt"
CREDITS = open(CF).read().strip() if os.path.exists(CF) else "Geräusche CC0."
D = f"""In Stuttgart steht ein Bahnhofsdach aus 28 Kelchstützen aus weißem Beton, die letzte betoniert am 3. Juni 2023. Doch ein Zug soll hier nach aktuellem Plan erst im Dezember 2031 halten – und die Kosten liegen inzwischen bei 14,5 Milliarden Euro (Prognose). Wir bauen Stuttgart 21 in 3D nach: wie man einen Kopfbahnhof um rund 90 Grad dreht und unter die Stadt legt, wie das Mineralwasser darunter geschützt wird, warum Anhydrit im Berg Tunnel anheben kann, wie die Tunnelbohrmaschine „Suse“ unter der Erde gewendet wurde, wie die Kelche entstehen – und was den Zeitplan am Ende bremst.

Kapitel
{ch}

Welches Megaprojekt sollen wir als Nächstes auseinandernehmen? Schreib es in die Kommentare!
Abonniere Meisterwerk und aktiviere die Glocke, damit du kein Video verpasst.

Quellen
• Deutsche Bahn (26.06.2026): Stuttgart 21 – Inbetriebnahmeplan neu aufgestellt – https://www.deutschebahn.com/de/presse/pressestart_zentrales_uebersicht/Stuttgart-21-Deutsche-Bahn-stellt-Inbetriebnahmeplan-neu-auf--13956556
• Stadt Stuttgart (06/2026): Geänderter Stufenplan – https://www.stuttgart.de/en/service/aktuelle-meldungen/2026/juni/geaenderter-stufenplan-fuer-inbetriebnahme-ab-dezember-2027
• Tagesspiegel (19.11.2025): Palla sagt Eröffnung im Dezember 2026 ab – https://www.tagesspiegel.de/wirtschaft/zieldatum-soll-nicht-zu-halten-sein-bahnchefin-palla-sagt-eroffnung-von-stuttgart-21-im-dezember-2026-ab-14883431.html
• DB Faktenblatt Stuttgart 21 – https://www1.deutschebahn.com/resource/blob/9912060/7f5297e5d89905fbda2f7f02a2e844b4/Faktenblatt_Stuttgart_21-data.pdf
• Bahnprojekt Stuttgart–Ulm: Betonage der letzten Kelchstütze (06/2023) – https://www.bahnprojekt-stuttgart-ulm.de/resource/blob/13442762/1baf093da7c0c1c328a5fffdde747650/20230605_PDF_Betonage-letzte-Kelchstuetze-data.pdf
• ingenhoven associates: Hauptbahnhof Stuttgart – https://ingenhovenarchitects.com/projekte/weitere-projekte/main-station-stuttgart-de-de/pdf
• ingenieur.de: Lichtaugen und Kelchstützen – https://www.ingenieur.de/technik/fachbereiche/bau/einmalig-die-lichtaugen-und-kelchstuetzen-von-stuttgart-21/
• Baunetz Wissen: Gleishalle im neuen Hauptbahnhof – https://www.baunetzwissen.de/gerueste-und-schalungen/objekte/verkehr/gleishalle-im-neuen-hauptbahnhof-stuttgart-7720215
• Rheinische Post via Presseportal (26.08.2010): Frei Otto fordert Baustopp – https://www.presseportal.de/pm/30621/1670631
• Kontext Wochenzeitung: Zeitpläne und Kosten seit 1995 – https://www.kontextwochenzeitung.de/schaubuehne/765/fast-so-sicher-wie-weihnachten-10571.html
• kessel.tv: Die blauen Rohre – https://kessel.tv/blaue-deeskalation-das-stuttgart-21-grundwassermanagement/
• Deutscher Bundestag (hib 2015): Gleisneigung – https://www.bundestag.de/webarchiv/presse/hib/2015_07/382774-382774
• Stadt Stuttgart: Mineralwasser und Heilquellen – https://www.stuttgart.de/leben/umwelt/wasser/mineralwasser-und-heilquellen
• Stuttgarter Zeitung: Grundwassermanagement – https://www.stuttgarter-zeitung.de/inhalt.stuttgart-21-darum-geht-s-beim-grundwassermanagement.88ce880d-0cb8-425a-b05b-b3d8fcade7bc.html
• Herrenknecht: About turn for SUSE in the Filder tunnel – https://herrenknecht.com/en/newsroom/pressreleasedetail/about-turn-for-suse-in-the-filder-tunnel
• Stuttgarter Zeitung: Die Tücken des Gipskeupers – https://www.stuttgarter-zeitung.de/lokales/stuttgart/versuchsstollen-der-bahn-die-tuecken-des-gipskeupers-79126012.html
• Schwäbische: Alle Tunnel im Talkessel gegraben (10/2022) – https://www.schwaebische.de/regional/baden-wuerttemberg/alle-tunnel-im-talkessel-von-stuttgart-21-sind-gegraben-13949
• Schwäbische (2015): Polizei handelte rechtswidrig – https://www.schwaebische.de/regional/baden-wuerttemberg/s-21-protest-polizei-handelte-rechtswidrig-634200
• Innenministerium BW: Amtliches Endergebnis der Volksabstimmung 2011 – https://im.baden-wuerttemberg.de/de/service/presse-und-oeffentlichkeitsarbeit/pressemitteilung/pid/amtliches-endergebnis-der-volksabstimmung-zum-s-21-kuendigungsgesetz-1

3D-Animation: eigene Blender-Szenen, vereinfacht; Schema-Darstellungen sind gekennzeichnet (der Gefälle-Schnitt ist in der Höhe überhöht). Echte Clips: Pixabay (Pixabay Content License). Thumbnail: KI-generiertes Bild.
Musik: eigene Meisterwerk-Tracks. Stimme: KI (ElevenLabs).
{CREDITS}
"""
open("/home/claude/mw-work/009/description.txt", "w").write(D)
print(D)
print(len(D), "Zeichen", len(D.encode()), "Bytes")
