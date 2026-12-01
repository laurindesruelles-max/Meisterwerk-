"""Meisterwerk 006 – Burj Khalifa: alle 3D-Szenen. Aufruf: python3 scenes.py <szene> <variante> <outdir> <frames> [still] [testframe]
Turm-Szenen: 1 Blender-Einheit = 10 m (Turm 82,8 BE). Detail-Szenen (Bohren, Schalung) haben ihren eigenen Maßstab (steht je Szene)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import lib3d as L
SCN, VAR, OUT, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
STILL = len(sys.argv) > 5 and sys.argv[5] == "still"
sc = L.reset()
pi = math.pi
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

# ---------- Materialien ----------
ORANGE = (1.0, 0.16, 0.01)
def M(name, col, metal=0.0, rough=0.5, **kw): return L.mat(name, col, metal, rough, **kw)
BETON = M("beton", (0.42, 0.41, 0.39), 0, 0.85, bump=0.15)
BETON_D = M("beton_d", (0.25, 0.25, 0.25), 0, 0.85, bump=0.15)
STAHL = M("stahl", (0.55, 0.56, 0.6), 1.0, 0.25)
STAHL_D = M("stahl_d", (0.12, 0.12, 0.13), 0.9, 0.4)
KRAN = M("kran", (0.85, 0.55, 0.08), 0.3, 0.45)
GELB = M("gelb", (0.9, 0.62, 0.05), 0.2, 0.4)
SAND = M("sand", (0.50, 0.36, 0.22), 0, 0.92, bump=0.35)
FELS = M("fels", (0.45, 0.36, 0.26), 0, 0.9, bump=0.6)
KONGL = M("kongl", (0.33, 0.28, 0.22), 0, 0.9, bump=0.9)
GHOST = M("ghost", (0.6, 0.75, 1.0), 0, 0.2, emit=(0.5, 0.7, 1.0), estr=0.6, alpha=0.18)
GHOST_R = M("ghost_r", (1.0, 0.4, 0.3), 0, 0.2, emit=(1.0, 0.25, 0.1), estr=0.8, alpha=0.22)
GLOW = M("glow", (1, 0.4, 0.1), 0, 0.4, emit=ORANGE, estr=6.0)
GLOW_B = M("glow_b", (0.3, 0.6, 1), 0, 0.4, emit=(0.3, 0.6, 1.0), estr=5.0)
WEISS = M("weiss", (0.85, 0.85, 0.85), 0, 0.5)
FIGUR = M("figur", (0.5, 0.5, 0.52), 0, 0.6)

def glasmat(name="glas", night=False):
    """Fassade: spiegelndes Glas mit Geschossbändern und vertikalen Profilen (Welt-Koordinaten, 1 BE = 10 m)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.22, 0.27, 0.33, 1); b.inputs["Metallic"].default_value = 0.8; b.inputs["Roughness"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 1.6
    nt.links.new(tc.outputs["Generated"], wv.inputs["Vector"])
    gm = nt.nodes.new("ShaderNodeTexCoord")
    pos = nt.nodes.new("ShaderNodeNewGeometry"); sz = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(pos.outputs["Position"], sz.inputs[0])
    fz = nt.nodes.new("ShaderNodeMath"); fz.operation = "FRACT"; mz = nt.nodes.new("ShaderNodeMath"); mz.operation = "MULTIPLY"; mz.inputs[1].default_value = 1.25
    nt.links.new(sz.outputs["Z"], mz.inputs[0]); nt.links.new(mz.outputs[0], fz.inputs[0])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "GREATER_THAN"; st.inputs[1].default_value = 0.86; nt.links.new(fz.outputs[0], st.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; nt.links.new(st.outputs[0], mix.inputs["Factor"])
    mix.inputs["A"].default_value = (0.22, 0.27, 0.33, 1); mix.inputs["B"].default_value = (0.55, 0.56, 0.6, 1)
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.08; rr.inputs["To Max"].default_value = 0.35
    nt.links.new(st.outputs[0], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    # Licht in der Nacht: Fenster unterhalb einer Schwelle (Welt-Z) leuchten
    thr = nt.nodes.new("ShaderNodeValue"); thr.name = "LICHT"; thr.outputs[0].default_value = -10.0
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; nt.links.new(sz.outputs["Z"], lt.inputs[0]); nt.links.new(thr.outputs[0], lt.inputs[1])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nt.links.new(pos.outputs["Position"], nz.inputs["Vector"])
    nz.inputs["Scale"].default_value = 0.45; nz.inputs["Detail"].default_value = 0.0
    on = nt.nodes.new("ShaderNodeMath"); on.operation = "GREATER_THAN"; on.inputs[1].default_value = 0.47; nt.links.new(nz.outputs["Fac"], on.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; nt.links.new(st.outputs[0], inv.inputs[1])
    win = nt.nodes.new("ShaderNodeMath"); win.operation = "MULTIPLY"; nt.links.new(lt.outputs[0], win.inputs[0]); nt.links.new(inv.outputs[0], win.inputs[1])
    es = nt.nodes.new("ShaderNodeMath"); es.operation = "MULTIPLY"; es.inputs[1].default_value = 0.22 if night else 0.0; es.name = "EK"
    nt.links.new(win.outputs[0], es.inputs[0])
    b.inputs["Emission Color"].default_value = (1.0, 0.78, 0.5, 1); nt.links.new(es.outputs[0], b.inputs["Emission Strength"])
    return m
def licht(m): return m.node_tree.nodes["LICHT"].outputs[0]
def estr(m): return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def alpha(m): return m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
def bcol(m): return m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]

# ---------- Helfer ----------
def K(ob, f, loc=None, rot=None, s=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if s is not None: ob.scale = (s, s, s) if isinstance(s, (int, float)) else s; ob.keyframe_insert("scale", frame=f)
def KV(sock, f, v): sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def clamp(x, a=0.0, b=1.0): return min(max(x, a), b)
def lerp(a, b, t): return a + (b - a) * t
def lerpv(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(a, b))
def frames(fn):
    for f in range(1, N + 1): fn(f, (f - 1) / max(N - 1, 1))
def cam(loc, tgt, lens=35, dof=None):
    c, tg = L.camera(loc, tgt, lens); c.data.clip_end = 20000; c.data.clip_start = 0.05
    if dof: c.data.dof.use_dof = True; c.data.dof.focus_object = tg; c.data.dof.aperture_fstop = dof
    return c, tg
def prism(name, pts, m=None, z0=0.0, h=1.0):
    """2D-Polygon (Liste x,y) -> Prisma von z0 bis z0+h (Ursprung unten, Skalierung z = Höhe)."""
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in pts]; fc = bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=[fc])
    if fc.normal.z < 0: fc.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[fc]); top = [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=(0, 0, 1)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = L.link(bpy.data.objects.new(name, me)); ob.location = (0, 0, z0); ob.scale = (1, 1, h)
    if m: L.setmat(ob, m)
    for p in ob.data.polygons: p.use_smooth = False
    return ob
def wing_poly(ang, Lw, wd, n=10):
    ca, sa = math.cos(ang), math.sin(ang); pts = []
    loc = [(0.0, -wd / 2), (Lw, -wd / 2)] + [(Lw + wd / 2 * math.cos(-pi / 2 + pi * i / n), wd / 2 * math.sin(-pi / 2 + pi * i / n)) for i in range(1, n)] + [(Lw, wd / 2), (0.0, wd / 2)]
    return [(x * ca - y * sa, x * sa + y * ca) for x, y in loc]
def hexpoly(r, rot=0.0): return [(r * math.cos(rot + i * pi / 3), r * math.sin(rot + i * pi / 3)) for i in range(6)]
def text3d(txt, loc, size=1.0, m=None, rot=(pi / 2, 0, 0), align="CENTER", extrude=0.02):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = txt; cu.size = size; cu.extrude = extrude; cu.align_x = align
    try: cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception: pass
    ob = L.link(bpy.data.objects.new("txt", cu)); ob.location = loc; ob.rotation_euler = rot
    if m: ob.data.materials.append(m)
    return ob
def figur(loc, h=1.75, m=FIGUR):
    """Graue Maßstab-Figur, Höhe h (Szenen-Einheiten)."""
    s = h / 1.75; x, y, z = loc; obs = []
    obs.append(L.cyl("bein1", 0.07 * s, 0.85 * s, loc=(x - 0.1 * s, y, z + 0.425 * s), m=m, verts=12))
    obs.append(L.cyl("bein2", 0.07 * s, 0.85 * s, loc=(x + 0.1 * s, y, z + 0.425 * s), m=m, verts=12))
    obs.append(L.cyl("rumpf", 0.18 * s, 0.65 * s, loc=(x, y, z + 1.17 * s), m=m, verts=16))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12 * s, location=(x, y, z + 1.62 * s), segments=16, ring_count=8); o = bpy.context.active_object; L.setmat(o, m); obs.append(o)
    return obs

# ---------- Welt ----------
SKY = {}
def sky(elev=8.0, rot=200.0, strength=0.35, sun=3.5, kind="day"):
    w = sc.world; nt = w.node_tree; bg = nt.nodes["Background"]
    sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = "MULTIPLE_SCATTERING"
    sk.sun_elevation = math.radians(elev); sk.sun_rotation = math.radians(rot); sk.sun_disc = True
    try: sk.altitude = 300.0
    except Exception: pass
    nt.links.new(sk.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = sun; ld.angle = math.radians(0.6)
    if elev < 12: ld.color = (1.0, 0.55 + 0.03 * elev, 0.3 + 0.04 * elev)
    so = L.link(bpy.data.objects.new("sun", ld)); so.rotation_euler = (pi / 2 - math.radians(elev), 0, math.radians(rot) + pi / 2)
    SKY.update(node=sk, bg=bg, sun=so, ld=ld)
    sc.view_settings.exposure = -2.0 if elev > 40 else -1.6 if elev > 15 else -0.9 if elev > 6 else 0.0
    return sk
def sun_at(f, elev, rot=None, strength=None, sun=None):
    sk = SKY["node"]; sk.sun_elevation = math.radians(elev); sk.keyframe_insert("sun_elevation", frame=f)
    r = rot if rot is not None else math.degrees(sk.sun_rotation)
    SKY["sun"].rotation_euler = (pi / 2 - math.radians(elev), 0, math.radians(r) + pi / 2); SKY["sun"].keyframe_insert("rotation_euler", frame=f)
    if strength is not None: KV(SKY["bg"].inputs["Strength"], f, strength)
    if sun is not None: SKY["ld"].energy = sun; SKY["ld"].keyframe_insert("energy", frame=f)
def night_sky(strength=0.015):
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.008, 0.012, 0.03, 1); bg.inputs["Strength"].default_value = 1.0
    ld = bpy.data.lights.new("moon", "SUN"); ld.energy = 0.12; ld.color = (0.6, 0.7, 1.0)
    so = L.link(bpy.data.objects.new("moon", ld)); so.rotation_euler = (0.9, 0, 2.2)
def desert(size=3000, m=SAND):
    return L.box("boden", (size, size, 0.2), loc=(0, 0, -0.1), m=m)
def city(n=140, rmin=26, rmax=260, seed=7, night=False):
    rng = random.Random(seed)
    mats = [M("hausA", (0.62, 0.56, 0.46), 0, 0.8), M("hausB", (0.30, 0.34, 0.40), 0.6, 0.2), M("hausC", (0.72, 0.70, 0.66), 0, 0.7)]
    if night:
        for m_ in mats:
            b = m_.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, 0.75, 0.45, 1); b.inputs["Emission Strength"].default_value = 0.08
    for i in range(n):
        r = rmin + (rmax - rmin) * rng.random() ** 0.7; a = rng.uniform(0, 2 * pi)
        if 3.9 < a < 5.95 and r < 130: continue  # freie Sicht für Kamera-Achse
        h = rng.choice([1.5, 2, 3, 4, 5, 6, 8]) * (2.8 if rng.random() < 0.1 and r < 120 else 1)
        w = rng.uniform(1.5, 4.0); d = rng.uniform(1.5, 4.0)
        L.box(f"h{i}", (w, d, h), loc=(r * math.cos(a), r * math.sin(a), h / 2), m=rng.choice(mats), rot=(0, 0, rng.uniform(0, pi)))

