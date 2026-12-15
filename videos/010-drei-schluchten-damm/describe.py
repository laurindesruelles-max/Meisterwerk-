import json, os
T = json.load(open("/home/claude/mw-work/010/timeline.json"))
def ts(t): t = int(t); return f"{t // 60}:{t % 60:02d}"
ch = "\n".join(["0:00 Eine Mauer quer durch den Jangtse"] + [f"{ts(c['t0'])} Kapitel {c['num']}: {c['title']}" for c in T["cards"] if c["kind"] == "chapter"])
CF = "/home/claude/mw-work/010/credits.txt"
CREDITS = open(CF).read().strip() if os.path.exists(CF) else "Geräusche CC0."
D = f"""Über zwei Kilometer Beton quer durch den Jangtse: Der Drei-Schluchten-Damm staut einen rund 600 Kilometer langen See auf und hat die größte installierte Leistung aller Kraftwerke der Welt. Ein NASA-Forscher hat 2005 sogar ausgerechnet, dass das aufgestaute Wasser den Tag theoretisch um 0,06 Mikrosekunden verlängert. Wir bauen den Damm in 3D nach: wie man einen Strom umleitet, warum der Beton mit Eis gekühlt wurde, wie 32 Turbinen Strom erzeugen, welchen Preis die Umsiedlung von über einer Million Menschen hatte – und wie ein Fahrstuhl Schiffe 113 Meter hoch hebt.

Kapitel
{ch}

Welches Megaprojekt sollen wir als Nächstes auseinandernehmen? Schreib es in die Kommentare!
Abonniere Meisterwerk und aktiviere die Glocke, damit du kein Video verpasst.

Quellen
• Engineering (CAE): Three Gorges Project – Overview – https://www.engineering.org.cn/en/article/16564/detail
• Wahby (2003): The Three Gorges Dam of China – https://scholar.lib.vt.edu/ejournals/JTS/Winter-Spring-2003/pdf/wahby.pdf
• Waterpower Magazine (2003): Keeping it cool at Three Gorges – https://www.waterpowermagazine.com/analysis/keeping-it-cool-at-three-gorges/
• Waterpower Magazine (1998): A milestone for the Three Gorges – https://www.waterpowermagazine.com/analysis/a-milestone-for-the-three-gorges/
• Waterpower Magazine (2021): Rekord 2020 – https://www.waterpowermagazine.com/news/three-gorges-dam-sets-new-annual-power-generation-record-for-2020-8435712/
• POWER Magazine: Three Gorges Dam – https://www.powermag.com/topplantthree-gorges-dam-yangtze-river-hubei-province-china
• POWER Magazine: completed amid technical victories, controversy – https://www.powermag.com/three-gorges-dam-completed-amid-technical-victories-controversy
• NASA/JPL (10.01.2005) – https://www.jpl.nasa.gov/news/nasa-details-earthquake-effects-on-the-earth/
• Krebs+Kiefer: Schiffshebewerk – https://www.kuk.de/en/news/article/a-trial-operation-of-the-worlds-largest-ship-lift-is-underway-at-the-three-gorges-dam
• SKF: The big lift – https://evolution.skf.com/the-big-lift/
• Maritime Executive (2016): World's Largest Ship Lift – https://maritime-executive.com/article/trials-start-at-worlds-largest-ship-lift
• China Daily (20.05.2006): Dammkörper fertig – https://www.chinadaily.com.cn/china/2006-05/20/content_595889.htm
• China Daily (16.06.2003): Schleuse – https://www.chinadaily.com.cn/en/home/2003-06/16/content_239286.htm
• China Daily (2013): Rechnungshof – https://global.chinadaily.com.cn/china/2013-06/08/content_16588873.htm
• China Daily (2009): Unterwassermuseum Baiheliang – https://global.chinadaily.com.cn/china/2009-05/18/content_7788168.htm
• Al Jazeera/Reuters (21.08.2020): Hochwasser 2020 – https://www.aljazeera.com/news/2020/8/21/water-inside-chinas-three-gorges-dam-nears-maximum-levels
• Nature 356 (1992): Abstimmung im Volkskongress – https://www.nature.com/articles/356736b0.pdf
• Taipei Times (2009): Umsiedlung – https://www.taipeitimes.com/News/world/archives/2009/09/14/2003453473
• Wang et al. (IAEG 2006): Rutschungen beim Einstau – https://media.geolsoc.org.uk/iaeg2006/PAPERS/IAEG_137.PDF
• National Geographic (2006) – https://www.nationalgeographic.com/science/article/china-three-gorges-dam-how-big
• CTG (2023): 1.600 TWh in 20 Jahren – https://www.ctg.com.cn/ctgenglish/news_media/news37/2024080621170259012/index.html

3D-Animation: eigene Blender-Szenen, vereinfacht; Schema-Darstellungen sind gekennzeichnet. Echte Clips: Pixabay (Pixabay Content License). Thumbnail: KI-generiertes Bild.
Musik: eigene Meisterwerk-Tracks. Stimme: KI (ElevenLabs).
{CREDITS}
"""
open("/home/claude/mw-work/010/description.txt", "w").write(D)
print(len(D), "Zeichen", len(D.encode()), "Bytes")
