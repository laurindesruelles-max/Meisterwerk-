import os, sys, json, urllib.request, urllib.parse
K = os.environ["FREESOUND_KEY"]; OUT = "/home/claude/mw-work/009/cand"
ROLES = {
 "a_stadt": ("city ambience", "duration:[30 TO 600]"), "a_halle": ("underground station", "duration:[20 TO 600]"),
 "a_baustelle": ("construction site", "duration:[20 TO 600]"), "a_tunnel": ("tunnel", "duration:[15 TO 600]"),
 "a_wasser": ("underground water", "duration:[10 TO 600]"), "e_zug": ("train passing", "duration:[6 TO 60]"),
 "e_bremse": ("train brakes", "duration:[3 TO 40]"), "e_beton": ("concrete mixer", "duration:[6 TO 120]"),
 "e_pumpe": ("water pump", "duration:[5 TO 120]"), "e_tbm": ("drilling machine", "duration:[5 TO 120]"),
 "e_fraese": ("cnc router", "duration:[4 TO 120]"), "e_kran": ("crane motor", "duration:[4 TO 120]"),
 "e_tropfen": ("water drop", "duration:[0.3 TO 6]"), "e_riss": ("concrete crack", "duration:[0.5 TO 10]"),
 "e_wasser": ("water pipe flow", "duration:[4 TO 60]"), "e_funk": ("data beeps", "duration:[1 TO 15]"),
 "e_signal": ("relay click", "duration:[0.2 TO 5]"), "e_luft": ("air flow", "duration:[4 TO 60]"),
 "e_metall": ("metal clank heavy", "duration:[0.5 TO 10]"),
}
res = {}
for role, (q, dur) in ROLES.items():
    flt = f'license:("Creative Commons 0" OR "Attribution") {dur}'
    u = "https://freesound.org/apiv2/search/text/?" + urllib.parse.urlencode({"query": q, "filter": flt, "sort": "downloads_desc", "fields": "id,name,license,username,duration,previews,tags", "page_size": 4, "token": K})
    try:
        d = json.load(urllib.request.urlopen(u, timeout=60))
    except Exception as e:
        print(role, "ERR", e); continue
    res[role] = []
    for i, h in enumerate(d["results"][:3]):
        fn = f"{OUT}/{role}_{'ABC'[i]}.mp3"
        open(fn, "wb").write(urllib.request.urlopen(h["previews"]["preview-hq-mp3"], timeout=60).read())
        res[role].append({"k": "ABC"[i], "id": h["id"], "name": h["name"], "lic": h["license"], "user": h["username"], "dur": h["duration"]})
        print(role, "ABC"[i], h["id"], h["name"][:50], h["license"].split("/")[-3], round(h["duration"], 1))
json.dump(res, open(OUT + "/cand.json", "w"), indent=1, ensure_ascii=False)