# ---------- Der Turm ----------
WA = [math.radians(a) for a in (90, -30, 210)]  # Flügel, Rücksprünge im Uhrzeigersinn
TOP_C = 58.6  # Betonende (~586 m)
def tower_spec(L0=9.0, wd=4.2, n_set=27, z_first=9.0, dz=1.8, dL=0.72):
    Lw = [L0] * 3; z0 = [0.0] * 3; segs = [[], [], []]; steps = []
    for j in range(n_set):
        w = j % 3; z = z_first + j * dz
        segs[w].append((z0[w], z, Lw[w])); steps.append((w, z, Lw[w])); z0[w] = z; Lw[w] -= dL
    for w in range(3): segs[w].append((z0[w], TOP_C - 2.0, Lw[w]))
    return segs, steps, wd
SPEC = tower_spec()
class Tower:
    def __init__(s, name="burj", m_glas=None, m_beton=BETON, glass=True, concrete=False, spire=True, scale=1.0, origin=(0, 0, 0), mast_drop=0.0):
        s.parts = []  # (objekt, z0, h, art)
        segs, steps, wd = SPEC; s.steps = steps; s.scale = scale
        s.root = L.empty(name + "_root", origin); s.root.scale = (scale, scale, scale)
        mg = m_glas or glasmat(name + "_glas")
        s.mg = mg
        for kind, m, inset in (("g", mg, 0.0), ("c", m_beton, 0.12)):
            if kind == "g" and not glass: continue
            if kind == "c" and not concrete: continue
            for w in range(3):
                for (z0, z1, Lw) in segs[w]:
                    ob = prism(f"{name}_{kind}{w}", wing_poly(WA[w], Lw - inset, wd - 2 * inset), m, z0, z1 - z0); ob.parent = s.root
                    s.parts.append((ob, z0, z1 - z0, kind))
            core = prism(f"{name}_{kind}core", hexpoly(2.5 - inset, pi / 6), m, 0, TOP_C + 0.04); core.parent = s.root; s.parts.append((core, 0, TOP_C, kind))
        s.spire = []
        if spire:
            # Stahlspitze: Krone (Beton-Ende bis 64), Gitterteil, Mast bis 82,8 BE
            sp = [(TOP_C, 64.0, 2.0, 1.5, STAHL), (64.0, 71.0, 1.5, 0.95, STAHL), (71.0, 76.0, 0.95, 0.5, STAHL)]
            for i, (z0, z1, r0, r1, m) in enumerate(sp):
                ob = L.lathe(f"{name}_sp{i}", [(0, 0), (r0, 0), (r1, z1 - z0), (0, z1 - z0)], 24, m); ob.location = (0, 0, z0); ob.parent = s.root
                s.spire.append((ob, z0, z1 - z0))
            mast = L.lathe(f"{name}_mast", [(0, 0), (0.42, 0), (0.12, 14.3), (0.02, 14.6), (0, 14.6)], 16, STAHL)
            mast.location = (0, 0, 68.2 - mast_drop); mast.parent = s.root; s.mast = mast
        s.root.location = origin
    def grow(s, f, Hc, Hg=None, spire_h=None):
        for ob, z0, h, kind in s.parts:
            H = Hc if kind == "c" else (Hg if Hg is not None else Hc)
            if "core" in ob.name: H += 0.04
            elif kind in ("c", "g"): H += 0.012 * int(ob.name.split("_")[-1][1])
            fr = clamp((H - z0) / h, 0.0, 1.0)
            ob.scale = (1, 1, max(h * fr, 1e-4)); ob.keyframe_insert("scale", frame=f)
            ob.hide_render = fr <= 0.0; ob.keyframe_insert("hide_render", frame=f)
        if spire_h is not None:
            for ob, z0, h in s.spire:
                fr = clamp((spire_h - z0) / h); ob.scale = (1, 1, max(fr, 1e-4)); ob.keyframe_insert("scale", frame=f)
                ob.hide_render = fr <= 0; ob.keyframe_insert("hide_render", frame=f)
            if hasattr(s, "mast"):
                s.mast.hide_render = spire_h < 80; s.mast.keyframe_insert("hide_render", frame=f)
    def all_obs(s):
        return [p[0] for p in s.parts] + [p[0] for p in s.spire] + ([s.mast] if hasattr(s, "mast") else [])
    def setmat(s, m):
        for o in s.all_obs(): L.setmat(o, m)

def crane(name, loc, h=7.0, jib=9.0, rot=0.0):
    root = L.empty(name, loc)
    mast = L.box(name + "_m", (0.35, 0.35, h), loc=(0, 0, h / 2), m=KRAN); mast.parent = root
    top = L.empty(name + "_top", (0, 0, h)); top.parent = root; top.rotation_euler = (0, 0, rot)
    for nm, sz, lc, m in (("_j", (jib, 0.3, 0.35), (jib / 2 - 0.5, 0, 0.3), KRAN), ("_cj", (3.0, 0.3, 0.35), (-1.9, 0, 0.3), KRAN),
                          ("_cw", (0.9, 0.6, 0.7), (-3.0, 0, 0.0), BETON_D), ("_cab", (0.6, 0.5, 0.5), (0.4, 0.45, -0.1), WEISS),
                          ("_tp", (0.25, 0.25, 1.6), (0, 0, 1.1), KRAN)):
        o = L.box(name + nm, sz, loc=lc, m=m); o.parent = top
    hook = L.cyl(name + "_seil", 0.03, 3.0, loc=(jib * 0.7, 0, -1.2), m=STAHL_D, verts=6); hook.parent = top
    load = L.box(name + "_last", (1.2, 0.4, 0.4), loc=(jib * 0.7, 0, -2.8), m=GELB); load.parent = top
    return root, top

def setup_render_tower():
    sc.cycles.max_bounces = 3

# =====================================================================================
# Szenen
# =====================================================================================
def stage_dark():
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.006, 0.008, 1)
    L.box("boden", (400, 400, 0.2), loc=(0, 0, -0.1), m=M("boden_d", (0.02, 0.02, 0.022), 0.5, 0.3))
def lights_dark(t=(0, 0, 3), k=1.0, d=1.0):
    L.area("key", (14 * d, -12 * d, 16 * d), 10 * d, 2200 * k * d * d, target=t)
    L.area("rim", (-16 * d, 12 * d, 12 * d), 6 * d, 2600 * k * d * d, col=(1, .8, .6), target=t)
    L.area("rim2", (16 * d, 14 * d, 8 * d), 5 * d, 1500 * k * d * d, col=(.6, .75, 1), target=t)

# ---------------- turm ----------------
def s_turm():
    v = VAR
    night = v in ("wind", "nacht")
    if v in ("sink",):
        stage_dark(); lights_dark(t=(0, 0, 4), d=1.2)
        tw = Tower("g", m_glas=GHOST_R, spire=True, scale=0.1); tw.grow(1, 100, spire_h=100)
        gnd = L.box("weich", (20, 20, 3), loc=(0, 0, -1.5), m=M("weich", (0.5, 0.38, 0.25), 0, 0.95, bump=0.8))
        c, tg = cam((10, -14, 5), (0, 0, 3.5), 40)
        def fn(f, u):
            p = ease((u - 0.15) / 0.75); K(tw.root, f, loc=(0, 0, -2.2 * p), rot=(0.16 * p, 0.05 * p, 0))
            K(c, f, loc=lerpv((10, -14, 5), (8, -12, 4), u))
        frames(fn); return
    if night: night_sky(); city(night=True)
    elif v in ("hitze",): sky(62, 160, 0.3, 4.5); city()
    elif v in ("fertig",): sky(14, 230, 0.35, 3.5); city()
    else: sky(1.5, 245, 0.3, 3.5); city()
    desert()
    gl = glasmat("glas", night=night)
    if v == "hitze":
        # leere Baustelle, Mittagshitze: nur das Fundament
        segs, _, wd = SPEC
        for w in range(3): prism("raft", wing_poly(WA[w], 9.6, 5.2), BETON, 0, 0.12)
        prism("raftc", hexpoly(3.0), BETON, 0, 0.13)
        c, tg = cam((14, -20, 1.5), (0, 0, 0.5), 30)
        def fn(f, u): K(c, f, loc=lerpv((14, -20, 1.5), (11, -16, 1.2), ease(u)))
        frames(fn); return
    if v == "geist":
        segs, _, wd = SPEC
        for w in range(3): prism("raft", wing_poly(WA[w], 9.6, 5.2), BETON, 0, 0.12)
        tw = Tower("g", m_glas=GHOST, spire=True); tw.grow(1, 100, spire_h=100)
        streaks = wind_streaks(40, zr=(5, 80), xr=(-80, 80))
        c, tg = cam((70, -150, 20), (0, 0, 38), 30)
        def fn(f, u):
            KV(alpha(GHOST), f, 0.02 + 0.2 * ease(u / 0.5)); KV(estr(GHOST), f, 0.1 + 0.8 * ease(u / 0.5))
            K(tw.root, f, rot=(0, 0.004 * math.sin(u * 9), 0)); move_streaks(streaks, f, u)
            K(c, f, loc=lerpv((70, -150, 20), (62, -135, 22), u))
        frames(fn); return
    tw = Tower("b", m_glas=gl); tw.grow(1, 100, spire_h=100)
    if v == "hook":
        c, tg = cam((22, -48, 1.5), (0, 0, 4), 24)
        def fn(f, u):
            p = ease(u); K(c, f, loc=lerpv((22, -48, 1.5), (26, -60, 52), p)); K(tg, f, loc=lerpv((0, 0, 6), (0, 0, 78), p))
        frames(fn)
    elif v == "eiffel":
        e = eiffel((-26, -4, 0), 33.0)
        c, tg = cam((-12, -120, 12), (-10, 0, 36), 32)
        L.box("mass", (0.15, 0.15, 82.8), loc=(6, -6, 41.4), m=GLOW)
        def fn(f, u):
            p = ease((u - 0.05) / 0.6); K(e, f, s=(1, 1, max(p, 1e-3)))
            K(c, f, loc=lerpv((-12, -120, 12), (-6, -110, 16), u))
        frames(fn)
    elif v == "wind":
        streaks = wind_streaks(70, zr=(5, 82), xr=(-90, 90))
        L.point("blitz", (0, -30, 90), 0, col=(0.7, 0.8, 1))
        c, tg = cam((48, -110, 18), (0, 0, 42), 30)
        def fn(f, u):
            K(tw.root, f, rot=(0, 0.006 * math.sin(u * 14), 0)); move_streaks(streaks, f, u)
            K(c, f, loc=lerpv((48, -110, 18), (40, -100, 26), u))
        KV(licht(gl), 1, 70)
        frames(fn)
    elif v == "stufen":
        rings = []
        for i, (w, z, Lw) in enumerate(tw.steps):
            o = prism(f"ring{i}", wing_poly(WA[w], Lw + 0.05, SPEC[2] + 0.1), GLOW, z - 0.12, 0.24)
            o.scale = (1, 1, 1e-4); rings.append((o, i))
        c, tg = cam((60, 0, 30), (0, 0, 34), 30)
        def fn(f, u):
            a = -0.6 + 1.6 * ease(u); K(c, f, loc=(62 * math.cos(a), 62 * math.sin(a) - 10, 28 + 10 * u))
            for o, i in rings:
                on = clamp((u * 1.15 - i / len(rings)) * 12); o.scale = (1, 1, max(0.24 * on, 1e-4)); o.keyframe_insert("scale", frame=f)
        frames(fn)
    elif v == "fertig":
        c, tg = cam((30, -28, 76), (0, 0, 74), 28)
        def fn(f, u):
            a = -0.9 + 1.2 * ease(u); K(c, f, loc=(34 * math.cos(a), 34 * math.sin(a), 72 + 4 * u)); K(tg, f, loc=(0, 0, 72 + 3 * u))
        frames(fn)
    elif v == "nacht":
        c, tg = cam((36, -95, 10), (0, 0, 40), 28)
        def fn(f, u):
            KV(licht(gl), f, -2 + 90 * ease(u / 0.8)); K(c, f, loc=lerpv((36, -95, 10), (32, -88, 14), u))
        frames(fn)
    elif v == "final":
        c, tg = cam((14, -40, 3), (0, 0, 20), 24)
        def fn(f, u):
            p = ease(u); K(c, f, loc=lerpv((14, -40, 3), (70, -240, 45), p)); K(tg, f, loc=lerpv((0, 0, 20), (0, 0, 40), p))
        frames(fn)

