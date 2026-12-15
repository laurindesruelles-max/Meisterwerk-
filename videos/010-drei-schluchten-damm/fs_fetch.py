import os, sys, json, urllib.request, urllib.parse
K = os.environ["FREESOUND_KEY"]; OUT = "/home/claude/mw-work/010/cand"
ROLES = {
 "a_fluss": ("river flowing", "duration:[20 TO 600]"), "a_wehr": ("dam spillway", "duration:[10 TO 600]"),
 "a_baustelle": ("construction site", "duration:[20 TO 600]"), "a_unterwasser": ("underwater", "duration:[10 TO 600]"),
 "a_halle": ("generator hum", "duration:[10 TO 600]"), "e_lkw": ("dump truck", "duration:[4 TO 60]"),
 "e_steine": ("rocks splash", "duration:[1 TO 20]"), "e_pumpe": ("pump motor", "duration:[5 TO 120]"),
 "e_beton": ("concrete mixer", "duration:[6 TO 120]"), "e_eis": ("ice cubes", "duration:[1 TO 20]"),
 "e_kran": ("crane motor", "duration:[4 TO 120]"), "e_turbine": ("turbine hum", "duration:[4 TO 120]"),
 "e_tor": ("hydraulic gate", "duration:[3 TO 60]"), "e_rutsch": ("landslide", "duration:[3 TO 60]"),
 "e_platsch": ("big splash", "duration:[1 TO 15]"), "e_schiff": ("boat engine", "duration:[5 TO 120]"),
 "e_zahnrad": ("gear mechanism", "duration:[2 TO 40]"), "e_seil": ("electric winch", "duration:[3 TO 60]"),
 "e_riss": ("concrete crack", "duration:[0.5 TO 10]"), "e_luft": ("air flow", "duration:[4 TO 60]"),
}
import time
only = sys.argv[1:]
try: res = json.load(open(OUT + "/cand.json"))
except Exception: res = {}
for role, (q, dur) in ROLES.items():
    if only and role not in only: continue
    time.sleep(4)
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
