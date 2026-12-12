"""Casting-Dateien bauen: je Rolle Kandidaten A/B/C… à 6 s (mit 1,5 s Pause) auf leisem Musikbett, dann Gemini fragen."""
import os, sys, json, subprocess, base64, urllib.request, glob
W = "/home/claude/mw-work/009"; C = W + "/cand"; A = "/home/claude/meisterwerk-/assets/sfx"
ROLES = {  # Rolle: (Beschreibung für Gemini, [Dateien])
 "a_stadt": ("evening city ambience under an aerial flyover of Stuttgart", ["a_stadt_A", "a_stadt_B", "a_stadt_C"]),
 "a_halle": ("ambience of a huge empty underground railway station hall (no announcements wanted)", ["a_halle_A", "a_halle_B", "a_halle_C"]),
 "a_baustelle": ("big construction site ambience (excavation pit, cranes)", ["a_baustelle_B", "a_baustelle_C", A + "/amb_factory"]),
 "a_tunnel": ("deep rock tunnel / underground room tone", ["a_tunnel_A", "a_tunnel_B", "a_wasser_A"]),
 "a_wasser": ("underground water dripping in rock layers", ["a_wasser_A", "a_wasser_B", "a_wasser_C"]),
 "e_zug": ("a train rolling into an underground station / passing", ["e_zug_A", "e_zug_B", "e_zug_C"]),
 "e_bremse": ("a long train braking to a stop", ["e_bremse_A", "e_bremse_B"]),
 "e_beton": ("concrete being pumped / poured, mixer truck running", ["e_beton_B", A + "/machine_engine", "a_baustelle_C"]),
 "e_pumpe": ("an industrial water pump running", ["e_pumpe_B", A + "/machine_engine", A + "/whir"]),
 "e_tbm": ("a giant tunnel boring machine grinding through rock", ["e_tbm_B", "e_tbm_C", "e_tbm_D", A + "/grind"]),
 "e_fraese": ("a CNC robot milling wood", [A + "/whir", A + "/grind", A + "/machine_engine"]),
 "e_kran": ("a tower crane slewing (motor whine)", ["e_kran_B", "e_kran_C", "e_kran_A"]),
 "e_tropfen": ("a single water drop hitting rock", ["e_tropfen_A", "e_tropfen_C", "e_tropfen_B"]),
 "e_riss": ("rock / concrete cracking under pressure", ["e_riss_C", "e_riss_A", "e_riss_B"]),
 "e_wasser": ("water rushing through a pipe", ["e_wasser_B", "e_wasser_C", "e_wasser_A"]),
 "e_funk": ("digital radio data signal sent to a train cab", ["e_funk_A", "e_funk_B", "e_funk_C"]),
 "e_signal": ("an old railway signal relay switching off", ["e_signal_A", "e_signal_B", "e_signal_C"]),
 "e_luft": ("warm air streaming out of a tunnel into a hall", ["e_luft_B", "e_luft_A", "a_tunnel_B"]),
 "e_metall": ("heavy steel machine parts being separated and turned", ["e_metall_A", A + "/iron_gate", "e_metall_B"]),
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
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", "/home/claude/meisterwerk-/assets/music/werkhalle_puls.mp3",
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