def eiffel(loc, h):
    """Eiffelturm-Umriss als Gitter (gemeinfreies Bauwerk), Ursprung unten."""
    bm = bmesh.new(); prof = [(0, 1.25), (0.08, 0.95), (0.2, 0.62), (0.35, 0.36), (0.55, 0.2), (0.75, 0.12), (0.92, 0.05), (1.0, 0.0)]
    rings = []
    for z, r in prof:
        rings.append([bm.verts.new((r * h * 0.45 * math.cos(pi / 4 + i * pi / 2), r * h * 0.45 * math.sin(pi / 4 + i * pi / 2), z * h)) for i in range(4)])
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    me = bpy.data.meshes.new("eiffel"); bm.to_mesh(me); bm.free()
    ob = L.link(bpy.data.objects.new("eiffel", me)); ob.location = loc
    sub = ob.modifiers.new("s", "SUBDIVIDE" if False else "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = 3; sub.render_levels = 3
    wf = ob.modifiers.new("w", "WIREFRAME"); wf.thickness = 0.12
    L.setmat(ob, M("eisen", (0.16, 0.12, 0.09), 0.6, 0.5)); return ob

def wind_streaks(n, zr, xr, seed=3, m=None):
    rng = random.Random(seed); m = m or M("wind", (1, 1, 1), 0, 0.5, emit=(0.8, 0.9, 1.0), estr=4.0, alpha=0.6)
    out = []
    for i in range(n):
        o = L.box(f"ws{i}", (rng.uniform(4, 12), 0.05, 0.05), m=m)
        out.append((o, rng.uniform(*zr), rng.uniform(-25, 25), rng.random(), rng.uniform(0.6, 1.2)))
    out.append(xr); return out
def move_streaks(st, f, u):
    xr = st[-1]
    for o, z, y, ph, sp in st[:-1]:
        x = xr[0] + ((ph + u * 2.2 * sp) % 1.0) * (xr[1] - xr[0]); K(o, f, loc=(x, y - 30, z))

# ---------------- Baugrund ----------------
def ground_layers(alpha_=1.0, size=20.0):
    lay = [("sand", SAND, 0.0, 2.0), ("fels", FELS, -2.0, 5.0), ("kongl", KONGL, -7.0, 6.0), ("fels2", FELS, -13.0, 7.0)]
    obs = []
    for nm, m, ztop, th in lay:
        o = L.box(nm, (size, size, th), loc=(0, 0, ztop - th / 2), m=m); obs.append((o, ztop - th / 2))
    return obs
def s_grund():
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.006, 0.008, 1); lights_dark(t=(0, 0, -4), d=1.6)
    if VAR in ("hook", "pfahl"):
        lay = ground_layers()
        water = M("wasser", (0.2, 0.5, 0.9), 0, 0.05, emit=(0.2, 0.55, 1.0), estr=1.5, alpha=0.55)
        wl = [L.box(f"w{i}", (19.8, 19.8, 0.25), loc=(0, 0, z), m=water) for i, z in enumerate((-3.5, -8.0, -12.0))]
        tw = Tower("t", m_glas=glasmat("g2"), scale=0.1, spire=True); tw.grow(1, 100, spire_h=100)
        piles = []
        if VAR == "pfahl":
            rng = random.Random(2)
            for i in range(60):
                a = rng.uniform(0, 2 * pi); r = rng.uniform(0, 1.2) if i < 12 else None
                w = WA[i % 3]; d = rng.uniform(0.2, 1.0); off = rng.uniform(-0.25, 0.25)
                x = d * math.cos(w) - off * math.sin(w); y = d * math.sin(w) + off * math.cos(w)
                p = L.cyl(f"p{i}", 0.05, 4.3, loc=(x, y, -2.15), m=GLOW, verts=10); piles.append(p)
        c, tg = cam((22, -30, 10), (0, 0, -2), 32)
        def fn(f, u):
            p = ease((u - 0.1) / 0.6)
            if VAR == "hook":
                for j, (o, z) in enumerate(lay): K(o, f, loc=(0, 0, z - p * (j * 3.0)))
                for j, o in enumerate(wl): K(o, f, loc=(0, 0, (-3.5, -8.0, -12.0)[j] - p * ((j + 1) * 3.0 - 1.5)))
                K(c, f, loc=lerpv((22, -30, 10), (26, -26, 4), u))
            else:
                for (o, z) in lay:
                    pass
                for m_ in (SAND, FELS, KONGL):
                    KV(alpha(m_), f, 1 - 0.85 * p)
                KV(alpha(water), f, 0.55 * (1 - 0.8 * p))
                K(c, f, loc=lerpv((22, -30, 6), (16, -22, 2), u)); K(tg, f, loc=(0, 0, lerp(0, -2, u)))
        frames(fn)
    elif VAR == "sand":
        # Sandsteinblock bröckelt unter einer Last (Schema)
        L.box("boden", (60, 60, 0.2), loc=(0, 0, -0.1), m=M("boden_d", (0.02, 0.02, 0.022), 0.5, 0.3))
        rng = random.Random(5); chunks = []
        n = 6
        for i in range(n):
            for j in range(n):
                for k in range(4):
                    o = L.box(f"c{i}{j}{k}", (0.98, 0.98, 0.98), loc=(i - n / 2 + .5, j - n / 2 + .5, k + .5), m=FELS)
                    chunks.append((o, Vector(o.location), Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)), rng.uniform(0, 0.3)))
        press = L.box("last", (6.4, 6.4, 1.2), loc=(0, 0, 4.6), m=STAHL_D)
        c, tg = cam((10, -12, 7), (0, 0, 2), 38)
        def fn(f, u):
            p = ease((u - 0.2) / 0.3); K(press, f, loc=(0, 0, 4.6 - 1.6 * ease((u - 0.25) / 0.6)))
            for o, l0, dv, dl in chunks:
                q = clamp((u - 0.35 - dl) / 0.5); off = dv * 1.4 * q + Vector((0, 0, -l0.z * 0.6 * q * q))
                K(o, f, loc=tuple(l0 + off), rot=(dv.x * q * 1.2, dv.y * q, 0))
            K(c, f, loc=lerpv((10, -12, 7), (9, -10, 5), u))
        frames(fn)
    elif VAR == "sinken":
        gnd = L.box("weich", (20, 20, 3), loc=(0, 0, -1.5), m=M("weich", (0.55, 0.42, 0.28), 0, 0.95, bump=0.8))
        tw = Tower("t", m_glas=glasmat("g3"), scale=0.1); tw.grow(1, 100, spire_h=100)
        c, tg = cam((9, -13, 3), (0, 0, 3), 40)
        def fn(f, u):
            p = ease((u - 0.1) / 0.8); K(tw.root, f, loc=(0, 0, -1.8 * p), rot=(0.1 * p, 0, 0)); K(c, f, loc=lerpv((9, -13, 3), (8, -12, 2.4), u))
        frames(fn)

# ---------------- Bohren (1 BE = 1 m) ----------------
def xray_ground(a=0.18, size=60, depth=50):
    m = M("erde_x", (0.55, 0.42, 0.28), 0, 0.9, alpha=a)
    g = L.box("erde", (size, size, depth), loc=(0, 0, -depth / 2), m=m)
    L.box("oberfl", (size, size, 0.05), loc=(0, 0, 0.01), m=M("oberfl", (0.6, 0.46, 0.3), 0, 0.9, alpha=0.35))
    return g, m
def rig(loc=(0, 0, 0)):
    root = L.empty("rig", loc)
    for nm, sz, lc, m in (("base", (6, 3.6, 1.4), (-2.5, 0, 0.7), GELB), ("kette1", (6.4, 0.8, 1.0), (-2.5, 1.9, 0.5), STAHL_D),
                          ("kette2", (6.4, 0.8, 1.0), (-2.5, -1.9, 0.5), STAHL_D), ("haus", (3, 3, 2.4), (-3.5, 0, 2.6), GELB),
                          ("mast", (0.7, 0.7, 26), (0.2, 0, 13.5), GELB), ("kopf", (1.2, 1.2, 1.0), (0.6, 0, 26.5), STAHL_D)):
        o = L.box(nm, sz, loc=lc, m=m); o.parent = root
    kelly = L.cyl("kelly", 0.22, 24, loc=(1.2, 0, 13), m=STAHL, verts=12); kelly.parent = root
    auger = L.cyl("auger", 0.75, 2.2, loc=(1.2, 0, 0.6), m=STAHL_D, verts=24); auger.parent = kelly
    auger.location = (0, 0, -12.6)
    return root, kelly
