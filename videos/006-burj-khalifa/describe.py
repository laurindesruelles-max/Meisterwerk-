import json, os
T = json.load(open("/home/claude/mw-work/006/timeline.json"))
def ts(t): t = int(t); return f"{t // 60}:{t % 60:02d}"
ch = "\n".join(["0:00 828 Meter auf Sand?"] + [f"{ts(c['t0'])} Kapitel {c['num']}: {c['title']}" for c in T["cards"] if c["kind"] == "chapter"])
CF = "/home/claude/mw-work/006/credits.txt"
CREDITS = open(CF).read().strip() if os.path.exists(CF) else "Geräusche CC0."
D = f"""828 Meter, gebaut auf brüchigem Gestein und in salzigem Grundwasser: Wie baut man so etwas? Wir bauen den Burj Khalifa in 3D nach – vom ersten Bohrloch über das Fundament aus fast 200 Pfählen, die Form der Wüstenblume gegen den Wind, Beton mit Eis und den Pump-Weltrekord bis zur 450 Tonnen schweren Stahlnadel, die im Inneren des Turms gebaut und dann herausgehoben wurde.

Kapitel
{ch}

Welches Megaprojekt sollen wir als Nächstes auseinandernehmen? Schreib es in die Kommentare!
Abonniere Meisterwerk und aktiviere die Glocke, damit du kein Video verpasst.

Quellen
• Emaar / Burj Khalifa: Fact Sheet – https://www.burjkhalifa.ae/en/assets/FACT-SHEET.pdf
• Burj Khalifa: Design & Construction – https://www.burjkhalifa.ae/en/the-tower/design-construction
• Baker, Korista, Novak u. a. (SOM): Engineering the World's Tallest – Burj Dubai, CTBUH – https://global.ctbuh.org/resources/papers/download/1326-engineering-the-worlds-tallest-burj-bubai.pdf
• Abdelrazaq (Samsung C&T): Brief on the Construction Planning of the Burj Dubai Project, CTBUH – https://global.ctbuh.org/resources/papers/download/1301-brief-on-the-construction-planning-of-the-burj-dubai-project-dubai-uae.pdf
• Abdelrazaq 2012: Structural Behavior and Response of Burj Khalifa – https://cdn.shopify.com/s/files/1/0551/4300/6301/files/Structural-Behavior-and-Response-of-Burj-Khalifa.pdf
• Arabian Business: How Burj was built – https://www.arabianbusiness.com/how-burj-was-built-9706.html
• Putzmeister: Referenz Burj Khalifa – https://www.putzmeister.com/web/turk/success-story-detail/-/asset_publisher/burj-khalifa-dubai-united-arab-emirates
• Gulf Construction: Putzmeister achieves record pumping feat – https://www.gulfconstructiononline.com/Article/9527/Putzmeister_achieves_record_pumping_feat
• Emaar-Pressemitteilung zum Kranabbau – https://www.zawya.com/en/press-release/burj-dubai-enters-final-leg-of-construction-with-dismantling-of-high-altitude-cranes-fwbq2to5
• VSL: Pinnacle of Burj Khalifa – https://vsl.com/projects/pinnacle-of-burj-khalifa
• KHL: Setting the pinnacle atop Burj Khalifa – https://www.khl.com/news/setting-the-pinnacle-atop-burj-khalifa/1051504.article
• Arab News, Juli 2007 – https://www.arabnews.com/node/300981
• Gulf News: Burj Dubai now a record 688 metres tall – https://gulfnews.com/business/property/burj-dubai-now-a-record-688-metres-tall-and-rising-1.129300
• The National: Fatwa zum Fastenbrechen in den oberen Stockwerken – https://www.thenationalnews.com/uae/fatwa-means-late-iftar-on-top-burj-khalifa-floors-1.432286
• Al Jazeera, 14.12.2009: Abu Dhabi gives $10bn to Dubai – https://www.aljazeera.com/news/2009/12/14/abu-dhabi-gives-10bn-to-dubai
• CBS News: World's tallest building honors sheik – https://www.cbsnews.com/news/worlds-tallest-building-honors-sheik/
• Gulf Business, Oktober 2026: Jeddah Tower – https://gulfbusiness.com/en/2026/saudi-arabia/jeddah-tower-delayed-late-2028-burj-khalifa/
• CTBUH Skyscraper Center: Burj Khalifa – https://www.skyscrapercenter.com/building/burj-khalifa/3 · Taipei 101 – https://www.skyscrapercenter.com/building/taipei-101/117
• Warschauer Sendemast – https://de.wikipedia.org/wiki/Sendemast_Konstantynów
• Eigene Rechnungen (gerundet): 828 m ÷ 330 m Eiffelturm ≈ 2,5; 43 m ÷ 3,3 m ≈ 13 Stockwerke; 12.500 m³ ÷ 2.500 m³ ≈ 5 Olympiabecken; 828 m ÷ 500 ≈ 1,7 m Modell; 200 bar ≈ 100 × Autoreifen (≈ 2 bar).

3D: eigene Blender-Szenen, teils vereinfachte Schemata.
Echte Clips: Pixabay (Pixabay Content License). Sounds: {CREDITS} Musik: eigene Produktion.
Dieses Video ist unabhängig produziert und steht in keiner Verbindung zu den genannten Unternehmen; Namen dienen nur der Beschreibung.

#BurjKhalifa #Dubai #Megaprojekt #Wolkenkratzer #Meisterwerk"""
open(os.path.dirname(os.path.abspath(__file__)) + "/description.txt", "w").write(D); print(len(D))
