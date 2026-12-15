"""Casting-Dateien bauen: je Rolle Kandidaten A/B/C… à 6 s (mit 1,5 s Pause) auf leisem Musikbett, dann Gemini fragen."""
import os, sys, json, subprocess, base64, urllib.request, glob
W = "/home/claude/mw-work/010"; C = W + "/cand"; A = "/home/claude/mw/assets/sfx"
ROLES = {  # Rolle: (Beschreibung für Gemini, [Dateien])
 "a_fluss": ("a big muddy river flowing through a gorge (aerial view), steady water ambience", ["a_fluss_C", "a_wehr_A", "a_fluss_A"]),
 "a_wehr": ("the thunderous roar of a giant dam spillway releasing water", ["a_wehr_B", "a_wehr_A", "e_platsch_C"]),
 "a_baustelle": ("huge dam construction site ambience (machines, distant trucks)", ["a_baustelle_C", "a_baustelle_B", A + "/amb_factory"]),
 "a_unterwasser": ("underwater ambience at an underwater museum 40 m deep", ["a_unterwasser_A", "a_unterwasser_B", "a_unterwasser_C"]),
 "a_halle": ("hum of a giant hydroelectric power station machine hall", ["e_turbine_A", "e_turbine_C", "a_halle_B"]),
 "e_lkw": ("heavy dump trucks dumping rocks into a river", ["e_lkw_B", "e_lkw_A", "e_lkw_C"]),
 "e_steine": ("rocks splashing into a fast river", ["e_steine_A", "e_steine_B", "e_platsch_A"]),
 "e_pumpe": ("big pumps draining a construction pit", ["e_pumpe_A", A + "/machine_engine", "e_luft_A"]),
 "e_beton": ("concrete mixer drum turning", ["e_beton_B", A + "/machine_engine"]),
 "e_eis": ("flakes of ice falling into a concrete mixer", ["e_eis_B", "e_eis_C", "e_eis_A"]),
 "e_kran": ("tower crane slewing (motor whine)", ["e_kran_C", "e_kran_B", "e_kran_A"]),
 "e_turbine": ("a giant water turbine runner spinning", ["e_turbine_C", "e_turbine_A", A + "/whir"]),
 "e_tor": ("giant steel lock gates swinging open (hydraulics)", ["e_tor_B", "e_tor_A", A + "/iron_gate"]),
 "e_rutsch": ("a hillside landslide rumbling down into water", ["e_rutsch_A", "e_rutsch_C", "e_riss_B"]),
 "e_platsch": ("huge splash of a landslide hitting a lake", ["e_platsch_A", "e_platsch_B", "e_platsch_C"]),
 "e_schiff": ("a cargo ship engine on a river", ["e_schiff_B", "e_schiff_A", "e_schiff_C"]),
 "e_zahnrad": ("a huge steel pinion climbing a rack (machinery)", ["e_zahnrad_A", "e_zahnrad_B", A + "/roll"]),
 "e_seil": ("steel cables and counterweights moving in a ship lift tower", ["e_seil_C", A + "/lever", A + "/roll"]),
 "e_riss": ("a concrete block cracking from heat stress", ["e_riss_C", "e_riss_B", "e_riss_A"]),
 "e_luft": ("cold air blowing through gravel in a cooling silo", ["e_luft_B", "e_luft_A", A + "/pneumatic_hiss"]),
}
def path(n):
    for p in (n + ".wav", n + ".mp3", f"{C}/{n}.mp3"):
        if os.path.exists(p): return p
    raise FileNotFoundError(n)
def build(role):
    desc, fs = ROLES[role]; out = f"{W}/casting/{role}.mp3"
    parts = []
    for i, f in enumerate(fs):
        p = path(f); d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
        ss = max(0, d / 2 - 3) if d > 8 else 0
        tmp = f"{W}/casting/{role}_{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", "6", "-i", p, "-af", "loudnorm=I=-24:TP=-3,apad=pad_dur=1.5,atrim=end=7.5", "-ar", "44100", "-ac", "2", tmp], check=True)
        parts.append(tmp)
    lst = f"{W}/casting/{role}.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", "/home/claude/mw/assets/music/werkhalle_puls.mp3",
                    "-filter_complex", "[1]volume=0.12[m];[0][m]amix=inputs=2:duration=first:normalize=0", "-b:a", "128k", out], check=True)
    return out, desc, len(fs)
def ask(f, desc, n):
    key = os.environ["GEMINI_API_KEY"]; b64 = base64.b64encode(open(f, "rb").read()).decode()
    labels = "ABCDEF"[:n]; times = ", ".join(f"{l} at {7.5 * i:.1f}s" for i, l in enumerate(labels))
    prompt = (f"This is a sound casting for a premium German engineering documentary (Netflix / 'fern' level). Role: {desc}. "
              f"There are {n} candidates of about 6 s each over a quiet music bed: {times}. For each candidate give a verdict PREMIUM / OK / CHEAP "
              f"with a one-sentence reason (does it sound like a real, clean recording fitting the role? any voices, artifacts, cartoonish or cheap feel?). "
              f"End with a line 'BEST: <letter>' (only if it is PREMIUM, else 'BEST: none').")
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/mp3", "data": b64}}, {"text": prompt}]}]}
    for model in ("gemini-3-flash-preview", "gemini-3.8-flash", "gemini-3.5-flash"):
        try:
            rq = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(rq, timeout=90)); return model, r["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e: err = str(e)
    return "fehler", err
if __name__ == "__main__":
    roles = sys.argv[1:] or list(ROLES)
    for role in roles:
        f, desc, n = build(role); m, t = ask(f, desc, n)
        open(f"{W}/casting/{role}_urteil.txt", "w").write(m + "\n" + t); print("==", role, m); print(t[-600:], flush=True)