def s_bohr():
    if VAR in ("rig", "mass"): sky(28, 210, 0.3, 3.5)
    if VAR == "rig":
        desert(); r, kelly = rig((-1.2, 0, 0))
        rng = random.Random(1); dirt = [L.box(f"d{i}", (0.25, 0.25, 0.2), m=SAND) for i in range(30)]
        for i in range(5): figur((rng.uniform(4, 9), rng.uniform(-6, -3), 0))
        c, tg = cam((16, -22, 5), (0, 0, 6), 32)
        def fn(f, u):
            K(kelly, f, loc=(0, 0, 13 - 3.0 * u), rot=(0, 0, u * 40))
            for i, o in enumerate(dirt):
                ph = (u * 3 + i / 30) % 1; a = i * 2.4
                K(o, f, loc=(1.2 * 0 + 1.6 * ph * math.cos(a) + 0, 1.6 * ph * math.sin(a), 0.2 + 2.4 * ph * (1 - ph)))
            K(c, f, loc=lerpv((16, -22, 5), (13, -19, 4), u))
        frames(fn); return
    if VAR == "mass":
        g, gm = xray_ground(0.12)
    else:
        sc.view_settings.exposure = 0.0
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.006, 0.008, 1)
        lights_dark(t=(0, 0, -8), d=1.6)
        dp = 14 if VAR in ("kollaps", "polymer") else 20
        gm = M("erde_x", (0.55, 0.42, 0.28), 0, 0.9, alpha=0.1)
        g = L.box("erde", (12, 12, dp + 2), loc=(0, 0, -(dp + 2) / 2), m=gm)
        L.box("oberfl", (12, 12, 0.05), loc=(0, 0, 0.01), m=M("oberfl", (0.6, 0.46, 0.3), 0, 0.9, alpha=0.3))
    hole_m = M("loch", (0.03, 0.03, 0.03), 0, 0.9, alpha=0.6)
    if VAR == "mass":
        hole = L.cyl("loch", 0.75, 43, loc=(0, 0, -21.5), m=hole_m, verts=32)
        for k in range(13):  # 13 Geschosse à 3,3 m
            L.box(f"g{k}", (8, 8, 3.1), loc=(-10, 0, 1.6 + k * 3.3), m=M(f"haus{k}", (0.55, 0.53, 0.5), 0, 0.7))
        L.box("massL", (0.2, 0.2, 43), loc=(2.5, 0, -21.5), m=GLOW); L.box("massH", (0.2, 0.2, 43), loc=(-15, 0, 21.5), m=GLOW)
        c, tg = cam((30, -70, 4), (-4, 0, 0), 30)
        def fn(f, u): K(c, f, loc=lerpv((30, -70, 6), (24, -62, 2), u))
        frames(fn); return
    depth = 14 if VAR in ("kollaps", "polymer") else 20
    wall = L.lathe("wand", [(0.78, 0), (0.78, -depth)], 32, M("wand", (0.5, 0.38, 0.25), 0, 0.9, alpha=0.5))
    if VAR == "kollaps":
        rng = random.Random(4); ch = []
        for i in range(70):
            a = rng.uniform(0, 2 * pi); z = rng.uniform(-depth, -0.5)
            o = L.box(f"k{i}", (0.25, 0.25, 0.2), loc=(0.8 * math.cos(a), 0.8 * math.sin(a), z), m=FELS); ch.append((o, a, z, rng.uniform(0, .6)))
        c, tg = cam((10, -18, -2), (0, 0, -7), 32)
        def fn(f, u):
            for o, a, z, d in ch:
                q = clamp((u - d) / 0.4); r = 0.8 - 0.55 * q; K(o, f, loc=(r * math.cos(a), r * math.sin(a), z - 3 * q * q), rot=(q * 2, q, 0))
            K(c, f, loc=lerpv((10, -18, -2), (8, -15, -4), u))
        frames(fn)
    elif VAR == "polymer":
        pm = M("polymer", (0.2, 0.75, 0.45), 0, 0.1, emit=(0.1, 0.6, 0.3), estr=0.6, alpha=0.55)
        fl = L.cyl("fluid", 0.74, 1, loc=(0, 0, 0), m=pm, verts=32); fl.data.transform(Matrix.Translation((0, 0, 0.5))); fl.location = (0, 0, -depth)
        arrows = []
        for i in range(16):
            a = i * pi / 4; z = -2 - (i // 8) * 6 - 2
            bpy.ops.mesh.primitive_cone_add(radius1=0.18, depth=0.5, location=(0.45 * math.cos(a), 0.45 * math.sin(a), z), rotation=(0, pi / 2, a)); o = bpy.context.active_object; L.setmat(o, GLOW); arrows.append(o)
        c, tg = cam((10, -18, -2), (0, 0, -7), 32)
        def fn(f, u):
            p = ease(u / 0.6); K(fl, f, s=(1, 1, max(depth * p, 0.01)))
            for i, o in enumerate(arrows):
                vis = clamp((u - 0.55) * 6); o.scale = (vis + 1e-3,) * 3; o.keyframe_insert("scale", frame=f)
            K(c, f, loc=lerpv((10, -18, -2), (8, -15, -4), u))
        frames(fn)
    elif VAR == "korb":
        pm = M("polymer", (0.2, 0.75, 0.45), 0, 0.1, emit=(0.1, 0.6, 0.3), estr=0.6, alpha=0.5)
        fl = L.cyl("fluid", 0.74, 1, m=pm, verts=32); fl.data.transform(Matrix.Translation((0, 0, 0.5)))
        con = L.cyl("beton", 0.74, 1, m=BETON, verts=32); con.data.transform(Matrix.Translation((0, 0, 0.5)))
        cage = L.empty("korb", (0, 0, 0))
        for i in range(10):
            a = i * 2 * pi / 10; o = L.cyl(f"st{i}", 0.03, depth, loc=(0.55 * math.cos(a), 0.55 * math.sin(a), -depth / 2), m=STAHL, verts=6); o.parent = cage
        for k in range(10):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.025, location=(0, 0, -depth + 1 + k * depth / 10)); o = bpy.context.active_object; L.setmat(o, STAHL); o.parent = cage
        trem = L.cyl("tremie", 0.12, depth + 4, loc=(0, 0, -depth / 2 + 2), m=STAHL_D, verts=10)
        c, tg = cam((12, -24, 0), (0, 0, -8), 32)
        def fn(f, u):
            K(cage, f, loc=(0, 0, 14 * (1 - ease(u / 0.4))))
            pc = ease((u - 0.4) / 0.55); hc = depth * pc
            K(con, f, loc=(0, 0, -depth), s=(1, 1, max(hc, 0.01))); K(fl, f, loc=(0, 0, -depth + hc), s=(1, 1, max(depth - hc, 0.01)))
            K(c, f, loc=lerpv((12, -24, 0), (9, -19, -4), u))
        frames(fn)
    elif VAR == "reibung":
        L.cyl("pfahl", 0.75, 20, loc=(0, 0, -10), m=BETON, verts=32)
        arrows = []
        for k in range(8):
            for s_ in (-1, 1):
                bpy.ops.mesh.primitive_cone_add(radius1=0.2, depth=0.7, location=(s_ * 1.05, -0.3, -2 - k * 2.2)); o = bpy.context.active_object; L.setmat(o, GLOW); arrows.append((o, k))
        bpy.ops.mesh.primitive_cone_add(radius1=0.6, depth=1.6, location=(0, 0, 2.2), rotation=(pi, 0, 0)); load = bpy.context.active_object; L.setmat(load, GLOW_B)
        c, tg = cam((12, -26, -4), (0, 0, -8), 32)
        def fn(f, u):
            for o, k in arrows:
                vis = clamp((u - 0.15 - k * 0.06) * 6); o.scale = (vis + 1e-3,) * 3; o.keyframe_insert("scale", frame=f)
            K(load, f, loc=(0, 0, 2.2 - 0.6 * math.sin(u * pi * 3) ** 2)); K(c, f, loc=lerpv((12, -26, -4), (10, -22, -6), u))
        frames(fn)

# ---------------- Fundamentplatte (1 BE = 2 m) ----------------
def pile_field(n=194, seed=3):
    rng = random.Random(seed); pts = []; tries = 0
    while len(pts) < n and tries < 40000:
        tries += 1; w = rng.randrange(3); d = rng.uniform(0, 26); off = rng.uniform(-7, 7)
        x = d * math.cos(WA[w]) - off * math.sin(WA[w]); y = d * math.sin(WA[w]) + off * math.cos(WA[w])
        if all((x - a) ** 2 + (y - b) ** 2 > 2.0 ** 2 for a, b in pts): pts.append((x, y))
    return [L.cyl(f"p{i}", 0.38, 21.5, loc=(x, y, -10.75), m=BETON, verts=10) for i, (x, y) in enumerate(pts)]
def s_platte():
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.006, 0.008, 1); lights_dark(t=(0, 0, -4), d=3.5)
    g, gm = xray_ground(0.1, size=80, depth=26)
    piles = pile_field()
    slab = []
    for w in range(3):
        o = prism("raft", wing_poly(WA[w], 27, 16), BETON, 0, 1); o.scale = (1, 1, 1e-3); slab.append(o)
    o = prism("raftc", hexpoly(8), BETON, 0, 1.03); o.scale = (1, 1, 1e-3); slab.append(o)
    if VAR == "guss":
        c, tg = cam((40, -55, 26), (0, 0, -3), 32)
        def fn(f, u):
            h = 1.85 * ease((u - 0.1) / 0.8)
            for k_, o in enumerate(slab): o.scale = (1, 1, max(h * (1.0 + 0.012 * k_), 1e-3)); o.keyframe_insert("scale", frame=f)
            K(c, f, loc=lerpv((40, -55, 26), (34, -48, 20), u))
        frames(fn)
    else:  # titan: Gitter mit Strompulsen unter der Platte
        for k_, o in enumerate(slab): o.scale = (1, 1, 1.85 * (1 + 0.012 * k_))
        gridm = M("titan", (0.3, 0.6, 1), 0.5, 0.3, emit=(0.3, 0.6, 1.0), estr=0.5)
        nt = gridm.node_tree; b = nt.nodes["Principled BSDF"]
        lines = []
        for i in range(-12, 13):
            lines.append(L.box(f"gx{i}", (50, 0.08, 0.08), loc=(0, i * 2.0, -0.6), m=gridm)); lines.append(L.box(f"gy{i}", (0.08, 50, 0.08), loc=(i * 2.0, 0, -0.6), m=gridm))
        pulses = [L.box(f"pu{i}", (2.5, 0.2, 0.2), loc=(0, 0, -0.6), m=GLOW_B) for i in range(16)]
        rng = random.Random(9); drops = [L.cyl(f"tr{i}", 0.25, 0.25, m=M("tropfen", (0.2, 0.5, 0.9), 0, 0.05, alpha=0.6), verts=12) for i in range(20)]
        c, tg = cam((30, -36, -9), (0, 0, -2), 30)
        def fn(f, u):
            KV(estr(gridm), f, 1.2 + 0.8 * math.sin(u * 20))
            for i, o in enumerate(pulses):
                ph = (u * 2.5 + i / 16) % 1; row = (i % 8 - 4) * 4.0
                K(o, f, loc=(-25 + 50 * ph, row, -0.6) if i < 8 else (row, -25 + 50 * ph, -0.6), rot=(0, 0, 0 if i < 8 else pi / 2))
            for i, o in enumerate(drops):
                ph = (u * 1.5 + i / 20) % 1; x = rng.uniform(-15, 15) if f == 1 else o.location.x
                K(o, f, loc=(((i * 7) % 30) - 15, ((i * 11) % 30) - 15, -6 + 5 * ph))
            K(c, f, loc=lerpv((30, -36, -9), (26, -32, -8), u))
        frames(fn)

