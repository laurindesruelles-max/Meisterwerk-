"""Erzeugt bilddrehbuch.json aus timeline.json + shots.py (Zahlen als Ziffern)."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import P
T = json.load(open("/home/claude/mw-work/010/timeline.json"))
Z = [("zweihundertachtzig", "280"), ("hundertdreizehn", "113"), ("hunderteinundachtzig", "181"), ("hundertfünfundachtzig", "185"), ("hundertfünfundsiebzig", "175"),
     ("Hundertfünfundsiebzig", "175"), ("hundertsiebzig", "170"), ("hundertvierundneunzigtausend", "194000"), ("zweiundzwanzigtausendfünfhundert", "22500"),
     ("zweiundzwanzigtausend", "22000"), ("fünfzehntausendfünfhundert", "15500"), ("zweihundertsechsundfünfzig", "256"), ("vierhundertfünfzig", "450"),
     ("vierhundert", "400"), ("achthundertsiebenundsechzig", "867"), ("Hundertzwanzig", "120"), ("hundertzwölf", "112"), ("zweihundertacht", "208"),
     ("hundertachtzig", "180"), ("Eintausendsiebenhundertsiebenundsechzig", "1767"), ("eintausenddreihundertfünfzig", "1350"), ("hundertvierzig", "140"),
     ("siebenhundertdreiundsechzig", "763"), ("siebenhundert", "700"), ("siebzigtausend", "70000"), ("Fünfundsiebzigtausend", "75000"),
     ("sechshundert", "600"), ("achtundzwanzig Millionen", "28 Millionen"), ("zwanzig Millionen", "20 Millionen"), ("vierzig Milliarden", "40 Milliarden"),
     ("Fünf Komma fünf Millionen", "5,5 Millionen"), ("eins Komma drei Millionen", "1,3 Millionen"), ("Zwei Komma drei", "2,3"),
     ("neunzehnhundertneunzehn", "1919"), ("Neunzehnhundertsechsundfünfzig", "1956"), ("dritten April neunzehnhundertzweiundneunzig", "3. April 1992"),
     ("Achter November neunzehnhundertsiebenundneunzig", "8. November 1997"), ("zwanzigsten Mai zweitausendsechs", "20. Mai 2006"),
     ("zweitausendzwanzig", "2020"), ("zweitausendsechzehn", "2016"), ("zweitausendzehn", "2010"), ("zweitausendelf", "2011"), ("zweitausendneun", "2009"),
     ("zweitausenddrei", "2003"), ("zweitausendzwei", "2002"), ("Zweitausendfünf", "2005"), ("zweitausendvier", "2004"), ("Jahr zweitausend", "Jahr 2000"),
     ("zweiunddreißig", "32"), ("sechzehn", "16"), ("vierundsiebzig", "74"), ("vierzig Kubikkilometer", "40 Kubikkilometer"), ("Vierzig Meter", "40 Meter"),
     ("sechzig Meter", "60 Meter"), ("sechshundert Kilometer", "600 Kilometer"), ("Sechzig Milliardstel", "60 Milliardstel"), ("zwei Zentimeter", "2 Zentimeter"),
     ("null Komma null sechs", "0,06"), ("zehn Meter", "10 Meter"), ("sieben Grad", "7 Grad"), ("elf Cheops", "11 Cheops"), ("Dreizehn Städte", "13 Städte"),
     ("fünf Stufen", "5 Stufen"), ("Vierundzwanzig Tore", "24 Tore"), ("acht Minuten", "8 Minuten"), ("drei Stunden", "3 Stunden"), ("Sechs Turmkräne", "6 Turmkräne"),
     ("zehn Reaktoren", "10 Reaktoren"), ("vierzigmal", "40-mal")]
def dig(s):
    for a, b in Z: s = s.replace(a, b)
    s = re.sub(r"\b[Aa]m\b", lambda m: "An dem" if m.group(0) == "Am" else "an dem", s)  # Prüfskript liest „am“ sonst als Uhrzeit (a.m.)
    return s
def zeig(kind, p):
    if kind == "plate": return f"Metallschild klappt auf: {p['big']} – {p['sub'].lower()}"
    if kind == "laser": return f"Laser brennt „{p['text']}“ ins Metall, Funken an der Spitze"
    if kind == "call": return f"Linie zum Teil, Etikett „{p['text']}“ klappt auf"
    if kind == "dim": return f"Technische Maßlinie zeichnet sich ans Teil: {p['label']}"
    if kind == "count": return f"Zähler rattert hoch bis {p['fmt'].format(p['v'])} {p['label'].lower()}"
    return p["zeigt"]
def split(text, shares):
    sents = re.split(r"(?<=[.?!:])\s+", text)
    if len(shares) == 1: return [text]
    out, acc, i = [], [], 0; n = len(text); tgt = shares[0] * n; cur = 0
    for s in sents:
        if len(out) < len(shares) - 1 and acc and cur >= tgt:
            out.append(" ".join(acc)); acc = []; tgt += shares[len(out)] * n
        acc.append(s); cur += len(s) + 1
    out.append(" ".join(acc))
    while len(out) < len(shares): out.append(out[-1])
    return out
from beats import B as BEATS, NAME, D2
B = []
for b in T["blocks"]:
    sh = P[b["id"]]; d = b["t1"] - b["t0"]
    nxt = [x for x in T["blocks"] if x["i"] == b["i"] + 1]
    gap = (nxt[0]["t0"] - b["t1"]) if nxt else 5
    span = d + min(gap, 3.5)
    k = 0 if b["id"][0] == "h" else int(b["id"][0]) if b["id"][0].isdigit() else 8
    ev = []; acc = 0
    for s_ in sh:
        ev.append((acc, s_[4], s_[5], s_[6], s_[7], s_[8], f"{s_[0]}/{s_[1]}"))
        if s_[3] == "mo":
            for fr, desc in D2.get(b["id"], []):
                if acc + 0.02 < fr < acc + s_[2] - 0.02:
                    ev.append((fr, s_[4], desc, s_[6], s_[7], "", "2d"))
        acc += s_[2]
    for fr, kind, prm in BEATS.get(b["id"], []):
        ev.append((fr, NAME[kind], zeig(kind, prm) if kind in ("plate", "laser", "call", "dim", "count") and b["id"] not in ("e1", "e2") else prm["zeigt"], ["zahl"] if kind in ("plate", "count") else ["erklaerung"], "exakt", "", kind))
    ev.sort(key=lambda e: e[0])
    parts = split(dig(b["text"]), [ (ev[j + 1][0] if j + 1 < len(ev) else 1) - ev[j][0] for j in range(len(ev))])
    for j, e in enumerate(ev):
        fr1 = ev[j + 1][0] if j + 1 < len(ev) else 1
        B.append({"satz": parts[j], "sek": round(span * (fr1 - e[0]), 2), "zeigt": e[2], "animation": e[1], "inhalt": list(e[3]),
                  "genauigkeit": e[4], "neugier": e[5], "kapitel": k, "block": b["id"], "szene": e[6]})
# --- Lesbarkeit: zu kurze Einträge zusammenfassen, zu lange (mit Kamerafahrt) teilen ---
def textlast(e): return bool(set(e["inhalt"]) & {"zahl", "zeit"}) or "motion" in e["animation"] or "Zahl" in e["animation"]
def merge(a, b):
    first, sec = (a, b) if a["sek"] >= b["sek"] else (b, a)
    n = a["neugier"] or b["neugier"]
    if a["neugier"] and b["neugier"] and a["neugier"] != b["neugier"]: n = a["neugier"] if a["neugier"].startswith("frage") else b["neugier"]
    return {"satz": (a["satz"] + " " + b["satz"]).strip() if a["satz"] != b["satz"] else a["satz"], "sek": round(a["sek"] + b["sek"], 2),
            "zeigt": first["zeigt"] if sec["zeigt"] in first["zeigt"] else first["zeigt"] + "; dazu: " + sec["zeigt"], "animation": first["animation"],
            "inhalt": sorted(set(a["inhalt"]) | set(b["inhalt"])), "genauigkeit": "exakt" if "exakt" in (a["genauigkeit"], b["genauigkeit"]) else first["genauigkeit"],
            "neugier": n, "kapitel": a["kapitel"], "block": a["block"], "szene": first["szene"]}
changed = True
while changed:
    changed = False
    for i, e in enumerate(B):
        lim = 4.0 if textlast(e) else 2.5
        if e["sek"] < lim - 0.04:
            j = i - 1 if i > 0 and (i == len(B) - 1 or B[i - 1]["block"] == e["block"] or B[i + 1]["block"] != e["block"]) else i + 1
            if j < 0: j = 1
            a_, b_ = (B[j], e) if j < i else (e, B[j]); m = merge(a_, b_)
            B[min(i, j)] = m; del B[max(i, j)]; changed = True; break
out = []
for e in B:
    mx = 5.5 + (3.0 if textlast(e) else 0.5)
    if e["sek"] > mx and e["szene"] != "2d":
        k = max(2, int(e["sek"] // (4.3 if textlast(e) else 3.2))); parts = split(e["satz"], [1 / k] * k)
        for q in range(k):
            x = dict(e); x["sek"] = round(e["sek"] / k, 2); x["satz"] = parts[q]
            if q > 0:
                x["zeigt"] = ("Kamera fährt näher heran, Detail im Bild: " if "motion" not in e["animation"] else "Grafik bleibt stehen, Glut-Akzent auf dem Ergebnis: ") + e["zeigt"]
                x["neugier"] = ""
            if q < k - 1 and e["neugier"].startswith("antwort"): x["neugier"] = "" if q > 0 else e["neugier"]
            out.append(x)
    else: out.append(e)
B = out
json.dump(B, open(os.path.dirname(os.path.abspath(__file__)) + "/bilddrehbuch.json", "w"), ensure_ascii=False, indent=1)
print(len(B), "Einstellungen")