# ---------------- Baustelle (1 BE = 10 m, wie Turm) ----------------
def excavator(name, loc, rot=0.0):
    root = L.empty(name, loc); root.rotation_euler = (0, 0, rot)
    for nm, sz, lc, m in (("_k", (0.6, 0.35, 0.18), (0, 0, 0.09), STAHL_D), ("_b", (0.45, 0.3, 0.25), (0, 0, 0.3), GELB), ("_c", (0.18, 0.2, 0.18), (0.12, 0.05, 0.5), GELB)):
        o = L.box(name + nm, sz, loc=lc, m=m); o.parent = root
    arm = L.empty(name + "_arm", (0.2, 0, 0.4)); arm.parent = root
    a1 = L.box(name + "_a1", (0.7, 0.08, 0.08), loc=(0.35, 0, 0.1), m=GELB); a1.parent = arm
    a2 = L.box(name + "_a2", (0.08, 0.08, 0.5), loc=(0.7, 0, -0.15), m=GELB); a2.parent = arm
    return root, arm
def s_site():
    if VAR == "rahmen": sky(1.5, 245, 0.3, 3.5)
    else: sky(30, 200, 0.3, 3.5)
    desert(); city(seed=7)
    pit = L.box("grube", (26, 26, 0.6), loc=(0, 0, -0.25), m=M("grube", (0.48, 0.36, 0.23), 0, 0.95, bump=0.6))
    if VAR == "fertig" or VAR == "rahmen":
        for w in range(3): prism("raft", wing_poly(WA[w], 9.6, 5.2), BETON, -0.05, 0.37)
        prism("raftc", hexpoly(3.0), BETON, -0.05, 0.39)
    exs = []
    if VAR in ("aushub", "rahmen"):
        rng = random.Random(3)
        for i in range(6): exs.append(excavator(f"ex{i}", (rng.uniform(-9, 9), rng.uniform(-9, 9), 0), rng.uniform(0, 2 * pi)))
        trucks = [L.box(f"lkw{i}", (0.8, 0.3, 0.3), loc=(0, 0, 0.15), m=WEISS) for i in range(4)]
    if VAR == "rahmen":
        c, tg = cam((14, -40, 6), (0, 0, 1), 24)
        def fn(f, u):
            for r, arm in exs: K(arm, f, rot=(0, -0.3 * math.sin(u * 8 + r.location.x), 0))
            K(c, f, loc=lerpv((14, -40, 6), (16, -46, 7), u))
        frames(fn); return
    c, tg = cam((10, -14, 3), (2, 0, 0), 40)
    def fn(f, u):
        for r, arm in exs:
            K(arm, f, rot=(0, -0.35 * math.sin(u * 10 + r.location.x), 0)); K(r, f, rot=(0, 0, r.rotation_euler.z + 0.002))
        if VAR == "aushub":
            for i, t_ in enumerate(trucks):
                ph = (u * 0.8 + i / 4) % 1; K(t_, f, loc=(-40 + 80 * ph, -18 + i * 1.2, 0.15))
        K(c, f, loc=lerpv((10, -14, 3), (8, -11, 2.4), ease(u)))
    frames(fn)

# ---------------- Wirbel (Draufsicht, Schema) ----------------
def s_wirbel():
    stage_dark()
    if VAR in ("zylinder", "burj"):
        L.area("top", (0, 0, 30), 30, 3000, target=(0, 0, 0))
        if VAR == "zylinder": L.cyl("turm", 1.0, 2, loc=(0, 0, 1), m=BETON, verts=48)
        else:
            for w in range(3): prism("y", wing_poly(WA[w], 1.6, 1.0), BETON, 0, 2)
            prism("yc", hexpoly(0.6, pi / 6), BETON, 0, 2)
        rng = random.Random(4); NP = 260
        pm = M("teil", (1, 1, 1), 0, 0.5, emit=(0.85, 0.92, 1.0), estr=3.0)
        po = M("teil_o", (1, .5, .2), 0, 0.5, emit=ORANGE, estr=5.0)
        parts = []
        for i in range(NP):
            o = L.box(f"q{i}", (0.28, 0.05, 0.05), m=po if i % 5 == 0 else pm)
            parts.append([o, rng.uniform(-14, 14), rng.uniform(-6, 6)])
        c, tg = cam((0, -0.01, 26), (0, 0, 0), 35)
        # Wirbelstraße: abwechselnd links/rechts abgelöste Punktwirbel, die mit 0,8 U mitschwimmen
        U = 4.0; T = 1.0 if VAR == "zylinder" else 0.35
        dt = 1.0 / 12
        for f in range(1, N + 1):
            t = f * dt; vort = []
            k = 0
            while k * T / 2 < t:
                age = t - k * T / 2; s_ = 1 if k % 2 == 0 else -1
                if VAR == "burj": s_ *= rng.uniform(0.3, 0.6) if False else 0.45
                y0 = 0.6 * s_ if VAR == "zylinder" else (0.5 if k % 3 == 0 else -0.5 if k % 3 == 1 else 0.0)
                vort.append((1.2 + 0.8 * U * age, y0, -s_ * (6.0 if VAR == "zylinder" else 2.2), age)); k += 1
            for p in parts:
                o, x, y = p
                vx, vy = U, 0.0
                r2c = x * x + y * y
                if r2c < 6: vx *= max(0.0, (r2c - 1.0) / 5.0); vy += (-y / max(r2c, 0.3)) * 0.0 + (1.0 if y > 0 else -1.0) * (2.0 if x < 0 and r2c < 4 else 0)
                for vxp, vyp, G, age in vort:
                    dx, dy = x - vxp, y - vyp; d2 = dx * dx + dy * dy + 0.25
                    if d2 < 30: vx += -G * dy / (2 * pi * d2) * math.exp(-age * 0.25); vy += G * dx / (2 * pi * d2) * math.exp(-age * 0.25)
                x += vx * dt; y += vy * dt
                if x > 14 or abs(y) > 8 or (x * x + y * y) < 1.0: x, y = -14 + rng.random() * 0.5, rng.uniform(-6, 6)
                p[1], p[2] = x, y
                ang = math.atan2(vy, vx); K(o, f, loc=(x, y, 0.3), rot=(0, 0, ang))
        return
    # Seitenansicht: einfacher Turm schaukelt sich auf (schaukel/takt)
    L.area("key", (14, -16, 14), 14, 3500, target=(0, 0, 6)); L.area("rim", (-12, 10, 10), 8, 2000, col=(1, .8, .6), target=(0, 0, 6))
    tw = L.cyl("turm", 0.8, 14, loc=(0, 0, 7), m=BETON, verts=32); tw.data.transform(Matrix.Translation((0, 0, 0))); tw.location = (0, 0, 7)
    piv = L.empty("piv", (0, 0, 0)); tw.parent = piv; tw.location = (0, 0, 7)
    ghost = L.cyl("gh", 0.8, 14, loc=(0, 0, 7), m=GHOST, verts=32)
    arr = []
    for s_ in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(radius1=0.6, depth=1.6, location=(s_ * 3.2, 0, 11), rotation=(0, -s_ * pi / 2, 0)); o = bpy.context.active_object; L.setmat(o, GLOW); arr.append((o, s_))
    st = wind_streaks(30, zr=(1, 14), xr=(-20, 20), m=M("wind2", (1, 1, 1), 0, 0.5, emit=(0.8, 0.9, 1.0), estr=3.0, alpha=0.5))
    for o, z, y, ph, sp in st[:-1]: o.scale = (0.4, 1, 1)
    c, tg = cam((0, -40, 7), (0, 0, 7), 35)
    def fn(f, u):
        move_streaks([(o, z, 29.5, ph, sp) for o, z, y, ph, sp in st[:-1]] + [st[-1]], f, u)
        fr_ = 3.0 if VAR == "schaukel" else 1.6
        for o, s_ in arr:
            on = max(0.0, s_ * math.sin(2 * pi * u * fr_)); o.scale = (on + 1e-3,) * 3; o.keyframe_insert("scale", frame=f)
        amp = 0.02 + 0.08 * u if VAR == "schaukel" else 0.06
        K(piv, f, rot=(0, amp * math.sin(2 * pi * u * (3.0 if VAR == "schaukel" else 1.6)), 0)); K(c, f, loc=lerpv((0, -40, 7), (0, -37, 7), u))
    frames(fn)

# ---------------- Blume ----------------
def petal(name, ang, length=3.0, width=0.5, m=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12); o = bpy.context.active_object; o.name = name
    o.scale = (length / 2, width / 2, 0.06); o.location = (length / 2 * math.cos(ang), length / 2 * math.sin(ang), 0.3); o.rotation_euler = (0, -0.12, ang)
    L.setmat(o, m); return o
def s_blume():
    stage_dark()
    pm = M("bluete", (0.95, 0.95, 0.9), 0, 0.45, emit=(1, 1, 0.95), estr=0.15)
    root = L.empty("blume", (0, 0, 1))
    obs = [petal(f"pt{i}", WA[i], 3.2, 0.7, pm) for i in range(3)] + [petal(f"ps{i}", WA[i] + pi / 3, 2.6, 0.22, pm) for i in range(3)]
    for o in obs: o.parent = root
    bpy.ops.mesh.primitive_cone_add(radius1=0.6, radius2=0.25, depth=0.5, location=(0, 0, 0.5)); cr = bpy.context.active_object; L.setmat(cr, pm); cr.parent = root
    L.cyl("stiel", 0.08, 6, loc=(0, 0, -2.2), m=M("stiel", (0.15, 0.35, 0.12), 0, 0.6), verts=8)
    if VAR == "teaser":
        lights_dark(t=(0, 0, 1), k=0.6, d=0.6)
        c, tg = cam((5, -7, 5), (0, 0, 1), 40, dof=2.8)
        def fn(f, u): K(root, f, rot=(0.0, 0.0, u * 1.2)); K(c, f, loc=lerpv((5, -7, 5), (4.2, -6, 4.2), u))
        frames(fn)
    else:
        L.area("top", (0, 0, 40), 20, 6000, target=(0, 0, 0))
        tw = Tower("y", m_glas=glasmat("yg"), scale=0.35, spire=False); tw.root.location = (0, 0, 0)
        c, tg = cam((0.01, -0.5, 34), (0, 0, 0), 40)
        def fn(f, u):
            p = ease((u - 0.3) / 0.45)
            K(root, f, s=1.0 * (1 - p) + 1e-3); K(tw.root, f, s=(0.35, 0.35, max(0.35 * p, 1e-4)))
            K(c, f, loc=lerpv((0.01, -0.5, 34), (0.01, -18, 26), ease((u - 0.55) / 0.45)))
        frames(fn)

# ---------------- Kern + Flügel (Explosionsansicht) ----------------
def s_kern():
    stage_dark(); lights_dark(t=(0, 0, 5), d=1.5)
    core = prism("kern", hexpoly(2.5, pi / 6), BETON, 0, 12)
    wings = [prism(f"fl{w}", wing_poly(WA[w], 9, 4.2), glasmat(f"fg{w}"), 0, 10) for w in range(3)]
    edge = [prism(f"ed{w}", wing_poly(WA[w], 2.6, 4.3), GLOW, 10, 0.15) for w in range(3)]
    c, tg = cam((28, -30, 22), (0, 0, 5), 32)
    def fn(f, u):
        p = ease(u / 0.35) * (1 - ease((u - 0.65) / 0.3))
        for w, o in enumerate(wings): K(o, f, loc=(7 * p * math.cos(WA[w]), 7 * p * math.sin(WA[w]), 2 * p))
        for w, o in enumerate(edge): K(o, f, loc=(7 * p * math.cos(WA[w]), 7 * p * math.sin(WA[w]), 2 * p))
        K(core, f, loc=(0, 0, 3 * p)); a = -0.85 + 0.6 * u; K(c, f, loc=(42 * math.cos(a), 42 * math.sin(a), 24))
    frames(fn)

# ---------------- Windkanal (1 BE = 1 m) ----------------
def s_kanal():
    stage_dark(); lights_dark(t=(0, 0, 1), d=0.8)
    glas = M("kanalglas", (0.8, 0.9, 1.0), 0, 0.05, alpha=0.12)
    L.box("kanal_b", (12, 3.2, 0.1), loc=(0, 0, 0.05), m=STAHL_D); L.box("kanal_w", (12, 0.05, 2.6), loc=(0, 1.6, 1.3), m=glas)
    L.box("kanal_d", (12, 3.2, 0.05), loc=(0, 0, 2.6), m=glas)
    disc = L.cyl("dreh", 1.0, 0.06, loc=(0, 0, 0.13), m=STAHL, verts=48)
    tw = Tower("m", m_glas=glasmat("mg"), scale=0.02, spire=True); tw.grow(1, 100, spire_h=100); tw.root.location = (0, 0, 0.16)
    tw.root.parent = disc; tw.root.location = (0, 0, 0.03)
    figur((1.6, -2.6, 0), 1.7)
    sm = M("rauch", (1, 1, 1), 0, 0.5, emit=(0.9, 0.95, 1), estr=2.0, alpha=0.5)
    lines = [L.box(f"r{i}", (0.6, 0.015, 0.015), m=sm) for i in range(60)]
    c, tg = cam((3.5, -7.5, 1.6), (0, 0, 0.9), 32)
    def fn(f, u):
        K(disc, f, rot=(0, 0, 0.6 * ease(u)))
        for i, o in enumerate(lines):
            ph = (u * 2.5 + i / 60 * 3) % 1; z = 0.2 + (i % 12) * 0.14; x = -5.5 + 11 * ph
            dy = 0.25 * math.sin(x * 3 + i) if x > 0.2 else 0
            K(o, f, loc=(x, ((i // 12) - 2) * 0.3 + dy, z))
        K(c, f, loc=lerpv((3.5, -7.5, 1.6), (3.0, -6.6, 1.5), u))
    frames(fn)

# ---------------- Bau (Zeitraffer etc.) ----------------
def s_bau():
    v = VAR
    gl = glasmat("glas", night=(v == "nacht")); tw = Tower("b", m_glas=gl, concrete=True, spire=(v in ("luecke",)))
    if v == "nacht": night_sky(); city(night=True)
    elif v == "hitze": sky(70, 180, 0.3, 5.0); city()
    elif v == "luecke": sky(2, 245, 0.3, 3.5); city()
    else: sky(25, 210, 0.32, 3.5); city()
    desert()
    for w in range(3): prism("raft", wing_poly(WA[w], 9.6, 5.2), BETON, -0.05, 0.1)
    cranes = []
    def add_cranes(h):
        for i, w in enumerate(WA):
            r, top = crane(f"kr{i}", (3.6 * math.cos(w + 0.35), 3.6 * math.sin(w + 0.35), h), 2.6, 6, w); cranes.append((r, top, i))
    if v == "zeitraffer":
        add_cranes(5); lamp = L.point("baulicht", (0, 0, 6), 0, col=(1, .7, .4), r=3)
        c, tg = cam((48, -96, 6), (0, 0, 26), 30)
        def fn(f, u):
            Hc = 4 + 54 * ease(u); Hg = max(0, Hc - 14)
            tw.grow(f, Hc, Hg)
            day = (u * 3.0) % 1.0; el = 50 * math.sin(day * pi) - 8
            sun_at(f, el, strength=0.03 + 0.32 * clamp((el + 4) / 20), sun=3.5 * clamp(el / 15))
            lamp.data.energy = 4000 * clamp((-el) / 8); lamp.data.keyframe_insert("energy", frame=f); K(lamp, f, loc=(0, 0, Hc + 1))
            for r, top, i in cranes:
                rad = 3.6 - 1.6 * clamp(Hc / 58); K(r, f, loc=(rad * math.cos(WA[i] + 0.35), rad * math.sin(WA[i] + 0.35), Hc)); K(top, f, rot=(0, 0, WA[i] + 3 * math.sin(u * 20 + i)))
            K(c, f, loc=lerpv((48, -96, 6), (44, -88, 16), u)); K(tg, f, loc=(0, 0, 18 + 20 * u))
        frames(fn)
    elif v == "kraene":
        Hc = 40; tw.grow(1, Hc, 26); add_cranes(Hc)
        c, tg = cam((14, -18, Hc + 6), (0, 0, Hc + 3), 28)
        def fn(f, u):
            for r, top, i in cranes: K(top, f, rot=(0, 0, WA[i] + 1.4 * math.sin(u * 4 + i * 2)))
            a = -1.0 + 0.5 * u; K(c, f, loc=(24 * math.cos(a), 24 * math.sin(a), Hc + 6 - 2 * u))
        frames(fn)
    elif v == "hitze":
        Hc = 22; tw.grow(1, Hc, 10); add_cranes(Hc)
        hot = M("heiss", (0.6, 0.3, 0.1), 0, 0.8, emit=ORANGE, estr=0.0)
        top = prism("heisszone", hexpoly(2.55, pi / 6), hot, Hc - 1.5, 1.5)
        c, tg = cam((26, -40, Hc - 4), (0, 0, Hc - 2), 32)
        def fn(f, u): KV(estr(hot), f, 0.6 + 1.6 * ease(u)); K(c, f, loc=lerpv((26, -40, Hc - 4), (20, -32, Hc - 2), u))
        frames(fn)
    elif v == "nacht":
        Hc = 36; tw.grow(1, Hc, 22); add_cranes(Hc); KV(licht(gl), 1, 22)
        for i in range(4):
            a = i * pi / 2; L.point(f"fl{i}", (4 * math.cos(a), 4 * math.sin(a), Hc + 2), 2500, col=(1, .85, .6), r=1.0)
        flow = M("frischbeton", (0.5, 0.5, 0.5), 0, 0.3, emit=(1, 0.8, 0.5), estr=0.3)
        pour = L.cyl("strahl", 0.15, 1.5, loc=(1.2, 0.5, Hc + 0.5), m=flow, verts=8)
        c, tg = cam((16, -22, Hc + 5), (0, 0, Hc), 30)
        def fn(f, u):
            for r, top, i in cranes: K(top, f, rot=(0, 0, WA[i] + 0.8 * math.sin(u * 3 + i)))
            K(pour, f, s=(1, 1, 0.8 + 0.3 * math.sin(u * 30))); K(c, f, loc=lerpv((16, -22, Hc + 5), (13, -19, Hc + 4), u))
        frames(fn)
    elif v == "schwank":
        Hc = 52; tw.grow(1, Hc, 40); add_cranes(Hc)
        gh = Tower("gh", m_glas=GHOST, spire=False); gh.grow(1, Hc)
        c, tg = cam((50, -110, 14), (0, 0, 28), 28)
        def fn(f, u):
            K(tw.root, f, rot=(0, 0.012 * math.sin(u * 2 * pi * 2), 0)); K(gh.root, f, rot=(0, -0.012 * math.sin(u * 2 * pi * 2), 0))
            K(c, f, loc=lerpv((50, -110, 14), (46, -100, 18), u))
        frames(fn)
    elif v == "luecke":
        tw.grow(1, TOP_C, TOP_C, spire_h=TOP_C)
        wire = M("umriss", (1, .4, .1), 0, 0.5, emit=ORANGE, estr=3.0, alpha=0.35)
        sp = L.lathe("lueck", [(0, 0), (2.0, 0), (1.0, 13), (0.3, 20), (0.02, 24.2), (0, 24.2)], 24, wire); sp.location = (0, 0, TOP_C)
        c, tg = cam((45, -95, 30), (0, 0, 55), 28)
        def fn(f, u): KV(alpha(wire), f, 0.1 + 0.3 * ease(u)); K(c, f, loc=lerpv((45, -95, 30), (40, -86, 38), u))
        frames(fn)

def s_schalung():
    """Kletterschalung an der Kernwand (1 BE = 1 m)."""
    sky(20, 210, 0.3, 3.5)
    L.box("unten", (3000, 3000, 0.2), loc=(0, 0, -30), m=SAND)
    wall = L.box("wand", (10, 0.6, 12), loc=(0, 0, 6), m=BETON)
    neu = L.box("neu", (10, 0.6, 1), loc=(0, 0, 12), m=M("nass", (0.3, 0.3, 0.3), 0, 0.3)); neu.data.transform(Matrix.Translation((0, 0, 0.5)))
    form = L.empty("form", (0, 0, 8))
    for s_ in (-1, 1):
        o = L.box(f"tafel{s_}", (10.4, 0.15, 4.2), loc=(0, s_ * 0.45, 2.1), m=M("schal", (0.75, 0.55, 0.15), 0, 0.6)); o.parent = form
        b = L.box(f"buehne{s_}", (10.4, 2.4, 0.15), loc=(0, s_ * 1.7, -0.2), m=STAHL_D); b.parent = form
        for k in range(3):
            h = L.cyl(f"zyl{s_}{k}", 0.12, 3.4, loc=(-3 + 3 * k, s_ * 1.1, -1.9), m=STAHL, verts=10); h.parent = form
        for k in range(5):
            r_ = L.box(f"gel{s_}{k}", (0.06, 0.06, 1.1), loc=(-4.5 + 2.25 * k, s_ * 2.85, 0.35), m=GELB); r_.parent = form
    for i in range(3): figur((-3 + 3 * i, -1.7, 8.0 - 0.2 + 0.0))
    c, tg = cam((16, -20, 17), (0, 0, 10), 28)
    def fn(f, u):
        lift = ease((u - 0.05) / 0.4) * 4.0; K(form, f, loc=(0, 0, 8 + lift))
        fill = ease((u - 0.5) / 0.45); K(neu, f, s=(1, 1, max(fill * 4.0, 1e-3)))
        K(c, f, loc=lerpv((16, -20, 17), (14, -18, 18), u))
    frames(fn)

def s_mischer():
    stage_dark(); lights_dark(t=(0, 0, 2), d=0.7)
    drum = L.lathe("trommel", [(0.0, 0), (1.2, 0.2), (1.5, 1.6), (1.2, 3.2), (0.6, 3.8), (0.55, 3.9)], 32, M("trommel", (0.75, 0.75, 0.78), 0.7, 0.35))
    drum.rotation_euler = (0, -1.25, 0); drum.location = (-1.5, 0, 1.2)
    stripe = L.lathe("streifen", [(1.51, 1.2), (1.51, 1.5)], 32, GLOW); stripe.parent = drum
    rng = random.Random(2); ice = [L.box(f"eis{i}", (0.22, 0.22, 0.22), m=M("eis", (0.8, 0.92, 1.0), 0, 0.05, trans=0.6)) for i in range(26)]
    sch = L.box("rutsche", (0.5, 1.4, 0.06), loc=(2.6, 0, 3.5), rot=(0, 0.5, 0), m=STAHL)
    c, tg = cam((5, -6, 3.5), (1.5, 0, 2.6), 35, dof=2.5)
    def fn(f, u):
        K(drum, f, rot=(u * 6, -1.25, 0))
        for i, o in enumerate(ice):
            ph = (u * 2.0 + i / 26) % 1; K(o, f, loc=(3.2 - 1.2 * ph, (i % 5 - 2) * 0.15, 4.4 - 2.2 * ph * ph), rot=(ph * 4, ph * 3, i))
        K(c, f, loc=lerpv((5, -6, 3.5), (4.5, -5.5, 3.3), u))
    frames(fn)

def s_pumpe():
    sky(22, 215, 0.32, 3.5); desert(); city()
    gl = glasmat("glas"); tw = Tower("b", m_glas=gl, concrete=True, spire=False); Hc = 60.1 if VAR == "rekord" else 48; tw.grow(1, Hc, Hc - 16)
    rohr = L.cyl("leitung", 0.12, Hc, loc=(2.7, -0.6, Hc / 2), m=STAHL_D, verts=10)
    pumpe = L.box("pumpe", (3.0, 1.4, 1.2), loc=(5.0, -2.5, 0.6), m=M("pumpe", (0.85, 0.85, 0.82), 0.3, 0.4))
    L.box("rohr_h", (2.4, 0.24, 0.24), loc=(3.8, -1.6, 0.4), m=STAHL_D)
    pulses = [L.cyl(f"puls{i}", 0.2, 3.0, m=GLOW, verts=10) for i in range(4)]
    if VAR == "rekord":
        ring = prism("marke", hexpoly(5.5), GLOW, 60.1, 0.08); tp = prism("taipei", hexpoly(5.0), GLOW_B, 50.9, 0.06)
        c, tg = cam((22, -40, 8), (0, 0, 10), 28)
        def fn(f, u):
            for i, o in enumerate(pulses): z = min(Hc, Hc * clamp(u * 1.1 - i * 0.04)); K(o, f, loc=(2.7, -0.6, z))
            p = ease(u); K(c, f, loc=lerpv((22, -40, 8), (24, -38, 62), p)); K(tg, f, loc=lerpv((0, 0, 10), (0, 0, 59), p))
        frames(fn)
    else:
        c, tg = cam((14, -18, 2), (2, 0, 6), 26)
        def fn(f, u):
            for i, o in enumerate(pulses):
                ph = (u * 1.2 + i * 0.25) % 1; K(o, f, loc=(2.7, -0.6, 1 + (Hc - 1) * ph))
            p = ease(u); K(tg, f, loc=lerpv((2, 0, 6), (1, 0, 40), p)); K(c, f, loc=lerpv((14, -18, 2), (18, -26, 4), p))
        frames(fn)

def s_mess():
    gl = glasmat("glas")
    if VAR == "gps":
        sky(18, 215, 0.32, 3.5); desert()
        tw = Tower("b", m_glas=gl, concrete=True, spire=False); Hc = 45; tw.grow(1, Hc, 32)
        L.box("schal", (6.0, 6.0, 1.4), loc=(0, 0, Hc + 0.5), m=M("schalung", (0.18, 0.18, 0.2), 0.5, 0.5))
        ants = []
        rings = []
        for i in range(3):
            a = WA[i] + 0.5; x, y = 2.4 * math.cos(a), 2.4 * math.sin(a)
            L.cyl(f"ant{i}", 0.05, 1.4, loc=(x, y, Hc + 1.9), m=STAHL, verts=8)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=(x, y, Hc + 2.65)); s_ = bpy.context.active_object; L.setmat(s_, WEISS)
            for k in range(3):
                bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.04, location=(x, y, Hc + 2.8)); r_ = bpy.context.active_object; L.setmat(r_, GLOW); rings.append((r_, k, x, y))
        c, tg = cam((9, -11, Hc + 4), (0, 0, Hc + 1.5), 30)
        def fn(f, u):
            for r_, k, x, y in rings:
                ph = (u * 2.5 + k / 3) % 1; K(r_, f, loc=(x, y, Hc + 2.8 + 5 * ph), s=(0.2 + 2.2 * ph, 0.2 + 2.2 * ph, 1))
            K(c, f, loc=lerpv((9, -11, Hc + 4), (8, -10, Hc + 3), u))
        frames(fn)
        for r_, k, x, y in rings:
            pass
        return
    sky(30, 120 if VAR == "waerme" else 215, 0.32, 3.5); desert(); city()
    tw = Tower("b", m_glas=gl, concrete=True, spire=False); Hc = 54; tw.grow(1, Hc, 40)
    if VAR == "waerme":
        hot = M("warm", (1, .4, .1), 0, 0.5, emit=ORANGE, estr=1.5, alpha=0.35)
        hz = L.box("heiss", (0.6, 12, Hc), loc=(-6.5, 0, Hc / 2), m=hot)
        top = L.box("mass", (6, 0.12, 0.12), loc=(0, -6, Hc), m=GLOW)
        c, tg = cam((40, -90, 25), (0, 0, 30), 30)
        def fn(f, u):
            s_ = 1 + 0.02 * math.sin(u * 2 * pi * 1.5)
            K(tw.root, f, s=(1, 1, s_)); K(top, f, loc=(0, -6, Hc * s_)); KV(alpha(hot), f, 0.15 + 0.25 * (0.5 + 0.5 * math.sin(u * 2 * pi * 1.5)))
            K(c, f, loc=lerpv((40, -90, 25), (36, -82, 30), u))
        frames(fn)
    else:
        line = [L.box(f"ml{i}", (0.15, 0.15, 1.6), loc=(0, 0, 1 + i * 2.6), m=GLOW) for i in range(int((Hc + 8) / 2.6))]
        c, tg = cam((45, -100, 20), (0, 0, 30), 30)
        def fn(f, u):
            K(tw.root, f, rot=(0, 0.02 * math.sin(u * 2 * pi * 1.5), 0)); K(c, f, loc=lerpv((45, -100, 20), (40, -92, 24), u))
        frames(fn)

def s_rekord():
    """Stahlträger-Diagramm: Träger-Höhen 1 BE = 10 m."""
    stage_dark(); lights_dark(t=(0, 0, 30), d=4.0)
    L.box("plattform", (70, 14, 0.6), loc=(0, 0, 0.3), m=STAHL_D)
    items = [("TAIPEI 101", 50.9, -24, BETON_D), ("CN TOWER", 55.3, -12, BETON_D), ("WARSCHAU", 64.6, 0, BETON_D)]
    if VAR == "taipei": items = items[:1]
    beams = []
    for nm, h, x, m in items:
        b = L.box(nm, (4, 4, h), loc=(x, 0, h / 2 + 0.6), m=M("traeger", (0.55, 0.56, 0.6), 0.6, 0.35)); beams.append((b, h, x))
        text3d(nm, (x, -3.0, 2.5), 2.6, WEISS)
    burj = L.box("burj", (4, 4, 1), loc=(14 if VAR != "taipei" else -12, 0, 0.6), m=M("burjstahl", (1, .45, .1), 0.8, 0.3, emit=ORANGE, estr=0.8)); burj.data.transform(Matrix.Translation((0, 0, 0.5)))
    text3d("BURJ", (burj.location.x, -3.0, 2.5), 2.6, GLOW)
    L.area("front", (0, -90, 40), 60, 400000, target=(0, 0, 30))
    if VAR == "taipei":
        c, tg = cam((-18, -80, 30), (-18, 0, 28), 30)
        def fn(f, u):
            for b, h, x in beams: K(b, f, loc=(x, 0, h / 2 + 0.6 + 60 * (1 - ease(u / 0.3))))
            K(burj, f, s=(1, 1, max(1e-3, 51.5 * ease((u - 0.35) / 0.55)))); K(c, f, loc=lerpv((-18, -80, 30), (-18, -74, 32), u))
        frames(fn)
    else:
        c, tg = cam((-2, -110, 34), (-2, 0, 33), 32)
        def fn(f, u):
            for b, h, x in beams:
                if x > -20: K(b, f, loc=(x, 0, h / 2 + 0.6 + 70 * (1 - ease((u - (0.0 if x < -5 else 0.15)) / 0.3))))
            K(burj, f, s=(1, 1, max(1e-3, 51.5 + (68.8 - 51.5) * ease((u - 0.4) / 0.5)))); K(c, f, loc=lerpv((-2, -110, 34), (0, -104, 38), u))
        frames(fn)

def s_spitze():
    v = VAR
    if v == "teaser":
        night_sky(0.01); tw = Tower("b", m_glas=glasmat("g"), spire=True, mast_drop=8.9); tw.grow(1, 100, spire_h=100)
        L.area("rim", (-10, 10, 90), 10, 30000, col=(1, .6, .3), target=(0, 0, 76)); L.area("rim2", (10, 12, 70), 8, 15000, col=(.5, .7, 1), target=(0, 0, 70))
        c, tg = cam((10, -22, 70), (0, 0, 74), 30)
        def fn(f, u): K(tw.mast, f, loc=(0, 0, 68.2 - 8.9 * (1 - ease(u)))); K(c, f, loc=lerpv((10, -22, 70), (9, -20, 72), u))
        frames(fn); return
    sky(2, 245, 0.3, 3.5); desert(); city()
    gl = glasmat("glas")
    if v == "aussen":
        tw = Tower("b", m_glas=gl, spire=True); tw.grow(1, 100)
        c, tg = cam((30, -40, 62), (0, 0, 68), 28)
        def fn(f, u):
            tw.grow(f, 100, spire_h=TOP_C + (76 - TOP_C) * ease(u / 0.85))
            K(c, f, loc=lerpv((30, -40, 62), (26, -36, 66), u))
        frames(fn)
    elif v == "mast":
        tw = Tower("b", m_glas=gl, spire=True); tw.grow(1, 100, spire_h=76); tw.mast.hide_render = True
        m2 = L.lathe("mast2", [(0, 0), (0.42, 0), (0.12, 14.3), (0.02, 14.6), (0, 14.6)], 16, STAHL); m2.location = (9, 0, 62)
        L.box("massm", (0.1, 0.1, 14.3), loc=(10.4, 0, 62 + 7.15), m=GLOW)
        c, tg = cam((30, -46, 66), (5, 0, 69), 28)
        def fn(f, u): K(m2, f, loc=(9, 0, 62 + 0.6 * math.sin(u * 3)), rot=(0, 0, u * 0.6)); K(c, f, loc=lerpv((30, -46, 66), (27, -42, 68), u))
        frames(fn)
    elif v in ("innen", "heben"):
        tw = Tower("b", m_glas=gl, spire=True, mast_drop=8.9); tw.grow(1, 100, spire_h=100)
        xr = M("xray", (0.6, 0.75, 1.0), 0, 0.2, emit=(0.4, 0.6, 1.0), estr=0.3, alpha=0.2)
        for ob, z0, h in tw.spire: L.setmat(ob, xr)
        if v == "innen":
            tw.mast.hide_render = True; tw.mast.keyframe_insert("hide_render", frame=1)
            segs = []
            for k in range(14):
                o = L.cyl(f"ms{k}", 0.4 - 0.022 * k, 1.0, loc=(0, 0, 59.3 + k * 1.0 + 0.5), m=STAHL, verts=12); o.scale = (1, 1, 1e-3); segs.append(o)
            c, tg = cam((12, -18, 66), (0, 0, 64), 30)
            def fn(f, u):
                for k, o in enumerate(segs):
                    q = clamp((u - k / 16) * 8); o.scale = (1, 1, max(q, 1e-3)); o.keyframe_insert("scale", frame=f)
                K(c, f, loc=lerpv((12, -18, 66), (11, -16, 67), u))
            frames(fn)
        else:
            L.setmat(tw.mast, M("mastglow", (0.7, 0.7, 0.72), 1.0, 0.25, emit=ORANGE, estr=1.2))
            c, tg = cam((34, -48, 64), (0, 0, 68), 30)
            def fn(f, u):
                st = [ease(clamp((u - a) / 0.22)) for a in (0.05, 0.37, 0.69)]
                K(tw.mast, f, loc=(0, 0, 68.2 - 8.9 + 8.9 * sum(st) / 3)); K(c, f, loc=lerpv((34, -48, 64), (31, -44, 68), u)); K(tg, f, loc=(0, 0, 68 + 5 * u))
            frames(fn)

def s_fassade():
    sky(12 if VAR == "sonne" else 25, 230, 0.35, 3.5); desert()
    wall = L.box("kern", (16, 1.0, 12), loc=(0, 0.6, 6), m=BETON)
    gm = glasmat("pan")
    pans = []
    for r in range(8):
        for col in range(10):
            o = L.box(f"p{r}{col}", (1.5, 0.08, 1.45), loc=(-7.2 + col * 1.6, 0, 0.8 + r * 1.5), m=gm); o.scale = (1, 1, 1e-3); pans.append((o, r, col))
    if VAR == "montage":
        for i in range(2): figur((-3 + 4 * i, -1.2, 9.5))
        L.box("buehne", (6, 1.2, 0.1), loc=(-1, -1.2, 9.45), m=STAHL_D)
        c, tg = cam((10, -16, 7), (0, 0, 6), 32)
        def fn(f, u):
            for o, r, col in pans:
                q = clamp((u * 1.2 - (r * 10 + col) / 80) * 10); o.scale = (1, 1, max(q, 1e-3)); o.keyframe_insert("scale", frame=f)
            K(c, f, loc=lerpv((10, -16, 7), (9, -14, 8), u))
        frames(fn)
    else:
        for o, r, col in pans: o.scale = (1, 1, 1)
        rays = []
        for i in range(8):
            a = L.cyl(f"rin{i}", 0.06, 10, m=M("strahl", (1, .9, .6), 0, 0.5, emit=(1, 0.8, 0.4), estr=8), verts=6); rays.append(a)
        c, tg = cam((14, -18, 6), (0, 0, 6), 32)
        def fn(f, u):
            for i, a in enumerate(rays):
                x = -6 + i * 1.7; p = clamp(u * 1.5 - i * 0.05)
                K(a, f, loc=(x - 3, -5 + 5 * p, 9 - 3 * p), rot=(pi / 2 - 0.5, 0, 0.3))
            K(c, f, loc=lerpv((14, -18, 6), (12, -16, 6.5), u))
        frames(fn)

def s_aufzug():
    stage_dark(); lights_dark(t=(0, 0, 40), d=5.0)
    tw = Tower("b", m_glas=M("x", (0.6, 0.75, 1.0), 0, 0.2, emit=(0.4, 0.6, 1.0), estr=0.25, alpha=0.1), spire=True); tw.grow(1, 100, spire_h=100)
    L.box("schacht", (0.5, 0.5, 58), loc=(0, 0, 29), m=M("schacht", (0.1, 0.1, 0.12), 0.5, 0.4, alpha=0.5))
    cab = L.box("kabine", (0.8, 0.8, 1.0), loc=(0, 0, 1), m=GLOW)
    c, tg = cam((40, -70, 10), (0, 0, 20), 30)
    def fn(f, u):
        p = ease(u); K(cab, f, loc=(0, 0, 1 + 49 * p)); K(tg, f, loc=(0, 0, 4 + 49 * p)); K(c, f, loc=(40, -70, 8 + 45 * p))
    frames(fn)

def s_sonne():
    sky(-0.5, 250, 0.6, 3.0); desert(); city()
    tw = Tower("b", m_glas=glasmat("glas")); tw.grow(1, 100, spire_h=100)
    c, tg = cam((55, -110, 6), (0, 0, 40), 28)
    def fn(f, u):
        el = lerp(-0.4, -2.6, ease(u)); sun_at(f, el, strength=0.6 - 0.35 * u, sun=3.0); K(c, f, loc=lerpv((55, -110, 6), (50, -100, 10), u))
    frames(fn)

def s_wasser():
    stage_dark(); lights_dark(t=(0, 0, 2), d=1.0)
    pipe = L.box("rohr", (12, 0.3, 0.3), loc=(-2, 0, 4), m=STAHL)
    L.box("fall", (0.3, 0.3, 3.2), loc=(4, 0, 2.4), m=STAHL)
    tank = L.cyl("tank", 1.6, 3.0, loc=(4, 2.5, 1.5), m=M("tankglas", (0.8, 0.9, 1), 0, 0.05, alpha=0.2), verts=32)
    water = L.cyl("wasser", 1.55, 1, loc=(4, 2.5, 0), m=M("wasser", (0.2, 0.5, 0.9), 0, 0.05, emit=(0.1, 0.4, 0.9), estr=0.8, alpha=0.7), verts=32)
    water.data.transform(Matrix.Translation((0, 0, 0.5)))
    rasen = L.box("rasen", (8, 6, 0.1), loc=(-4, 4, 0.05), m=M("rasen", (0.08, 0.25, 0.05), 0, 0.8))
    drops = []
    for i in range(24):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(0, 0, 0), segments=12, ring_count=6); o = bpy.context.active_object; L.setmat(o, M("tr", (0.3, 0.6, 1), 0, 0.05, emit=(0.2, 0.5, 1), estr=2)); drops.append(o)
    c, tg = cam((6, -12, 6), (0, 1, 2), 32)
    def fn(f, u):
        for i, o in enumerate(drops):
            ph = (u * 2 + i / 24) % 1
            pos = (-8 + 12 * ph / 0.6, 0, 4.25) if ph < 0.6 else (4, 0.6 + 1.9 * (ph - 0.6) / 0.4, 4.2 - 3 * (ph - 0.6) / 0.4)
            K(o, f, loc=pos)
        K(water, f, s=(1, 1, max(0.05, 2.4 * ease(u)))); K(c, f, loc=lerpv((6, -12, 6), (5, -11, 5), u))
    frames(fn)

def s_bg():
    if VAR == "dunkel":
        sky(1.5, 245, 0.3, 3.5); desert(); city(); tw = Tower("b", m_glas=glasmat("g")); tw.grow(1, 100, spire_h=100); cam((30, -90, 6), (0, 0, 40), 28)
    else:
        sky(25, 210, 0.35, 3.5); desert(); tw = Tower("b", m_glas=glasmat("g")); tw.grow(1, 100, spire_h=100); cam((30, -90, 6), (0, 0, 40), 28)

def s_thumb():
    if VAR == "a":   # Dämmerung, Turm im Gegenlicht
        sky(-0.6, 250, 0.7, 3.0); desert(); city()
        tw = Tower("b", m_glas=glasmat("g")); tw.grow(1, 100, spire_h=100)
        cam((30, -105, 2), (0, 0, 42), 30)
    elif VAR == "b":  # Baustelle nachts mit Kränen
        night_sky(); city(night=True); desert(); gl = glasmat("g", night=True)
        tw = Tower("b", m_glas=gl, concrete=True, spire=False); tw.grow(1, 44, 30)
        for i in range(4):
            a = i * pi / 2; L.point(f"fl{i}", (5 * math.cos(a), 5 * math.sin(a), 47), 1800, col=(1, .7, .35), r=1.5)
        for i, w in enumerate(WA):
            r, top = crane(f"kr{i}", (3.6 * math.cos(w + 0.35), 3.6 * math.sin(w + 0.35), 44), 2.6, 6, w + 0.8)
        cam((14, -26, 40), (0, 0, 44), 32)
    else:  # Fundament: Pfähle unter dem Turm
        stage_dark(); lights_dark(t=(0, 0, -2), d=1.8)
        lay = ground_layers()
        for m_ in (SAND, FELS, KONGL): alpha(m_).default_value = 0.2
        tw = Tower("t", m_glas=glasmat("g2"), scale=0.1); tw.grow(1, 100, spire_h=100)
        rng = random.Random(2)
        for i in range(60):
            w = WA[i % 3]; d = rng.uniform(0.2, 1.0); off = rng.uniform(-0.25, 0.25)
            L.cyl(f"p{i}", 0.08, 4.3, loc=(d * math.cos(w) - off * math.sin(w), d * math.sin(w) + off * math.cos(w), -2.15), m=GLOW, verts=10)
        cam((9, -13, 0.5), (0, 0, 0.3), 30)

S = {k[2:]: v for k, v in globals().items() if k.startswith("s_") and callable(v)}
S[SCN]()
for ob in list(bpy.data.objects):
    for a in [getattr(ob, "animation_data", None)]:
        if a and a.action:
            try:
                for fc in a.action.fcurves:
                    for k in fc.keyframe_points: k.interpolation = "LINEAR"
            except Exception: pass
sc.frame_start, sc.frame_end = 1, N
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if SCN == "thumb" or STILL else (960, 540)
if STILL: sc.cycles.samples = 48
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.06
if not STILL: sc.cycles.samples = int(os.environ.get("MW_SAMPLES", "6"))
sc.cycles.max_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.transparent_max_bounces = 8
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.blur_glossy = 1.0
try: sc.cycles.denoising_prefilter = "FAST"
except Exception: pass
os.makedirs(OUT, exist_ok=True)
sc.render.filepath = OUT + "/f_"
if len(sys.argv) > 6:
    f = int(sys.argv[6]); sc.frame_set(f); sc.render.filepath = OUT + f"/test_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    if os.environ.get("MW_RANGE"):
        a_, b_ = os.environ["MW_RANGE"].split("-"); sc.frame_start, sc.frame_end = int(a_), int(b_)
    bpy.ops.render.render(animation=True)
