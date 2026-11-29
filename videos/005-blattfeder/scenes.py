"""Meisterwerk 005 – alle 3D-Szenen (Blattfeder). Aufruf: python3 scenes.py <szene> <variante> <outdir> <frames> [still]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import lib3d as L
SCN, VAR, OUT, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
STILL = len(sys.argv) > 5 and sys.argv[5] == "still"
sc = L.reset()
rnd = random.Random(4)
pi = math.pi

# ---------- Materialien ----------
ALU = L.mat("alu", (0.80, 0.80, 0.82), 1.0, 0.26, bump=0.03)
ALU_ROH = L.mat("alu_roh", (0.62, 0.62, 0.63), 0.9, 0.55, bump=0.25)
STAHL = L.mat("stahl", (0.56, 0.57, 0.6), 1.0, 0.2)
STAHL_D = L.mat("stahl_d", (0.18, 0.18, 0.2), 1.0, 0.35)
GUSS = L.mat("guss", (0.12, 0.12, 0.13), 0.7, 0.7, bump=0.4)
GLAS = L.mat("glas", (0.75, 0.85, 1.0), 0.0, 0.05, alpha=0.12)
ORANGE = (1.0, 0.16, 0.01)
def glowmat(name, base=(0.8, 0.8, 0.82), metal=1.0, rough=0.3, col=ORANGE):
    return L.mat(name, base, metal, rough, emit=col, estr=0.0)
def estr(m): return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def ecol(m): return m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
def bcol(m): return m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
def alpha(m): return m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]

# ---------- Bühne ----------
def dark_stage(floor=True, key=1.0, warm=False):
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.008, 0.008, 0.01, 1)
    if floor:
        L.box("boden", (300, 300, 0.2), loc=(0, 0, -0.1), m=L.mat("boden_d", (0.02, 0.02, 0.022), 0.6, 0.25))
def light_stage():
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.6, 0.62, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    # Hohlkehle
    bm = bmesh.new(); pts = []
    for i in range(13):
        a = i / 12 * pi / 2; pts.append((0, 40 - 12 * math.sin(a) if False else 30 + 12 * (1 - math.cos(a)) * 0 + 0, 0))
    me = bpy.data.meshes.new("cyc")
    prof = [(0, -80, 0), (0, 25, 0)] + [(0, 25 + 12 * math.sin(i / 12 * pi / 2), 12 - 12 * math.cos(i / 12 * pi / 2)) for i in range(1, 13)] + [(0, 37, 70)]
    vs = []
    for x in (-150, 150):
        vs.append([bm.verts.new((x, y, z)) for _, y, z in prof])
    for j in range(len(prof) - 1):
        bm.faces.new((vs[0][j], vs[1][j], vs[1][j + 1], vs[0][j + 1]))
    bm.to_mesh(me); bm.free(); ob = L.link(bpy.data.objects.new("cyc", me))
    L.setmat(ob, L.mat("cycm", (0.62, 0.61, 0.6), 0, 0.8)); L.smooth(ob)
def lights_dark(t=(0, 0, 3), k=1.0, rimcol=(1, .8, .6)):
    L.area("key", (14, -12, 16), 10, 2200 * k, target=t)
    L.area("rim", (-16, 12, 12), 6, 2600 * k, col=rimcol, target=t)
    L.area("rim2", (16, 14, 8), 5, 1500 * k, col=(.6, .75, 1), target=t)
def lights_light(t=(0, 0, 3), k=1.0):
    L.area("key", (12, -14, 18), 16, 3000 * k, target=t)
    L.area("fill", (-16, -10, 8), 14, 900 * k, target=t)
    L.area("rim", (-6, 16, 14), 8, 1500 * k, col=(1, .9, .8), target=t)
def cam(loc, tgt, lens=50, dof=None):
    c, tg = L.camera(loc, tgt, lens)
    if dof:
        c.data.dof.use_dof = True; c.data.dof.focus_object = tg; c.data.dof.aperture_fstop = dof
    return c, tg
def K(ob, f, loc=None, rot=None, s=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if s is not None: ob.scale = (s, s, s) if isinstance(s, (int, float)) else s; ob.keyframe_insert("scale", frame=f)
def KV(sock, f, v): sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def lerpv(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(a, b))
def frames(fn):
    for f in range(1, N + 1):
        fn(f, (f - 1) / max(N - 1, 1))
def all_linear():
    for ob in list(bpy.data.objects) + list(bpy.data.materials):
        ad = getattr(ob, "animation_data", None) or (ob.node_tree.animation_data if hasattr(ob, "node_tree") and ob.node_tree else None)
        for a in [getattr(ob, "animation_data", None), ob.node_tree.animation_data if hasattr(ob, "node_tree") and ob.node_tree else None]:
            if a and a.action:
                try:
                    for fc in a.action.fcurves:
                        for k in fc.keyframe_points: k.interpolation = "LINEAR"
                except Exception:
                    try:
                        for lay in a.action.layers:
                            for st in lay.strips:
                                for cb in st.channelbags:
                                    for fc in cb.fcurves:
                                        for k in fc.keyframe_points: k.interpolation = "LINEAR"
                    except Exception: pass

# ---------- Bauteile: Blattfeder (1 BE = 10 cm) ----------
FSTAHL = L.mat("federstahl", (0.30, 0.31, 0.33), 1.0, 0.38, bump=0.06)
LACK = L.mat("lack", (0.04, 0.04, 0.045), 0.3, 0.28)
def glowsteel(name="gluehstahl", base=(0.25, 0.24, 0.24)):
    """Stahl, der glühen kann: Emission per estr() animierbar; Glut mit Zunder-Flecken (Noise)"""
    m = L.mat(name, base, 0.9, 0.45, emit=(1.0, 0.28, 0.04), estr=0.0, bump=0.05)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (0.24, 0.03, 0.004, 1)
    cr.color_ramp.elements[1].position = 0.7; cr.color_ramp.elements[1].color = (0.42, 0.16, 0.03, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Emission Color"])
    return m
def camber_c(Lg, c):
    """Mittellinie: Bogen mit Enden oben (Feder ohne Last). s in [0,1] -> (x, z, theta)"""
    def f(s):
        x = (s - 0.5) * Lg; z = c * (2 * x / Lg) ** 2; dz = c * 8 * x / Lg ** 2
        return x, z, math.atan(dz)
    return f
def t_par(tc, te, clamp=0.12):
    """Parabel-Dicke: Mitte tc (Einspannbereich), nach außen ~sqrt(Abstand vom Ende), min te"""
    def f(s):
        d = abs(s - 0.5) * 2
        if d < clamp: return tc
        u = (1 - d) / (1 - clamp)
        return max(te, tc * math.sqrt(max(u, 0)))
    return f
def t_const(t): return lambda s: t
def _strip_verts(n, w, tfun, cfun):
    vs = []
    for i in range(n + 1):
        s = i / n; r = cfun(s); t = tfun(s)
        if len(r) == 2:
            x, z = r; e = 1e-4; a_ = cfun(max(0, s - e)); b_ = cfun(min(1, s + e)); th = math.atan2(b_[1] - a_[1], b_[0] - a_[0])
        else: x, z, th = r
        nx, nz = -math.sin(th), math.cos(th)
        for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append((x + nx * a * t / 2, b * w / 2, z + nz * a * t / 2))
    return vs
def strip(name, w, tfun, cfun, m=None, n=120):
    vs = _strip_verts(n, w, tfun, cfun); fs = []
    for i in range(n):
        o, p = i * 4, (i + 1) * 4
        for k in range(4):
            fs.append((o + k, o + (k + 1) % 4, p + (k + 1) % 4, p + k))
    fs.append((0, 3, 2, 1)); fs.append((n * 4, n * 4 + 1, n * 4 + 2, n * 4 + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    ob = L.link(bpy.data.objects.new(name, me))
    for p in me.polygons: p.use_smooth = False
    if m: L.setmat(ob, m)
    ob["_n"] = n; ob["_w"] = w
    return ob
def strip_key(ob, kname, tfun, cfun):
    if not ob.data.shape_keys: ob.shape_key_add(name="Basis")
    k = ob.shape_key_add(name=kname, from_mix=False)
    for i, v in enumerate(_strip_verts(ob["_n"], ob["_w"], tfun, cfun)): k.data[i].co = v
    return k
def KK(key, f, v): key.value = v; key.keyframe_insert("value", frame=f)
def eye(name, r, w, t, m, ang=2 * pi * 0.92):
    """Federauge: Ring mit Rechteckquerschnitt um die Y-Achse"""
    prof = [(r, -w / 2), (r + t, -w / 2), (r + t, w / 2), (r, w / 2), (r, -w / 2)]
    bm = bmesh.new(); vs = [bm.verts.new((a, 0, b)) for a, b in prof]
    for a, b in zip(vs, vs[1:]): bm.edges.new((a, b))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=ang, steps=48)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = L.link(bpy.data.objects.new(name, me))
    ob.rotation_euler = (pi / 2, 0, 0); L.setmat(ob, m); return ob
def feder(name="feder", Lg=15.0, w=0.9, tc=0.26, te=0.1, c=1.1, m=None, eyes=True, leaves=3, par=True, gap=0.05, load_c=None, bolt=True):
    """Parabelfeder (par=True, wenige Blätter mit Luft) oder Trapezfeder (par=False, viele gestufte Blätter).
    Gibt (root, [blätter], [shape keys 'last']) zurück. Root-Empty in der Federmitte (Unterseite unterstes Blatt)."""
    m = m or FSTAHL; root = L.empty(name)
    obs, keys = [], []; z0 = 0.0
    for i in range(leaves):
        if par:
            Li = Lg if i == 0 else Lg * (0.92 - 0.06 * i); tf = t_par(tc, te); ci = c * (Li / Lg) ** 2 * (1 - 0.02 * i)
        else:
            Li = Lg * (1 - i / (leaves + 0.6)); tf = t_const(tc * 0.55); ci = c * (Li / Lg) ** 2
        zi = -i * (tc + gap) if par else -i * (tc * 0.55 + 0.005)
        ob = strip(f"{name}_b{i}", w, tf, (lambda Li=Li, ci=ci, zi=zi: (lambda s: (camber_c(Li, ci)(s)[0], camber_c(Li, ci)(s)[1] + zi, camber_c(Li, ci)(s)[2])))(), m)
        ob.parent = root; obs.append(ob)
        if load_c is not None:
            lc = load_c * (Li / Lg) ** 2
            keys.append(strip_key(ob, "last", tf, (lambda Li=Li, lc=lc, zi=zi: (lambda s: (camber_c(Li, lc)(s)[0], camber_c(Li, lc)(s)[1] + zi, camber_c(Li, lc)(s)[2])))()))
        if eyes and i == 0:
            for sg in (-1, 1):
                r = 0.42; e = eye(f"{name}_auge{sg}", r, w, te + 0.04, m); e.parent = root
                e.location = (sg * (Lg / 2 + 0.05), 0, c + r + te / 2)
                e["_side"] = sg
                obs.append(e)
    if bolt:
        hb = L.cyl(f"{name}_bolzen", 0.12, leaves * (tc + gap) + 0.5, loc=(0, 0, -(leaves - 1) * (tc + gap) / 2), m=STAHL); hb.parent = root
        for sg in (-1, 1):
            cl = L.box(f"{name}_klammer{sg}", (0.25, w + 0.16, leaves * (tc + gap) + 0.15), loc=(sg * Lg * 0.28, 0, -(leaves - 1) * (tc + gap) / 2 + c * 0.31 ** 2 * 0), m=STAHL_D); cl.parent = root
            cl["_klammer"] = sg; obs.append(cl)
        obs.append(hb)
    return root, obs, keys
def eyes_follow(obs, keyval_fn, c0, c1, Lg):
    """Augen mit der Durchbiegung mitführen: Endhöhe = c(t)"""
    pass
def figur(loc=(0, 0, 0), h=17.5, m=None):
    """Maßstab-Figur, grau (1 BE = 10 cm -> 1,75 m)"""
    m = m or L.mat("figur", (0.5, 0.5, 0.52), 0, 0.7); s = h / 17.5
    parts = [L.cyl("f_bein1", 0.75 * s, 8.5 * s, loc=(loc[0] - 0.8 * s, loc[1], loc[2] + 4.25 * s), m=m),
             L.cyl("f_bein2", 0.75 * s, 8.5 * s, loc=(loc[0] + 0.8 * s, loc[1], loc[2] + 4.25 * s), m=m),
             L.box("f_rumpf", (3.6 * s, 2.0 * s, 6.0 * s), loc=(loc[0], loc[1], loc[2] + 11.5 * s), m=m),
             L.cyl("f_arm1", 0.55 * s, 6.0 * s, loc=(loc[0] - 2.3 * s, loc[1], loc[2] + 11.2 * s), m=m),
             L.cyl("f_arm2", 0.55 * s, 6.0 * s, loc=(loc[0] + 2.3 * s, loc[1], loc[2] + 11.2 * s), m=m)]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.3 * s, location=(loc[0], loc[1], loc[2] + 16.1 * s)); hd = bpy.context.active_object; L.setmat(hd, m)
    for p in parts: L.smooth(p)
    return parts + [hd]
def road(length=400, m=None):
    m = m or L.mat("asphalt", (0.035, 0.035, 0.038), 0, 0.85, bump=0.5)
    return L.box("strasse", (length, 60, 0.2), loc=(0, 0, -0.1), m=m)
def wheel(name, r=5.2, wd=3.2, loc=(0, 0, 0)):
    t = L.cyl(name, r, wd, loc=loc, rot=(pi / 2, 0, 0), m=L.mat("reifen", (0.02, 0.02, 0.022), 0, 0.8, bump=0.6), verts=48)
    rim = L.cyl(name + "_felge", r * 0.55, wd + 0.06, loc=loc, rot=(pi / 2, 0, 0), m=L.mat("felge", (0.22, 0.22, 0.24), 0.9, 0.45), verts=32)
    rim.parent = t; rim.location = (0, 0, 0); rim.rotation_euler = (0, 0, 0)
    for k in range(6):
        a = k / 6 * 2 * pi; b = L.cyl(name + f"_bz{k}", 0.25, 0.3, loc=(r * 0.35 * math.cos(a), r * 0.35 * math.sin(a), (wd + 0.1) / 2), m=STAHL_D, verts=12); b.parent = t
    return t

# ======================= SZENEN =======================
def hot(m, f, v): KV(estr(m), f, v)
def s_glut():
    """Hook/Finale: glühende Stahlplatte auf dem Rollgang (finale: fertige Feder an derselben Stelle)"""
    dark_stage()
    rg = L.mat("rolle", (0.2, 0.2, 0.22), 1, 0.35)
    rolls = [L.cyl(f"rolle{i}", 0.6, 4.0, loc=(i * 2.4 - 14.4, 0, -0.6), rot=(pi / 2, 0, 0), m=rg) for i in range(13)]
    L.box("tisch", (34, 3.0, 0.8), loc=(0, 3.2, -1.2), m=STAHL_D); L.box("tisch2", (34, 3.0, 0.8), loc=(0, -3.2, -1.2), m=STAHL_D)
    lights_dark(t=(0, 0, 0), k=0.5)
    if VAR == "finale":
        root, obs, keys = feder("ende", Lg=15, c=1.0, m=LACK, leaves=3); root.location = (0, 0, 0.35)
        L.area("rimf", (-10, 10, 8), 6, 2600, col=(1, .55, .25), target=(0, 0, 0.5))
        c, tg = cam((-16, -12, 5), (0, 0, 0.4), 40, dof=2.4)
        def fn(f, u):
            K(root, f, rot=(0, 0, 0.12 * u)); K(c, f, loc=lerpv((-16, -12, 5), (-9, -13, 3.2), ease(u)))
    else:
        m = glowsteel(); bar = L.box("platte", (16, 0.9, 0.3), loc=(0, 0, 0.15), m=m)
        hotl = L.point("glutlicht", (0, 0, 2.5), 3500, col=(1, .35, .08), r=3)
        c, tg = cam((-18, -9, 3.2), (0, 0, 0.2), 38, dof=2.0)
        def fn(f, u):
            KV(estr(m), f, 2.2 - 0.4 * u); K(bar, f, loc=(lerp(4, -3, u), 0, 0.15))
            for i, r in enumerate(rolls): K(r, f, rot=(pi / 2, -u * 4, 0))
            K(hotl, f, loc=(lerp(4, -3, u), 0, 2.5)); K(c, f, loc=lerpv((-18, -9, 3.2), (-10, -10, 2.2), ease(u)))
    frames(fn)

def build_truck(spring_load=True):
    """Vierachs-Kipper (1 BE = 10 cm), Front in +x. Gibt dict mit Achsen/Federn zurück."""
    paint = L.mat("lack_lkw", (0.42, 0.16, 0.02), 0.3, 0.35)
    dark = L.mat("dunkel", (0.04, 0.04, 0.045), 0.5, 0.5); glas = L.mat("scheibe", (0.02, 0.025, 0.03), 0.0, 0.08)
    grp = L.empty("lkw")
    for y in (-4.6, 4.6): L.box(f"rahmen{y}", (90, 1.0, 2.6), loc=(-2, y, 12.3), m=dark).parent = grp
    cab = L.box("kabine", (16, 24, 22), loc=(41, 0, 26), m=paint); cab.parent = grp
    L.box("frontscheibe", (0.3, 21, 8), loc=(49.1, 0, 31), m=glas).parent = grp
    L.box("seitenfenster", (8, 24.2, 6), loc=(42, 0, 31), m=glas).parent = grp
    L.box("grill", (0.4, 18, 7), loc=(49.1, 0, 19.5), m=dark).parent = grp
    L.box("stoss", (2, 25, 3), loc=(49.5, 0, 12), m=dark).parent = grp
    body = L.box("mulde", (52, 25, 13), loc=(5, 0, 21.5), m=paint); body.parent = grp
    L.box("mulde_rand", (52.4, 25.4, 1.2), loc=(5, 0, 28.4), m=dark).parent = grp
    L.box("tank", (8, 4, 5), loc=(26, -9, 10), m=STAHL).parent = grp
    axles = []
    for i, x in enumerate((36.0, 21.0, -14.0, -27.0)):
        ax = L.empty(f"achse{i}", (x, 0, 5.2)); ax.parent = grp
        L.cyl(f"achskoerper{i}", 0.9, 22, loc=(0, 0, 0), rot=(pi / 2, 0, 0), m=dark).parent = ax
        for y in (-11.2, 11.2):
            wl = wheel(f"rad{i}{y}", 5.2, 3.2, loc=(0, y, 0)); wl.parent = ax; wl.location = (0, y, 0)
        sp = []
        for y in (-4.6, 4.6):
            root, obs, keys = feder(f"f{i}{y}", Lg=15.5, w=0.85, tc=0.32, te=0.13, c=1.6, leaves=3, load_c=-0.4, m=dark)
            root.parent = ax; root.location = (0, y, 1.6)
            sp.append((root, obs, keys))
            for sg in (-1, 1): L.box(f"lasche{i}{y}{sg}", (0.8, 0.9, 2.6), loc=(x + sg * 7.85, y, 10.0), m=dark).parent = grp
        axles.append((ax, sp, x))
    return grp, axles
def s_truck():
    v = VAR
    dark_stage(floor=False)
    rd = road(); stripes = []
    sm = L.mat("markierung", (0.8, 0.8, 0.78), 0, 0.6)
    for k in range(16): stripes.append(L.box(f"strich{k}", (12, 0.8, 0.05), loc=(-200 + k * 25, -16, 0.03), m=sm))
    bump = L.cyl("welle", 6.0, 40, loc=(200, 0, -3.6), rot=(pi / 2, 0, 0), m=L.mat("asph2", (0.04, 0.04, 0.042), 0, 0.85, bump=0.5), verts=64)
    grp, axles = build_truck()
    fig = figur(loc=(30, -26, 0)) if v == "rahmen" else []
    if v == "feder":   # Cutaway: Räder auf der Kameraseite ausblenden, damit die Feder sichtbar ist
        for ob_ in bpy.data.objects:
            if ob_.name.startswith("rad") and "-11.2" in ob_.name.split("_")[0]:
                for o2 in [ob_] + list(ob_.children_recursive): o2.hide_render = True
    L.area("key", (60, -80, 70), 40, 9000, target=(10, 0, 10))
    L.area("rim", (-60, 60, 40), 30, 7000, col=(1, .75, .5), target=(10, 0, 10))
    L.area("low", (40, -30, 4), 10, 2500, col=(.6, .75, 1), target=(36, 0, 6))
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.013, 0.016, 1)
    camd = {"bump": ((70, -62, 5), (52, -58, 4), (22, 0, 9), 28),
            "feder": ((46, -24, 5.5), (42, -22, 6.0), (36, -4.6, 7.0), 40),
            "rahmen": ((40, -22, 6.5), (60, -110, 18), (36, 0, 8), 40),
            "achse": ((80, -40, 4), (74, -48, 6), (28, 0, 7), 38),
            "fahrt": ((-30, -80, 8), (-10, -85, 9), (15, 0, 10), 35),
            "finale": ((50, -60, 8), (110, -150, 30), (10, 0, 12), 32)}[v]
    c, tg = cam(camd[0], camd[2], camd[3], dof=6 if v == "feder" else None)
    nb = {"bump": 1, "feder": 2, "rahmen": 0, "achse": 1, "fahrt": 1, "finale": 1}[v]
    speed = {"bump": 32.0, "feder": 26.0, "achse": 30.0, "fahrt": 34.0, "finale": 30.0, "rahmen": 0.0}[v]
    if v == "feder": speed = 0
    def h(dx):  # Höhe der Bodenwelle unter einem Rad bei Abstand dx (BE)
        if abs(dx) > 9: return 0.0
        return 2.4 * (0.5 + 0.5 * math.cos(pi * dx / 9))
    T = N / 12.0
    def fn(f, u):
        tt = u * T
        bx = 70 - speed * tt if speed else 1e9
        for k, s_ in enumerate(stripes): K(s_, f, loc=((-200 + k * 25 - speed * tt) % 400 - 200, -16, 0.03))
        K(bump, f, loc=(bx, 0, -3.6))
        for i, (ax, sp, x) in enumerate(axles):
            if v == "feder":   # Feder federt rhythmisch ein (Schlaglöcher)
                dz = 1.5 * max(0, math.sin(2 * pi * tt / 2.2)) ** 2 * (1 if i < 2 else 0.4)
            else:
                dz = h(bx - x)
            K(ax, f, loc=(x, 0, 5.2 + dz * (1 if i < 2 else 0.85)))
            for rt, obs, keys in sp:
                for kk in keys: KK(kk, f, min(1.0, dz / 2.0))
                for o in obs:
                    if "_side" in o.keys():
                        o.location.z = 1.6 + 0.42 + 0.13 / 2 - dz; o.keyframe_insert("location", frame=f)
            for ch in ax.children:
                if ch.name.startswith("rad") and "_" not in ch.name: K(ch, f, rot=(pi / 2, speed * tt / 5.2, 0))
        bod = sum(h(bx - x) for _, _, x in axles[:2]) * 0.15
        K(grp, f, loc=(0, 0, bod * 0.4))
        K(c, f, loc=lerpv(camd[0], camd[1], ease(u)))
    frames(fn)

def s_bruch():
    """h4: Blatt biegt sich immer wieder, Riss wächst, bricht (a) | 311: spröder Stahl fällt und zerspringt (glas)"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.8)
    if VAR == "glas":
        m = L.mat("haertestahl", (0.3, 0.32, 0.36), 1, 0.25); L.area("glaskey", (6, -10, 8), 6, 1800, target=(0, 0, 0.5))
        pcs = []
        cuts = [0, 0.37, 0.58, 1.0]
        for j in range(3):
            a, b = cuts[j], cuts[j + 1]; Lg = 12
            ob = strip(f"stueck{j}", 0.9, t_const(0.25), (lambda a=a, b=b: (lambda s: ((a + (b - a) * s - 0.5) * Lg, 0)))(), m, n=20)
            pcs.append(ob)
        c, tg = cam((10, -16, 5), (0, 0, 1.2), 40, dof=3)
        imp = 0.42
        rng = random.Random(3)
        vel = [((-3, -1.5, 3.5), (0.5, 1.2, -2)), ((0.6, 1.4, 4.5), (-1.5, 0.4, 2.5)), ((3.5, -0.8, 3.0), (0.8, -1.4, 1.5))]
        def fn(f, u):
            tt = u * N / 12; ti = imp * N / 12
            for j, ob in enumerate(pcs):
                if tt < ti:
                    z = 9 - 0.5 * 9.81 * 4 * (tt) ** 2 * (9 / (0.5 * 9.81 * 4 * ti ** 2)) / 9 * 9
                    z = 9 * (1 - (tt / ti) ** 2) + 0.13
                    K(ob, f, loc=(0, 0, z), rot=(0.05, 0.12, 0))
                else:
                    d = tt - ti; v_, w_ = vel[j]
                    x = v_[0] * d; y = v_[1] * d; z = max(0.13, 0.13 + v_[2] * d - 4.9 * 2 * d * d)
                    K(ob, f, loc=(x, y, z), rot=(0.05 + w_[0] * d, 0.12 + w_[1] * d, w_[2] * d))
            K(c, f, loc=lerpv((10, -16, 5), (8, -14, 3.5), ease(u)))
        frames(fn); return
    m = FSTAHL; Lg = 14
    left = strip("links", 0.9, t_const(0.25), lambda s: ((s - 1) * Lg / 2, 0), m, n=40)
    right = strip("rechts", 0.9, t_const(0.25), lambda s: (s * Lg / 2, 0), m, n=40)
    kl = strip_key(left, "b", t_const(0.25), lambda s: ((s - 1) * Lg / 2, -1.0 * (s - 1) ** 2 * 1.6 + 0 * s, 0))
    kr = strip_key(right, "b", t_const(0.25), lambda s: (s * Lg / 2, -1.0 * s ** 2 * 1.6, 0))
    for o in (left, right): o.location = (0, 0, 2)
    crack = L.box("riss", (0.06, 0.92, 0.25), loc=(0, 0, 2.125), m=L.mat("rissm", (0, 0, 0), emit=(1, .3, .05), estr=0))
    for x in (-6.5, 6.5): L.cyl(f"auflage{x}", 0.35, 2, loc=(x, 0, 1.3), rot=(pi / 2, 0, 0), m=STAHL_D)
    ram = L.box("stempel", (1.2, 1.4, 6), loc=(0, 0, 5.4), m=STAHL)
    c, tg = cam((2.6, -6.5, 3.2), (0, 0, 2.0), 45, dof=2.5)
    brk = 0.72
    def fn(f, u):
        tt = u * N / 12
        cyc = max(0, math.sin(2 * pi * tt / 0.9)) if u < brk else 0
        KK(kl, f, cyc if u < brk else 0); KK(kr, f, cyc if u < brk else 0)
        K(ram, f, loc=(0, 0, 5.4 + 0.25 - 1.6 * cyc * 0.0 + (2.4 - 1.0 * cyc) - 2.4))
        g = min(1, u / brk)
        K(crack, f, s=(1, 1.02, max(0.001, g ** 1.6)))
        KV(estr(crack.data.materials[0]), f, 1.0 * g)
        if u >= brk:
            d = (u - brk) * N / 12
            K(left, f, loc=(-0.3 - 1.0 * d, 0, 2 - 4.9 * d * d), rot=(0, -0.6 * d, 0)); K(right, f, loc=(0.3 + 1.0 * d, 0, 2 - 4.9 * d * d), rot=(0, 0.6 * d, 0))
        else:
            K(left, f, loc=(0, 0, 2), rot=(0, 0, 0)); K(right, f, loc=(0, 0, 2), rot=(0, 0, 0))
        K(c, f, loc=lerpv((2.6, -6.5, 3.2), (1.8, -5.2, 2.8), ease(u)))
    frames(fn)

def s_krumm():
    """teaser: gebogene Feder dreht sich im Gegenlicht | matt: gestrahlte Feder (matte, gehämmerte Oberfläche) im Streiflicht"""
    mm = FSTAHL
    if VAR == "matt":
        mm = surfmat("gestrahlt"); mm.node_tree.nodes["dellen"].inputs["Strength"].default_value = 0.8
    dark_stage(); root, obs, keys = feder("krumm", c=1.6, m=mm); root.location = (0, 0, 2)
    L.area("rim", (-6, 14, 6), 5, 4000, col=(1, .5, .2), target=(0, 0, 2)); L.area("rim2", (8, 12, 3), 4, 2000, col=(.6, .75, 1), target=(0, 0, 2))
    L.area("key", (4, -14, 10), 6, 600, target=(0, 0, 2))
    c, tg = cam((0, -20, 2.6), (0, 0, 2.4), 45) if VAR != "matt" else cam((4, -7, 4.2), (3, 0, 3.0), 50, dof=2.0)
    def fn(f, u):
        if VAR == "matt": K(root, f, rot=(0, 0, 0.3 - 0.4 * ease(u))); K(c, f, loc=lerpv((4, -7, 4.2), (2.5, -6, 3.6), ease(u))); return
        K(root, f, rot=(0, 0, -0.5 + 0.7 * ease(u))); K(c, f, loc=lerpv((0, -20, 2.6), (0, -16, 2.4), ease(u)))
    frames(fn)

def balls(n, m=None, r=0.035):
    m = m or L.mat("kugel", (0.6, 0.6, 0.62), 1, 0.2)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=16, ring_count=8); proto = bpy.context.active_object; L.setmat(proto, m)
    out = [proto]
    for i in range(n - 1):
        o = proto.copy(); sc.collection.objects.link(o); out.append(o)
    return out
def s_strahl():
    """Kugelstrahlen: teaser (dunkel, Hagel) | anlage (Schleuderrad) | kugeln (Makro) | spannung (Feder in Vorrichtung durchgebogen)"""
    v = VAR
    dark_stage(); lights_dark(t=(0, 0, 1.5), k=0.9)
    load = v == "spannung"
    root, obs, keys = feder("fs", c=1.4, m=FSTAHL, leaves=1, load_c=-1.0 if load else None, bolt=False); root.location = (0, 0, 1.2)
    rng = random.Random(7)
    nb = 260 if v != "kugeln" else 160
    bs = balls(nb, r=0.05 if v != "kugeln" else 0.03)
    src = (0, 0, 9) if v != "kugeln" else (0, 0, 3)
    if v == "anlage":
        rad = L.cyl("schleuderrad", 2.2, 0.6, loc=(0, 0.0, 10.5), rot=(pi / 2, 0, 0), m=STAHL)
        for k in range(8):
            bl = L.box(f"schaufel{k}", (0.15, 0.6, 1.8), loc=(0, 0, 0), m=STAHL_D); bl.parent = rad; bl.location = (1.4 * math.cos(k * pi / 4), 1.4 * math.sin(k * pi / 4), 0); bl.rotation_euler = (0, 0, k * pi / 4)
        L.box("gehaeuse", (5.2, 3, 0.4), loc=(0, 0, 13), m=STAHL_D)
        for x in (-9, 9): L.box(f"wand{x}", (0.4, 8, 14), loc=(x, 3, 6), m=L.mat("kabine", (0.08, 0.08, 0.09), 0.6, 0.6))
    if load:
        for x in (-7.4, 7.4): L.box(f"spann{x}", (0.8, 1.4, 4.0), loc=(x, 0, 1.2), m=STAHL_D)
        L.box("druck", (1.6, 1.6, 3), loc=(0, 0, -0.8), m=STAHL_D)
    camd = {"teaser": ((6, -9, 4.5), (3, -8, 3.6), (0, 0, 2.2), 45), "anlage": ((14, -22, 10), (10, -20, 8), (0, 0, 5), 32),
            "kugeln": ((2.2, -3.4, 2.2), (1.0, -3.0, 2.0), (0, 0, 1.6), 60), "spannung": ((10, -15, 5), (6, -14, 4), (0, 0, 1.8), 38)}[v]
    c, tg = cam(camd[0], camd[2], camd[3], dof=2.2 if v in ("kugeln", "teaser") else None)
    pass
    par = []
    for i, b in enumerate(bs):
        x0 = rng.uniform(-6.5, 6.5) if v != "kugeln" else rng.uniform(-2.5, 2.5); y0 = rng.uniform(-0.45, 0.45)
        par.append((x0, y0, rng.random(), rng.uniform(0.8, 1.2)))
    T = N / 12.0; per = 0.5 if v != "kugeln" else 0.6
    def surf(x, lv):
        cc = 1.4 + (-1.0 - 1.4) * lv
        return 1.2 + cc * (2 * x / 15) ** 2 + 0.15
    def fn(f, u):
        tt = u * T; lv = 1.0 if load else 0.0
        if load: lv = min(1, u / 0.15)
        for kk in keys: KK(kk, f, lv)
        for o in obs:
            if "_side" in o.keys():
                cc = 1.4 + (-1.0 - 1.4) * lv; o.location.z = cc + 0.42 + 0.05; o.keyframe_insert("location", frame=f)
        for (x0, y0, ph, sp), b in zip(par, bs):
            q = ((tt / per) * sp + ph) % 1.0
            zt = surf(x0, lv) + 0.04
            if v == "anlage":
                sx, sz = rng.uniform(-0.3, 0.3) * 0 + x0 * 0.15, 10.0
            else:
                sx, sz = x0 * 0.8, src[2]
            if q < 0.8:
                p = q / 0.8; K(b, f, loc=(lerp(sx, x0, p), y0 * p, lerp(sz, zt, p)))
            else:
                p = (q - 0.8) / 0.2; K(b, f, loc=(x0 + (x0 - sx) * 0.1 * p + 0.6 * p * (1 if x0 > 0 else -1), y0 + 0.8 * p * (1 if y0 > 0 else -1), zt + 1.6 * p - 3 * p * p))
        if v == "anlage":
            rad.rotation_euler = (pi / 2, tt * 25, 0); rad.keyframe_insert("rotation_euler", frame=f)
        K(c, f, loc=lerpv(camd[0], camd[1], ease(u)))
    frames(fn)

def s_explode():
    """auf: Feder fliegt in Blätter, Herzbolzen, Klammern, Buchsen auseinander | zu: alles fliegt zusammen und rastet ein"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=1.4); L.area("oben", (0, -6, 16), 14, 2500, target=(0, 0, 0)); L.area("glutkante", (-14, 8, 4), 5, 2500, col=(1, .5, .2), target=(0, 0, 1))
    root, obs, keys = feder("ex", c=1.3, m=LACK if VAR == "zu" else FSTAHL, leaves=3)
    root.location = (0, 0, 2)
    bush = []
    for sg in (-1, 1):
        b = L.cyl(f"buchse{sg}", 0.38, 1.1, loc=(sg * 7.55, 0, 2 + 1.3 + 0.47), rot=(pi / 2, 0, 0), m=L.mat("gummi", (0.03, 0.03, 0.03), 0, 0.7)); bush.append(b)
    parts = [o for o in obs] + bush
    home = {o.name: tuple(o.location) for o in parts}
    rng = random.Random(2)
    off = {}
    for o in parts:
        n = o.name
        if "bolzen" in n: off[n] = (0, 0, 7)
        elif "_b" in n: i = int(n.split("_b")[1]); off[n] = (0, 0, -3.2 * i - 0.5)
        elif "klammer" in n: off[n] = (o["_klammer"] * 3, -5, 2)
        elif "auge" in n: off[n] = (o["_side"] * 3, 0, 1.5)
        elif "buchse" in n: off[n] = (3 if o.location.x > 0 else -3, -6, 1)
        else: off[n] = (0, 0, 0)
    c, tg = cam((12, -24, 10), (0, 0, 0), 32)
    def fn(f, u):
        if VAR == "auf": p = ease((u - 0.12) / 0.5)
        else: p = 1 - ease((u - 0.1) / 0.55)
        for o in parts:
            h = home[o.name]; d = off[o.name]; K(o, f, loc=(h[0] + d[0] * p, h[1] + d[1] * p, h[2] + d[2] * p))
        K(root, f, rot=(0, 0, 0.25 * u - 0.1)); K(c, f, loc=lerpv((12, -24, 10), (9, -21, 8), ease(u)))
    frames(fn)

def s_stapel():
    """a: Stapel aus Trapezfeder-Blättern, Blätter heben sich nacheinander | vergleich: Trapezfeder neben Parabelfeder"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.9)
    if VAR == "vergleich":
        r1, o1, _ = feder("trapez", c=1.2, leaves=7, par=False, tc=0.32); r1.location = (0, 3.5, 2.6)
        r2, o2, _ = feder("parabel", c=1.2, leaves=2, par=True); r2.location = (0, -3.5, 2.2)
        L.area("oben", (0, -6, 16), 14, 2000, target=(0, 0, 1))
        c, tg = cam((-14, -20, 9), (0, 0, 2), 35)
        def fn(f, u):
            K(c, f, loc=lerpv((-14, -20, 9), (-10, -19, 7), ease(u)))
        frames(fn); return
    root, obs, keys = feder("st", c=1.2, leaves=6, par=False, eyes=True, bolt=False, tc=0.32); root.location = (0, 0, 2.2)
    leaves = [o for o in obs if "_b" in o.name and "bolzen" not in o.name]
    c, tg = cam((10, -20, 8), (0, 0, 1.6), 35)
    def fn(f, u):
        for i, o in enumerate(leaves):
            p = ease((u - 0.1 - i * 0.1) / 0.25)
            K(o, f, loc=(0, -1.2 * i * p * 0.0, 1.6 * i * p * (1 - ease((u - 0.8) / 0.2))))
        K(c, f, loc=lerpv((10, -20, 8), (7, -18, 6), ease(u)))
    frames(fn)

def s_steif():
    """dick: dicke Platte, Maß | vergleich: massive Platte vs. 3 Blätter unter gleichem Gewicht"""
    light_stage(); lights_light(t=(0, 0, 2))
    Lg = 10
    def bench(x0, thick, n, defl, name):
        for sx in (-4.6, 4.6): L.box(f"{name}bock{sx}", (0.8, 2.4, 2.0), loc=(x0 + sx, 0, 1.0), m=STAHL_D)
        obs = []; ks = []
        for i in range(n):
            t = thick / n; z = 2.0 + t / 2 + i * t
            o = strip(f"{name}p{i}", 1.6, t_const(t * 0.98), (lambda z=z: (lambda s: ((s - 0.5) * Lg + x0, z)))(), FSTAHL, n=60)
            ks.append(strip_key(o, "d", t_const(t * 0.98), (lambda z=z: (lambda s: ((s - 0.5) * Lg + x0, z - defl * math.sin(pi * s))))()))
            obs.append(o)
        wt = L.box(f"{name}gewicht", (1.8, 1.8, 1.8), loc=(x0, 0, 2.0 + thick + 0.9 + 6), m=L.mat("gew", (0.15, 0.15, 0.16), 1, 0.4))
        return obs, ks, wt
    if VAR == "dick":
        o1, k1, w1 = bench(0, 0.9, 1, 0.1, "a")
        c, tg = cam((6, -15, 5), (0, 0, 2.4), 45)
        def fn(f, u):
            p = ease((u - 0.2) / 0.3); K(w1, f, loc=(0, 0, lerp(9.8, 3.8, p)))
            for k in k1: KK(k, f, p * (1 + 0.15 * math.exp(-max(0, u - 0.5) * 20) * math.sin(max(0, u - 0.5) * 60)))
            K(c, f, loc=lerpv((6, -15, 5), (4, -13, 4.2), ease(u)))
    else:
        o1, k1, w1 = bench(-6.5, 0.9, 1, 0.12, "a"); o2, k2, w2 = bench(6.5, 0.9, 3, 1.08, "b")
        c, tg = cam((0, -26, 7), (0, 0, 2), 38)
        def fn(f, u):
            p = ease((u - 0.15) / 0.3)
            K(w1, f, loc=(-6.5, 0, lerp(9.8, 3.8 - 0.12, p))); K(w2, f, loc=(6.5, 0, lerp(9.8, 3.8 - 1.08, p)))
            for k in k1 + k2: KK(k, f, p)
            K(c, f, loc=lerpv((0, -26, 7), (0, -23, 6), ease(u)))
    frames(fn)

def s_reibung():
    """105: zwei Blätter gleiten beim Einfedern aneinander (a) | Holzstreifen zwischen den Blättern (holz)"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.8)
    Lg = 14; m2 = glowsteel("reib", (0.3, 0.31, 0.33))
    top = strip("oben", 0.9, t_const(0.25), lambda s: ((s - .5) * Lg, 1.6 * (2 * (s - .5)) ** 2 + 0.13), FSTAHL)
    kt = strip_key(top, "l", t_const(0.25), lambda s: ((s - .5) * Lg * 1.01, 0.5 * (2 * (s - .5)) ** 2 + 0.13))
    lo = strip("unten", 0.9, t_const(0.25), lambda s: ((s - .5) * Lg * .75, 1.6 * ((2 * (s - .5) * .75)) ** 2 - 0.13 - (0.06 if VAR == "holz" else 0)), m2)
    kl = strip_key(lo, "l", t_const(0.25), lambda s: ((s - .5) * Lg * .75 * 0.995, 0.5 * ((2 * (s - .5) * .75)) ** 2 - 0.13 - (0.06 if VAR == "holz" else 0)))
    for o in (top, lo): o.location = (0, 0, 2)
    if VAR == "holz":
        wood = strip("holz", 0.86, t_const(0.1), lambda s: ((s - .5) * Lg * .7, 1.6 * ((2 * (s - .5) * .7)) ** 2), L.mat("holzm", (0.35, 0.2, 0.08), 0, 0.7, bump=0.4))
        kw = strip_key(wood, "l", t_const(0.1), lambda s: ((s - .5) * Lg * .7, 0.5 * ((2 * (s - .5) * .7)) ** 2)); wood.location = (0, 0, 2 - 0.02)
    c, tg = cam((5.5, -5, 4.0), (4.2, 0, 2.5), 50, dof=2.5) if VAR == "a" else cam((-7, -9, 4), (-3, 0, 2.4), 45, dof=3)
    def fn(f, u):
        tt = u * N / 12; lv = 0.5 + 0.5 * math.sin(2 * pi * tt / 1.6)
        KK(kt, f, lv); KK(kl, f, lv)
        if VAR == "holz": KK(kw, f, lv)
        else: KV(estr(m2), f, 0.0)
        K(c, f, loc=lerpv(tuple(c.location), tuple(c.location), 0))
    frames(fn)

def kutsche_wheel(name, r, loc, m):
    rim = L.lathe(name, [(r - 0.35, -0.25), (r, -0.25), (r, 0.25), (r - 0.35, 0.25), (r - 0.35, -0.25)], 48, m)
    rim.rotation_euler = (pi / 2, 0, 0); rim.location = loc
    hub = L.cyl(name + "_nabe", 0.5, 0.8, loc=(0, 0, 0), m=m); hub.parent = rim
    for k in range(12):
        a = k / 12 * 2 * pi; sp = L.box(name + f"_sp{k}", (0.16, 0.16, r - 0.4), loc=((r / 2) * math.cos(a), (r / 2) * math.sin(a), 0), m=m)
        sp.parent = rim; sp.rotation_euler = (0, pi / 2, a)
    return rim
def s_kutsche():
    """a: Kutsche rollt auf Blattfedern über Pflaster | elliott: Kasten senkt sich auf elliptische Federn, Langbaum fliegt weg | match: Nahaufnahme Elliptikfeder"""
    v = VAR
    dark_stage(floor=False)
    wood = L.mat("holz", (0.22, 0.11, 0.04), 0, 0.55, bump=0.2); black = L.mat("lackschwarz", (0.02, 0.02, 0.025), 0.1, 0.3)
    pfl = L.mat("pflaster", (0.12, 0.11, 0.1), 0, 0.8, bump=1.0)
    ground = L.box("pflaster", (400, 80, 0.2), loc=(0, 0, -0.1), m=pfl)
    nt = pfl.node_tree; b = nt.nodes["Principled BSDF"]
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 0.35; tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], vo.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; nt.links.new(vo.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    grp = L.empty("kutsche")
    box = L.box("kasten", (16, 11, 9), loc=(0, 0, 15), m=black); box.parent = grp
    L.box("fenster", (5, 11.2, 4), loc=(0, 0, 16.5), m=L.mat("fglas", (0.05, 0.04, 0.02), 0, 0.1, emit=(1, .7, .35), estr=0.6)).parent = grp
    L.box("dach", (17, 12, 0.8), loc=(0, 0, 19.8), m=black).parent = grp
    wheels = []
    for x, r in ((-8, 6.0), (8, 4.6)):
        for y in (-6.5, 6.5):
            w_ = kutsche_wheel(f"rad{x}{y}", r, (x, y, r), wood); wheels.append((w_, r))
    springs = []
    for x in (-8, 8):
        for y in (-4.5, 4.5):
            lo = strip(f"ell_u{x}{y}", 0.8, t_par(0.3, 0.14), lambda s: ((s - .5) * 7, 0.9 * (2 * (s - .5)) ** 2), black)
            up = strip(f"ell_o{x}{y}", 0.8, t_par(0.3, 0.14), lambda s: ((s - .5) * 7, -0.9 * (2 * (s - .5)) ** 2), black)
            lo.location = (x, y, 6.6 if x < 0 else 5.4); up.location = (x, y, lo.location.z + 1.8 + 0.3)
            springs.append((lo, up))
    beam = L.box("langbaum", (24, 1.2, 1.2), loc=(0, 0, 4.2), m=wood)
    L.area("key", (20, -30, 30), 20, 5000, col=(1, .85, .65), target=(0, 0, 8)); L.area("rim", (-25, 25, 15), 15, 3500, col=(.6, .7, 1), target=(0, 0, 8))
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.025, 1)
    camd = {"a": ((30, -42, 10), (22, -40, 9), (0, 0, 9), 35), "elliott": ((22, -34, 16), (18, -32, 12), (0, 0, 9), 35),
            "match": ((13, -13, 7.5), (11.5, -11, 7.0), (8, -4.5, 6.6), 45)}[v]
    c, tg = cam(camd[0], camd[2], camd[3], dof=3 if v == "match" else None)
    if v == "match":
        for w_, r in wheels:
            if w_.location.y < 0:
                for o2 in [w_] + list(w_.children_recursive): o2.hide_render = True
    T = N / 12.0
    def fn(f, u):
        tt = u * T; bob = 0.35 * math.sin(tt * 7.0) + 0.2 * math.sin(tt * 11.3)
        dx = (6.0 * tt) if v != "elliott" else 0
        K(ground, f, loc=(-dx % 40, 0, -0.1))
        for w_, r in wheels: K(w_, f, rot=(pi / 2, dx / r, 0))
        if v == "elliott":
            p = ease((u - 0.15) / 0.45)
            K(grp, f, loc=(0, 0, lerp(6, 0, p))); K(beam, f, loc=(lerp(0, -60, ease((u - 0.55) / 0.35)), 0, 4.2))
            for lo, up in springs: K(up, f, loc=(lo.location.x, lo.location.y, lo.location.z + 2.1)); K(lo, f, s=(1, 1, 1))
        else:
            K(grp, f, loc=(0, 0, bob)); K(beam, f, loc=(0, 0, -50))
            for lo, up in springs:
                K(up, f, loc=(lo.location.x, lo.location.y, lo.location.z + 2.1 + bob * 0.6))
        K(c, f, loc=lerpv(camd[0], camd[1], ease(u)))
    frames(fn)

def s_stahl():
    """201: Flachstahl-Stäbe im Lager, Kamera fährt entlang"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=1.0)
    m = L.mat("walzstahl", (0.22, 0.22, 0.24), 1, 0.5, bump=0.3)
    for j in range(5):
        for i in range(8):
            L.box(f"stab{j}{i}", (30, 0.95, 0.3), loc=(0, i * 1.15 - 4, j * 0.32 + 0.15), m=m)
    for x in (-10, 0, 10): L.box(f"traverse{x}", (0.6, 11, 0.4), loc=(x, 0, -0.2), m=STAHL_D)
    c, tg = cam((-16, -8, 3), (4, 0, 0.8), 32, dof=1.6)
    def fn(f, u): K(c, f, loc=lerpv((-16, -8, 3), (-8, -9, 2.4), ease(u))); K(tg, f, loc=lerpv((4, 0, 0.8), (10, 0, 0.8), ease(u)))
    frames(fn)

def s_bus():
    """203: Stäbchen mit 1 cm² hält einen Reisebus (nah: Stäbchen + Haken; a: Totale)"""
    dark_stage(); 
    busm = L.mat("bus", (0.75, 0.75, 0.78), 0.3, 0.35); glas = L.mat("busglas", (0.02, 0.025, 0.03), 0, 0.08)
    grp = L.empty("busgrp")
    body = L.box("bus", (120, 25, 34), loc=(0, 0, 0), m=busm); body.parent = grp
    L.box("busfenster", (100, 25.4, 10), loc=(4, 0, 7), m=glas).parent = grp
    L.box("busfront", (0.6, 23, 14), loc=(60.1, 0, 6), m=glas).parent = grp
    for x in (-38, 40):
        for y in (-12.6, 12.6): L.cyl(f"busrad{x}{y}", 5, 3, loc=(x, y, -17), rot=(pi / 2, 0, 0), m=L.mat("br", (.02, .02, .02), 0, .8)).parent = grp
    rod = L.box("staebchen", (0.1, 0.1, 62), loc=(0, 0, 50), m=L.mat("polstahl", (0.7, 0.7, 0.72), 1, 0.15, emit=(1, .45, .12), estr=(1.5 if VAR == "nah" else 6)))
    for sx in (-1, 1): L.box(f"seil{sx}", (0.4, 0.4, 24), loc=(sx * 25, 0, 26), rot=(0, -sx * 0.9, 0), m=STAHL_D).parent = grp
    hk = L.box("haken", (6, 3, 2), loc=(0, 0, 18), m=STAHL_D); hk.parent = grp
    L.box("traeger", (80, 6, 4), loc=(0, 0, 81), m=STAHL_D)
    L.area("key", (80, -120, 120), 60, 30000, target=(0, 0, 20)); L.area("rim", (-90, 90, 60), 40, 20000, col=(1, .6, .3), target=(0, 0, 20))
    L.area("rodl", (3, -4, 52), 2, 220, target=(0, 0, 49)); L.area("rodr", (-3, 3, 48), 2, 160, col=(1, .6, .3), target=(0, 0, 49))
    if VAR == "nah":
        c, tg = cam((0.9, -2.6, 50.5), (0, 0, 49.5), 50, dof=1.4)
        def fn(f, u): K(c, f, loc=lerpv((0.9, -2.6, 50.5), (0.6, -1.9, 48.5), ease(u))); K(grp, f, loc=(0, 0, 0.3 * math.sin(u * 6)))
    else:
        c, tg = cam((150, -230, 40), (0, 0, 25), 30)
        def fn(f, u):
            K(c, f, loc=lerpv((150, -230, 40), (120, -200, 30), ease(u))); K(grp, f, loc=(0, 0, lerp(-6, 0, ease(u / 0.4)) + 0.4 * math.sin(u * 5)), rot=(0, 0, 0.03 * math.sin(u * 3)))
    frames(fn)

def s_saege():
    """204: Säge trennt Flachstahl, Stück fällt ab"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=1.0)
    m = L.mat("walzstahl", (0.22, 0.22, 0.24), 1, 0.5, bump=0.3)
    bar = L.box("stab", (20, 0.95, 0.3), loc=(-6, 0, 0.15), m=m); piece = L.box("stueck", (8, 0.95, 0.3), loc=(8.05, 0, 0.15), m=m)
    blade = L.box("saegeblatt", (0.06, 6, 1.4), loc=(4.0, 0, 3), m=L.mat("blatt", (0.7, 0.7, 0.72), 1, 0.2))
    L.box("saegebuegel", (0.6, 8, 0.8), loc=(4.0, 0, 4.4), m=L.mat("gelbm", (0.6, 0.35, 0.02), 0.3, 0.4))
    for x in (-12, -4, 6, 10): L.cyl(f"r{x}", 0.4, 2.0, loc=(x, 0, -0.4), rot=(pi / 2, 0, 0), m=STAHL_D)
    c, tg = cam((10, -9, 4), (4, 0, 0.6), 40, dof=2.0)
    def fn(f, u):
        p = ease((u - 0.1) / 0.5); K(blade, f, loc=(4.0, 0.6 * math.sin(u * 80), lerp(1.8, -0.4, p)))
        q = ease((u - 0.62) / 0.3); K(piece, f, loc=(8.05 + 1.6 * q, 0, 0.15), rot=(0, 0, 0.08 * q))
        K(c, f, loc=lerpv((10, -9, 4), (8, -8, 3.2), ease(u)))
    frames(fn)

def s_ofen():
    """a: Stab fährt in den Ofen und kommt glühend heraus | haerten: Feder im Härteofen glüht auf"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.6)
    brick = L.mat("schamotte", (0.25, 0.12, 0.07), 0, 0.9, bump=0.5)
    for y in (-3, 3): L.box(f"ofenwand{y}", (14, 1, 6), loc=(0, y, 2.5), m=brick)
    L.box("ofendach", (14, 7, 1), loc=(0, 0, 6), m=brick); L.box("ofenboden", (14, 7, 0.6), loc=(0, 0, -0.6), m=brick)
    inner = L.box("glutwand", (13.6, 0.2, 5.2), loc=(0, 2.4, 2.6), m=L.mat("glut", (0.1, 0.05, 0.02), 0, 0.9, emit=(1, .3, .05), estr=1.0))
    L.point("ofenlicht", (0, 0, 3.5), 3000, col=(1, .35, .08), r=3)
    m = glowsteel()
    if VAR == "haerten":
        root, obs, keys = feder("hf", Lg=10, c=0.0, m=m, leaves=1, eyes=True, bolt=False); root.location = (-2, 0, 0.6)
        c, tg = cam((-19, -8, 3.5), (-8, 0, 1), 35, dof=3.0)
        def fn(f, u):
            KV(estr(m), f, 3.0 * ease(u / 0.7)); K(root, f, loc=(lerp(-16, -6, ease(u / 0.5)), 0, 0.6)); K(c, f, loc=lerpv((-19, -8, 3.5), (-17, -7, 3), ease(u)))
    else:
        bar = L.box("stab", (8, 0.95, 0.3), loc=(-14, 0, 0.3), m=m)
        c, tg = cam((14, -11, 4), (4, 0, 1), 35, dof=2.5)
        def fn(f, u):
            x = lerp(-3, 13, ease(u)); K(bar, f, loc=(x, 0, 0.3)); KV(estr(m), f, 3.2)
            K(c, f, loc=lerpv((14, -11, 4), (16, -9, 3), ease(u)))
    frames(fn)

def s_walze():
    """a: glühender Stab läuft durch zwei Walzen, Enden werden dünner | teaser: Profil im Dunkeln, Kurve zeichnet sich"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.7)
    m = glowsteel(); Lg = 12
    bar = strip("walzstab", 0.95, t_const(0.32), lambda s: ((s - .5) * Lg, 0), m, n=120)
    kp = strip_key(bar, "parabel", t_par(0.32, 0.12, 0.18), lambda s: ((s - .5) * Lg * 1.12, 0))
    bar.location = (0, 0, 1.0)
    if VAR == "teaser":
        KV(estr(m), 1, 1.2)
        cu = bpy.data.curves.new("kurve", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); n = 120; sp.points.add(n - 1)
        tf = t_par(0.32, 0.12, 0.18)
        for i in range(n):
            s_ = i / (n - 1); sp.points[i].co = ((s_ - .5) * Lg * 1.12, -0.5, 1.0 + tf(s_) / 2 + 0.06, 1)
        cu.bevel_depth = 0.03; ln = L.link(bpy.data.objects.new("kurve", cu)); ln.data.materials.append(L.mat("laserl", (1, .4, .1), emit=(1, .45, .08), estr=14))
        c, tg = cam((0, -13, 1.6), (0, 0, 1.0), 45)
        def fn(f, u):
            KK(kp, f, 1.0); cu.bevel_factor_end = ease(u / 0.8); cu.keyframe_insert("bevel_factor_end", frame=f)
            K(c, f, loc=lerpv((0, -13, 1.6), (0, -11.5, 1.4), ease(u)))
        frames(fn); return
    rm = L.mat("walzenm", (0.35, 0.35, 0.37), 1, 0.3)
    r1 = L.cyl("walze_o", 2.0, 3.0, loc=(0, 0, 3.2), rot=(pi / 2, 0, 0), m=rm); r2 = L.cyl("walze_u", 2.0, 3.0, loc=(0, 0, -1.2), rot=(pi / 2, 0, 0), m=rm)
    for y in (-2, 2): L.box(f"staender{y}", (1.6, 0.8, 9), loc=(0, y * 1.1, 1.0), m=STAHL_D)
    L.point("glutl", (0, -2, 2), 1200, col=(1, .35, .08), r=2)
    c, tg = cam((9, -11, 3.5), (0, 0, 1), 35, dof=3.0)
    def fn(f, u):
        KV(estr(m), f, 3.0); x = lerp(8, -8, u); K(bar, f, loc=(x, 0, 1.0))
        KK(kp, f, ease(u)); gap = 0.25 * math.sin(u * 2 * pi * 2) ** 2
        K(r1, f, loc=(0, 0, 3.2 + gap), rot=(pi / 2, -u * 9, 0)); K(r2, f, loc=(0, 0, -1.2 - gap), rot=(pi / 2, u * 9, 0))
        K(c, f, loc=lerpv((9, -11, 3.5), (6, -12, 3.0), ease(u)))
    frames(fn)

def s_profil():
    """parabel: Seitenansicht Parabelblatt (Mitte dick, Enden dünn) | kurve: orange Parabel-Kurve leuchtet auf"""
    light_stage(); lights_light(t=(0, 0, 1.2), k=1.0)
    Lg = 13; tf = t_par(1.0, 0.22, 0.14)
    bar = strip("profil", 0.95, tf, lambda s: ((s - .5) * Lg, 0), FSTAHL, n=160); bar.location = (0, 0, 1.2)
    for x in (-5, 5): L.box(f"bock{x}", (0.6, 1.6, 0.9), loc=(x, 0, 0.45), m=STAHL_D)
    if VAR == "kurve":
        cu = bpy.data.curves.new("kurve", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); n = 160; sp.points.add(n - 1)
        for i in range(n):
            s_ = i / (n - 1); sp.points[i].co = ((s_ - .5) * Lg, -0.52, 1.2 + tf(s_) / 2 + 0.04, 1)
        cu.bevel_depth = 0.035; ln = L.link(bpy.data.objects.new("kurve", cu)); ln.data.materials.append(L.mat("laserl", (1, .4, .1), emit=(1, .45, .08), estr=14))
    c, tg = cam((0, -14, 1.6), (0, 0, 1.2), 50)
    def fn(f, u):
        if VAR == "kurve": cu.bevel_factor_end = ease(u / 0.7); cu.keyframe_insert("bevel_factor_end", frame=f)
        K(c, f, loc=lerpv((-1.5, -16, 1.6), (1.5, -15, 1.5), ease(u)))
    frames(fn)

def s_stanze():
    """301: Stanze schlägt das Herzbolzen-Loch"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=1.0)
    m = glowsteel(); Lg = 12
    leaf = strip("blatt", 0.95, t_par(0.32, 0.12, 0.18), lambda s: ((s - .5) * Lg, 0), m); leaf.location = (0, 0, 0.8)
    hole = L.cyl("loch", 0.14, 0.4, loc=(0, 0, 0.8), m=L.mat("lochm", (0, 0, 0), 0, 1)); hole.scale = (0.001, 0.001, 1)
    L.box("matrize", (3, 2.4, 0.8), loc=(0, 0, 0.2), m=STAHL_D)
    ram = L.empty("ramg", (0, 0, 0)); st = L.cyl("stempel", 0.14, 3, loc=(0, 0, 0), m=STAHL); st.parent = ram; st.location = (0, 0, 1.5)
    hd = L.box("kopf", (2.6, 2.4, 1.2), loc=(0, 0, 3.6), m=STAHL_D); hd.parent = ram
    for x in (-2.2, 2.2): L.box(f"saeule{x}", (0.5, 0.5, 8), loc=(x, 0.9, 4), m=STAHL_D)
    slug = L.cyl("butzen", 0.14, 0.32, loc=(0, 0, 0.8), m=m)
    c, tg = cam((5, -7, 3.2), (0, 0, 1.0), 40, dof=2.2)
    imp = 0.45
    def fn(f, u):
        KV(estr(m), f, 1.6)
        z = 1.0 + 3.0 * (1 - ease(u / imp)) if u < imp else 1.0 + 3.0 * ease((u - imp - 0.08) / 0.3)
        K(ram, f, loc=(0, 0, z))
        K(hole, f, s=(1, 1, 1) if u >= imp else (0.001, 0.001, 1))
        K(slug, f, loc=(0, 0, 0.8 if u < imp else 0.8 - 6 * (u - imp)))
        K(c, f, loc=lerpv((5, -7, 3.2), (4, -6.2, 2.6), ease(u)))
    frames(fn)

def s_auge():
    """302: glühendes Ende rollt sich um einen Dorn zum Federauge"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.8)
    m = glowsteel(); r = 0.45; t = 0.14; Lc = 2 * pi * r * 0.95 + 1.0; Ls = 6
    R_ = r + t / 2; AM = 5.6; S0 = Ls + Lc - R_ * AM
    def cf(alpha):
        def f(s):
            d = s * (Ls + Lc)
            if d <= S0: return (d - Ls, 0.0)
            if d <= S0 + R_ * alpha:
                ph = (d - S0) / R_; return (S0 - Ls + R_ * math.sin(ph), R_ * (1 - math.cos(ph)))
            x0, z0 = S0 - Ls + R_ * math.sin(alpha), R_ * (1 - math.cos(alpha)); e = d - S0 - R_ * alpha
            return (x0 + e * math.cos(alpha), z0 + e * math.sin(alpha))
        def g(s):
            x, z = f(s); e = 1e-3; x2, z2 = f(min(1, s + e)); x1, z1 = f(max(0, s - e))
            return x, z, math.atan2(z2 - z1, x2 - x1)
        return g
    ob = strip("ende", 0.95, t_const(t), cf(0.0), m, n=200)
    ks = [strip_key(ob, f"k{i}", t_const(t), cf(a)) for i, a in enumerate([0.7, 1.4, 2.1, 2.8, 3.5, 4.2, 4.9, 5.6])]
    ob.location = (0, 0, 1.0)
    dorn_x = Ls + Lc - Ls - (r + t / 2) * 0  # Position des Dorns: am Wickelpunkt
    dorn = L.cyl("dorn", r - 0.02, 2.0, loc=(S0 - Ls, 0, 1.0 + R_), rot=(pi / 2, 0, 0), m=STAHL)
    L.point("glutl", (2, -2, 2.5), 900, col=(1, .35, .08), r=2)
    c, tg = cam((S0 - Ls + 1.5, -7, 2.4), (S0 - Ls, 0, 1.4), 45, dof=2.0)
    def fn(f, u):
        KV(estr(m), f, 2.6); p = ease((u - 0.08) / 0.8) * len(ks)
        for i, k in enumerate(ks):
            KK(k, f, max(0.0, 1 - abs(p - (i + 1))) if p <= len(ks) else (1.0 if i == len(ks) - 1 else 0.0))
        K(dorn, f, rot=(pi / 2, p * 1.2, 0))
        K(c, f, loc=lerpv((S0 - Ls + 1.5, -7, 2.4), (S0 - Ls + 1.0, -6.0, 2.0), ease(u)))
    frames(fn)

def stressmat(name, mode):
    """Kraftfluss-Shader: mode 'gleich' -> Mitte orange, Enden blau; 'parabel' -> überall orange. Stärke über Emission animierbar"""
    m = L.mat(name, (0.3, 0.31, 0.33), 0.8, 0.4); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sep.outputs[0], ab.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = 7.0
    mr.inputs[3].default_value = 0.0; mr.inputs[4].default_value = (1.0 if mode == "gleich" else 0.12)
    nt.links.new(ab.outputs[0], mr.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1, .3, .03, 1); cr.color_ramp.elements[1].color = (.05, .25, 1, 1)
    nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.0
    return m
def s_spannung():
    """gleich/gleich2: gleich dicke Platte unter Last (Mitte orange, Enden blau) | parabel: Parabelblatt, überall gleich"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.6)
    mode = "parabel" if VAR == "parabel" else "gleich"; m = stressmat("kraft", mode); Lg = 14
    tf = t_par(0.42, 0.14, 0.12) if mode == "parabel" else t_const(0.3)
    ob = strip("platte", 1.0, tf, lambda s: ((s - .5) * Lg, 1.0 * (2 * (s - .5)) ** 2), m, n=140)
    k = strip_key(ob, "last", tf, lambda s: ((s - .5) * Lg, 0.15 * (2 * (s - .5)) ** 2)); ob.location = (0, 0, 1.2)
    for x in (-7.1, 7.1): L.cyl(f"lager{x}", 0.3, 1.6, loc=(x, 0, 2.4), rot=(pi / 2, 0, 0), m=STAHL_D)
    ram = L.box("last", (1.4, 1.4, 4), loc=(0, 0, -1.0), m=STAHL_D)
    c, tg = cam((0, -17, 3.5), (0, 0, 1.4), 45) if VAR != "gleich2" else cam((-9, -9, 3.2), (-4, 0, 1.4), 45, dof=3)
    def fn(f, u):
        p = ease((u - 0.1) / 0.35) if VAR != "gleich2" else 1.0
        KK(k, f, p); K(ram, f, loc=(0, 0, -1.0 + 0.85 * p * 0 - 0.0)); KV(estr(m), f, 0.9 * p)
        K(c, f, loc=lerpv(tuple(c.location), tuple(c.location), 0))
    frames(fn)

def s_parabelpaket():
    """307: zwei Parabelblätter, Luft dazwischen, berühren sich nur Mitte und Enden"""
    dark_stage(); 
    root, obs, keys = feder("pp", c=1.2, leaves=2, gap=0.0, bolt=True); root.location = (0, 0, 1.5)
    L.area("gegen", (0, 14, 1.6), 10, 6000, col=(1, .55, .2), target=(0, 0, 1.6), sy=1.0)
    L.area("key", (6, -12, 8), 6, 700, target=(0, 0, 1.6))
    c, tg = cam((-4, -9, 2.0), (-3.5, 0, 1.7), 50, dof=2.5)
    def fn(f, u): K(c, f, loc=lerpv((-6, -9, 2.0), (-2, -9, 1.9), ease(u))); K(tg, f, loc=lerpv((-4.5, 0, 1.7), (-1.5, 0, 1.6), ease(u)))
    frames(fn)

def s_biege():
    """309: Biegemaschine drückt das glühende Blatt in den Bogen"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.7)
    m = glowsteel(); Lg = 13; tf = t_par(0.32, 0.12)
    ob = strip("blatt", 0.95, tf, lambda s: ((s - .5) * Lg, 0), m); k = strip_key(ob, "bogen", tf, lambda s: ((s - .5) * Lg * 0.99, 1.4 * (2 * (s - .5)) ** 2))
    ob.location = (0, 0, 1.0)
    dm = L.mat("gesenk", (0.2, 0.2, 0.22), 1, 0.4)
    low = strip("unterwerkzeug", 1.6, t_const(0.6), lambda s: ((s - .5) * Lg, 1.4 * (2 * (s - .5)) ** 2 - 0.47), dm); low.location = (0, 0, 1.0)
    up = strip("oberwerkzeug", 1.6, t_const(0.6), lambda s: ((s - .5) * Lg, 1.4 * (2 * (s - .5)) ** 2 + 0.47), dm)
    for x in (-5, 0, 5): L.box(f"zyl{x}", (0.8, 0.8, 5), loc=(x, 0, 0), m=STAHL).parent = up
    L.point("glutl", (0, -2.5, 2), 900, col=(1, .35, .08), r=2)
    c, tg = cam((8, -14, 4), (0, 0, 1.6), 38, dof=3)
    def fn(f, u):
        KV(estr(m), f, 2.6 - 0.6 * u); p = ease((u - 0.15) / 0.4)
        K(up, f, loc=(0, 0, 1.0 + lerp(4.0, 0.0, p) if p < 1 else 1.0 + 0.0))
        # Blatt folgt dem Oberwerkzeug erst beim Kontakt
        KK(k, f, p)
        K(c, f, loc=lerpv((8, -14, 4), (5, -13, 3.2), ease(u)))
    frames(fn)

def s_oel():
    """310: Feder taucht ins Ölbad, Flammen und Rauch"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.5)
    m = glowsteel()
    tank = L.box("tank", (18, 6, 0.4), loc=(0, 0, -4), m=STAHL_D)
    for x in (-9, 9): L.box(f"tw{x}", (0.4, 6, 4), loc=(x, 0, -2), m=STAHL_D)
    for y in (-3, 3): L.box(f"tl{y}", (18, 0.4, 4), loc=(0, y, -2), m=STAHL_D)
    oil = L.box("oel", (17.6, 5.6, 0.1), loc=(0, 0, -0.4), m=L.mat("oelm", (0.01, 0.008, 0.004), 0, 0.05))
    root, obs, keys = feder("of", Lg=13, c=1.4, m=m, leaves=1, eyes=True, bolt=False)
    arms = [L.box(f"arm{x}", (0.6, 1.4, 6), loc=(x, 0, 3), m=STAHL) for x in (-4, 4)]
    fm = L.mat("flamme", (0, 0, 0), emit=(1, .4, .06), estr=0); flames = []
    rng = random.Random(5)
    oilglow = L.box("oelglut", (17.6, 5.6, 0.02), loc=(0, 0, -0.33), m=fm)
    fl_l = L.point("flammenlicht", (0, -1, 1.5), 0, col=(1, .45, .1), r=3)
    c, tg = cam((10, -14, 5), (0, 0, 0.2), 35)
    dip = 0.4
    def fn(f, u):
        p = ease(u / dip); z = lerp(3.5, -2.6, p)
        K(root, f, loc=(0, 0, z)); [K(a, f, loc=(a.location.x, 0, z + 3.3)) for a in arms]
        KV(estr(m), f, 2.8 if u < dip else 2.8 * math.exp(-(u - dip) * 8))
        fv = (1.0 if u >= dip * 0.85 else 0.0) * math.exp(-max(0, u - dip) * 2.2)
        fl_l.data.energy = 2500 * fv * (0.8 + 0.2 * math.sin(u * 47)); fl_l.data.keyframe_insert("energy", frame=f)
        KV(estr(fm), f, 1.2 * fv * (0.75 + 0.25 * math.sin(u * 60)))
        K(c, f, loc=lerpv((10, -14, 5), (8, -12, 3.6), ease(u)))
    frames(fn)

def s_anlass():
    """401: Federn fahren durch den langen Anlassofen"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.6)
    brick = L.mat("schamotte", (0.25, 0.12, 0.07), 0, 0.9, bump=0.5)
    L.box("tunnel_o", (40, 8, 1), loc=(10, 0, 5), m=brick); L.box("tunnel_h", (40, 1, 6), loc=(10, 3.8, 2), m=brick)
    L.box("glutinnen", (38, 0.2, 4), loc=(10, 3.2, 2.2), m=L.mat("glut2", (0.1, 0.05, 0.02), 0, 0.9, emit=(1, .32, .06), estr=0.8))
    L.box("band", (80, 6, 0.3), loc=(0, 0, -0.3), m=L.mat("kette", (0.08, 0.08, 0.08), 0.8, 0.6, bump=0.5))
    sp = []
    for i in range(7 if VAR != "lenker" else 11):
        if VAR == "lenker":
            r_ = strip(f"lk{i}", 0.9, t_par(0.45, 0.2, 0.2), lambda s: (s * 6 - 3, -0.3 * s * s), LACK); r_.rotation_euler = (0, 0, pi / 2); sp.append(r_)
        else:
            r_, o_, k_ = feder(f"af{i}", Lg=6, w=0.7, c=0.6, leaves=1, eyes=False, bolt=False, tc=0.2, te=0.08); r_.rotation_euler = (0, 0, pi / 2); sp.append(r_)
    L.point("ofenl", (10, 0, 3), 2000, col=(1, .4, .1), r=4)
    c, tg = cam((-16, -16, 6), (2, 0, 1), 32, dof=4)
    def fn(f, u):
        for i, r_ in enumerate(sp): K(r_, f, loc=(-20 + i * (6 if VAR != "lenker" else 4) + u * 12, 0, 0.3 if VAR == "lenker" else 0))
        K(c, f, loc=lerpv((-16, -16, 6), (-12, -15, 5), ease(u)))
    frames(fn)

def s_biegen():
    """402: angelassenes Blatt wird weit gebogen und federt zurück"""
    light_stage(); lights_light(t=(0, 0, 2))
    Lg = 13; tf = t_par(0.3, 0.12)
    ob = strip("blatt", 0.95, tf, lambda s: ((s - .5) * Lg, 0.8 * (2 * (s - .5)) ** 2), FSTAHL)
    k = strip_key(ob, "weit", tf, lambda s: ((s - .5) * Lg * 0.93, 4.0 * (2 * (s - .5)) ** 2)); ob.location = (0, 0, 2)
    gr = [L.box(f"greifer{x}", (1.0, 1.4, 1.0), loc=(x, 0, 2.6), m=STAHL_D) for x in (-6.5, 6.5)]
    L.box("mitte", (1.2, 1.4, 2.0), loc=(0, 0, 1.0), m=STAHL_D)
    c, tg = cam((0, -20, 4.5), (0, 0, 3.2), 40)
    def fn(f, u):
        p = math.sin(pi * min(1, u / 0.6)) ** 2 if u < 0.6 else 0.12 * math.exp(-(u - 0.6) * 12) * math.cos((u - 0.6) * 60)
        KK(k, f, p)
        for g_, sx in zip(gr, (-1, 1)): K(g_, f, loc=(sx * 6.5 * (1 - 0.07 * p), 0, 2.6 + 3.2 * p))
        K(c, f, loc=lerpv((0, -20, 4.5), (0, -18, 4.0), ease(u)))
    frames(fn)

def surfmat(name):
    """Oberfläche mit Kratzern + Dellen (Voronoi-Bump), Dellen-Stärke animierbar über 'dent' Bump-Strength"""
    m = L.mat(name, (0.26, 0.27, 0.29), 0.8, 0.42); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 9.0; vo.feature = "F1"
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 1.2; wv.inputs["Distortion"].default_value = 18; wv.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.name = "kratzer"; b1.inputs["Strength"].default_value = 0.08
    nt.links.new(wv.outputs["Fac"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.name = "dellen"; b2.inputs["Strength"].default_value = 0.0
    nt.links.new(vo.outputs["Distance"], b2.inputs["Height"]); nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], b["Normal"] if False else b.inputs["Normal"])
    return m
def s_makro():
    """oberflaeche: Kamera taucht auf die Oberfläche (Kratzer) | dellen: Kugeln treffen, Dellen, blaue Druckschicht | tiefe: Kante mit Druckschicht ≈ 0,5 mm"""
    dark_stage(floor=False); v = VAR; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.034, 1)
    m = surfmat("oberfl")
    blk = L.box("block", (12, 6, 2.0), loc=(0, 0, -1.0), m=m)
    layer = L.box("druckschicht", (12.02, 6.02, 0.5), loc=(0, 0, -0.25), m=L.mat("druck", (0.05, 0.2, 0.9), 0, 0.5, emit=(0.1, 0.35, 1.0), estr=0.0, alpha=0.55))
    kk_ = 0.3 if VAR == "oberflaeche" else 1.0
    if VAR == "oberflaeche":
        m.node_tree.nodes["kratzer"].inputs["Strength"].default_value = 0.6
        km = L.mat("kratzerm", (0.08, 0.08, 0.085), 0.7, 0.5); rk = random.Random(9)
        for i in range(9):
            L.box(f"kratzer{i}", (rk.uniform(1.0, 3.0), rk.uniform(0.006, 0.014), 0.004), loc=(rk.uniform(-3, 3), rk.uniform(-1.5, 1.5), 0.002), m=km, rot=(0, 0, rk.uniform(-0.5, 0.5)))
    L.area("streif", (-6, -6, 3), 4, 1500, target=(0, 0, 0)); L.area("key", (0, 6, 9), 10, 2500 * kk_, target=(0, 0, 0)); L.area("rim", (0, 10, 2), 6, 900, col=(1, .6, .3), target=(0, 0, 0))
    L.area("top", (0, -2, 12), 16, 1800 * kk_ * 0.5, target=(0, 0, 0))
    lm = layer.data.materials[0]
    bs = balls(60, r=0.18) if v == "dellen" else []
    rng = random.Random(11); par = [(rng.uniform(-4, 4), rng.uniform(-2.5, 2.5), rng.random()) for _ in bs]
    camd = {"oberflaeche": ((0, -5, 15), (0, -1.6, 4.2), (0, 0.3, 0), 40), "dellen": ((3, -9, 4.5), (2, -8, 3.6), (0, 0, 0), 40),
            "tiefe": ((8, -10, 1.2), (7, -9, 0.6), (6, -3, -0.4), 50)}[v]
    c, tg = cam(camd[0], camd[2], camd[3], dof=1.8)
    dn = m.node_tree.nodes["dellen"].inputs["Strength"]
    def fn(f, u):
        if v == "oberflaeche": KV(dn, f, 0.0); KV(estr(lm), f, 0.0); K(layer, f, s=(1, 1, 0.001))
        elif v == "dellen":
            KV(dn, f, 0.9 * ease(u / 0.7)); KV(estr(lm), f, 2.5 * ease((u - 0.5) / 0.4)); K(layer, f, s=(1, 1, max(0.001, ease((u - 0.5) / 0.4))))
            for (x, y, ph), b in zip(par, bs):
                q = (u * 3 + ph) % 1.0; K(b, f, loc=(x, y, 0.18 + 6 * (1 - q) if q < 0.85 else 0.18 + 3 * (q - 0.85)))
        else:
            KV(dn, f, 0.9); KV(estr(lm), f, 2.5); K(layer, f, s=(1, 1, 1))
        K(c, f, loc=lerpv(camd[0], camd[1], ease(u)))
    frames(fn)

def s_riss():
    """a: Oberseite unter Zug (Pfeile), Kratzer | wachsen: Riss wächst bei jedem Einfedern | stopp: blaue Druckschicht presst Riss zu"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.8); v = VAR
    m = surfmat("rissfl"); Lg = 14
    ob = strip("blatt", 2.0, t_const(0.8), lambda s: ((s - .5) * Lg, 1.0 * (2 * (s - .5)) ** 2), m, n=80)
    k = strip_key(ob, "last", t_const(0.8), lambda s: ((s - .5) * Lg, 0.2 * (2 * (s - .5)) ** 2)); ob.location = (0, 0, 1.0)
    cm = L.mat("rissm", (0, 0, 0), emit=(1, .35, .05), estr=0.8)
    crack = L.box("riss", (0.05, 1.4, 0.6), loc=(0, 0, 1.0 + 0.4), m=cm)
    arrows = []
    am = L.mat("pfeil", (1, .4, .1), emit=(1, .4, .08), estr=1.2)
    for sg in (-1, 1):
        a_ = L.box(f"pfeil{sg}", (2.2, 0.15, 0.15), loc=(sg * 2.2, -1.2, 1.55), m=am)
        bpy.ops.mesh.primitive_cone_add(radius1=0.35, depth=0.7, location=(sg * 3.5, -1.2, 1.55), rotation=(0, sg * pi / 2, 0)); cn = bpy.context.active_object; L.setmat(cn, am)
        arrows += [a_, cn]
    layer = L.box("schicht", (14, 2.02, 0.12), loc=(0, 0, 1.0 + 0.34), m=L.mat("druck", (0.05, 0.2, 0.9), 0, 0.5, emit=(0.1, 0.35, 1.0), estr=3.0, alpha=0.7))
    layer.hide_render = v != "stopp"
    c, tg = cam((3.5, -7, 3.2), (0, 0, 1.3), 45, dof=2.2)
    T = N / 12.0
    def fn(f, u):
        tt = u * T; cyc = 0.5 + 0.5 * math.sin(2 * pi * tt / 1.4)
        KK(k, f, cyc)
        if v == "a": gr = 0.05; open_ = 0.0
        elif v == "wachsen": gr = 0.05 + 0.9 * (math.floor(tt / 1.4) + min(1, (tt % 1.4) / 0.7)) / max(1, T / 1.4); open_ = cyc
        else: gr = 0.4; open_ = 0.12 * cyc
        K(crack, f, s=(1 + 2.5 * open_, 1, max(0.02, gr)), loc=(0, 0, 1.0 + 0.4 + 0.3 * (1 - max(0.02, gr)) - 0.0))
        for a_ in arrows: K(a_, f, s=(1, 1, 1) if v != "stopp" else (0.001, 0.001, 0.001))
        K(c, f, loc=lerpv((3.5, -7, 3.2), (2.5, -6, 2.6), ease(u)))
    frames(fn)

def press_frame():
    pm = L.mat("presse", (0.12, 0.2, 0.32), 0.4, 0.45)
    for x in (-9, 9): L.box(f"pholm{x}", (1.6, 2.4, 16), loc=(x, 0, 6), m=pm)
    L.box("pkopf", (20, 2.6, 2.4), loc=(0, 0, 14.2), m=pm); L.box("ptisch", (20, 3.0, 1.2), loc=(0, 0, -0.6), m=pm)
    ram = L.empty("pram", (0, 0, 9)); L.cyl("pzyl", 1.0, 6, loc=(0, 0, 3), m=STAHL).parent = ram
    L.box("pstempel", (2.4, 2.4, 0.8), loc=(0, 0, 0), m=STAHL_D).parent = ram
    return ram
def s_presse():
    """teaser: Feder fährt im Halbdunkel unter die Presse | setzen: Presse drückt dreimal | bogen: Seitenansicht Bogenhöhe"""
    v = VAR
    (dark_stage() if v == "teaser" else light_stage()); (lights_dark if v == "teaser" else lights_light)(t=(0, 0, 3), k=0.8)
    root, obs, keys = feder("pf", Lg=15, c=1.6, leaves=3, load_c=-0.2); 
    ram = press_frame()
    camd = {"teaser": ((-14, -18, 6), (-10, -16, 5), (0, 0, 3), 35), "setzen": ((12, -22, 7), (10, -20, 6), (0, 0, 3.5), 35), "bogen": ((0, -26, 3.2), (0, -24, 3.0), (0, 0, 3.0), 45)}[v]
    c, tg = cam(camd[0], camd[2], camd[3])
    T = N / 12.0
    def fn(f, u):
        tt = u * T
        if v == "teaser": K(root, f, loc=(lerp(-26, 0, ease(u / 0.8)), 0, 0.9)); K(ram, f, loc=(0, 0, 9)); lv = 0
        elif v == "setzen":
            ph = tt / (T / 3.2); lv = max(0, math.sin(pi * (ph % 1))) ** 1.5 if ph < 3 else 0
            K(root, f, loc=(0, 0, 0.9))
            K(ram, f, loc=(0, 0, 3.6 - 2.15 * lv))
        else: K(root, f, loc=(0, 0, 0.9)); K(ram, f, loc=(0, 0, 9)); lv = 0
        for kk in keys: KK(kk, f, lv)
        for o in obs:
            if "_side" in o.keys(): o.location.z = 1.6 + (-0.2 - 1.6) * lv + 0.42 + 0.065; o.keyframe_insert("location", frame=f)
        K(c, f, loc=lerpv(camd[0], camd[1], ease(u)))
    frames(fn)

def s_lack():
    """504: Feder fährt durch die Lackierung und wird schwarz"""
    dark_stage(); lights_dark(t=(0, 0, 3), k=0.9)
    m = L.mat("lackmix", (0.3, 0.31, 0.33), 1.0, 0.38); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[6].default_value = (0.3, 0.31, 0.33, 1); mix.inputs[7].default_value = (0.02, 0.02, 0.022, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    root, obs, keys = feder("lf", Lg=14, c=1.2, m=m, leaves=3)
    L.box("schiene", (60, 0.6, 0.6), loc=(0, 0, 9), m=STAHL_D)
    hooks = [L.box(f"haken{x}", (0.2, 0.2, 5.5), loc=(0, 0, 0), m=STAHL) for x in (-1, 1)]
    noz = []
    for x in (0,):
        for y in (-4, 4):
            n_ = L.cyl(f"duese{y}", 0.3, 1.4, loc=(x, y, 3), rot=(pi / 2, 0, 0), m=STAHL); noz.append(n_)
    mist = L.box("nebel", (3, 7, 6), loc=(0, 0, 3), m=L.mat("nebelm", (0.1, 0.1, 0.1), 0, 1, alpha=0.18))
    c, tg = cam((10, -20, 6), (0, 0, 3), 32)
    def fn(f, u):
        x = lerp(-18, 18, u); K(root, f, loc=(x, 0, 2.2))
        for h_, sx in zip(hooks, (-1, 1)): K(h_, f, loc=(x + sx * 5, 0, 6.4))
        KV(mix.inputs[0], f, min(1, max(0, (x + 2.0) / 9.0)))
        K(c, f, loc=lerpv((10, -20, 6), (6, -19, 5), ease(u)))
    frames(fn)

def s_pruef():
    """505: Prüfstand: Hydraulikzylinder biegt die Feder immer wieder"""
    light_stage(); lights_light(t=(0, 0, 3))
    root, obs, keys = feder("pr", Lg=15, c=1.6, leaves=3, m=LACK, load_c=-0.3); root.location = (0, 0, 2.0)
    for x in (-7.55, 7.55): L.box(f"lagerbock{x}", (1.6, 2.4, 3.2), loc=(x, 0, 2.6 - 1.6 + 1.6 + 0.48 - 1.7), m=STAHL_D)
    cylm = L.mat("hydr", (0.5, 0.1, 0.05), 0.4, 0.4)
    L.cyl("hzyl", 1.2, 5, loc=(0, 0, -2.5), m=cylm); rod = L.cyl("hstange", 0.5, 3, loc=(0, 0, 0.5), m=STAHL)
    L.box("sockel", (20, 4, 1), loc=(0, 0, -5.4), m=STAHL_D)
    c, tg = cam((12, -20, 6), (0, 0, 2.6), 35)
    T = N / 12.0
    def fn(f, u):
        tt = u * T; lv = 0.5 + 0.5 * math.sin(2 * pi * tt * 1.6)
        for kk in keys: KK(kk, f, lv)
        # Mitte wird hochgedrückt, Enden fest: Root steigt um Durchbiegung
        dz = (1.6 + 0.3) * lv; K(root, f, loc=(0, 0, 2.0 + dz))
        for o in obs:
            if "_side" in o.keys(): o.location.z = 1.6 - dz + 0.42 + 0.065; o.keyframe_insert("location", frame=f)
        K(rod, f, loc=(0, 0, 0.5 + dz))
        K(c, f, loc=lerpv((12, -20, 6), (9, -18, 5), ease(u)))
    frames(fn)

def s_luft():
    """a: Luftbalg pumpt an der Achse | lenker: Achse mit Luftbalg und kurzem Parabellenker"""
    dark_stage(); lights_dark(t=(0, 0, 4), k=1.0)
    dark = L.mat("dunkel", (0.05, 0.05, 0.055), 0.5, 0.5); rub = L.mat("gummi", (0.025, 0.025, 0.027), 0, 0.6, bump=0.2)
    L.box("rahmen", (40, 1.2, 2.6), loc=(0, 0, 13), m=dark)
    ax = L.empty("achse", (6, 0, 5.2)); L.cyl("ak", 0.9, 10, rot=(pi / 2, 0, 0), m=dark).parent = ax
    w_ = wheel("rad", 5.2, 3.0, loc=(0, -6.5, 0)); w_.parent = ax; w_.location = (0, -6.5, 0)
    for o_ in [w_] + list(w_.children_recursive): o_.hide_render = True
    lenker = strip("lenker", 1.0, t_par(0.45, 0.2, 0.2), lambda s: ((s) * 13 - 6.5, -0.6 * s * s), LACK)
    lenker.location = (0, 0, 7.0)
    L.box("lagerbock", (1.4, 1.4, 5), loc=(-6.5, 0, 10.0), m=dark)
    bag = L.lathe("balg", [(0.0, 0), (2.0, 0), (2.4, 0.6), (2.6, 1.6), (2.4, 2.6), (2.0, 3.2), (0, 3.2)], 48, rub)
    bag.location = (8.5, 0, 7.4); L.smooth(bag)
    L.cyl("balgteller", 1.8, 0.4, loc=(8.5, 0, 10.8), m=dark)
    c, tg = cam((10, -22, 8), (2, 0, 7.5), 35) if VAR == "lenker" else cam((16, -14, 9), (8, 0, 8.5), 40, dof=3)
    def fn(f, u):
        tt = u * N / 12; p = 0.5 + 0.5 * math.sin(2 * pi * tt / 1.6) if VAR == "a" else 0.5 + 0.2 * math.sin(2 * pi * tt / 2.0)
        K(bag, f, s=(1.0 + 0.06 * p, 1.0 + 0.06 * p, 0.85 + 0.25 * p))
        K(ax, f, loc=(6, 0, 5.2 - 0.4 * (p - 0.5)))
        K(lenker, f, rot=(0, 0.04 * (p - 0.5), 0))
        K(c, f, loc=lerpv(tuple(c.location), tuple(c.location), 0))
    frames(fn)

def s_gfk():
    """605: weiß-grünliche Kunststoff-Feder dreht sich ins Licht"""
    dark_stage(); lights_dark(t=(0, 0, 2), k=1.0)
    gm = L.mat("gfk", (0.36, 0.42, 0.32), 0, 0.35, trans=0.0, bump=0.04)
    root, obs, keys = feder("gf", c=1.2, leaves=1, m=gm, eyes=False, bolt=False, tc=0.5, te=0.25); root.location = (0, 0, 2)
    for sg in (-1, 1): L.box(f"endst{sg}", (1.0, 1.0, 0.7), loc=(sg * 7.4, 0, 3.4), m=STAHL)
    sweep = L.area("sweep", (-14, -8, 6), 3, 900, target=(0, 0, 2))
    c, tg = cam((0, -19, 4), (0, 0, 2.6), 42)
    def fn(f, u): K(root, f, rot=(0, 0, -0.3 + 0.6 * u)); K(sweep, f, loc=(lerp(-14, 14, u), -8, 6)); K(c, f, loc=lerpv((0, -19, 4), (0, -16, 3.4), ease(u)))
    frames(fn)

def s_quer():
    """606: schematischer Sportwagen von unten, Querblattfeder leuchtet quer über der Hinterachse"""
    dark_stage(); lights_dark(t=(0, 0, 2), k=1.0)
    bm = L.mat("karosse", (0.15, 0.16, 0.18), 0.6, 0.3, alpha=0.35)
    body = L.box("karosserie", (44, 19, 6), loc=(0, 0, 6), m=bm)
    for x in (-15, 14):
        for y in (-8.5, 8.5): wheel(f"rad{x}{y}", 3.3, 2.6, loc=(x, y, 3.3))
        L.cyl(f"achse{x}", 0.4, 17, loc=(x, 0, 3.3), rot=(pi / 2, 0, 0), m=STAHL_D)
    gm = L.mat("gfkq", (0.72, 0.78, 0.66), 0, 0.3, emit=(1, .4, .08), estr=0.0)
    q = strip("querfeder", 0.8, t_par(0.35, 0.18), lambda s: ((s - .5) * 16, 0.6 * (2 * (s - .5)) ** 2), gm)
    q.location = (-15, 0, 4.4); q.rotation_euler = (0, 0, pi / 2)
    c, tg = cam((-40, -26, 2.0), (-12, 0, 4), 35)
    def fn(f, u): KV(estr(gm), f, 3 * ease((u - 0.2) / 0.3)); K(c, f, loc=lerpv((-40, -26, 2.0), (-34, -22, 1.4), ease(u)))
    frames(fn)

def s_messer():
    """607: altes Federstück glüht, wird zur Messerklinge (Überblendung)"""
    dark_stage(); lights_dark(t=(0, 0, 1), k=0.9)
    m = glowsteel(); piece = L.box("stueck", (6, 0.9, 0.25), loc=(0, 0, 1.2), m=m)
    bl = L.mat("klinge", (0.6, 0.6, 0.63), 1, 0.15)
    blade = strip("klinge", 0.04, lambda s: 0.25 * (1 - s) ** 0.3 + 0.01, lambda s: ((s - .5) * 6, 0.6 * s * s), bl, n=60)
    blade.rotation_euler = (pi / 2, 0, 0); blade.location = (0, 0, 1.4)
    grip = L.box("griff", (2.4, 0.4, 0.8), loc=(-4.1, 0, 1.4), m=L.mat("holzgriff", (0.2, 0.1, 0.04), 0, 0.5))
    anv = L.box("amboss", (5, 2.4, 1.4), loc=(0, 0, 0.35), m=STAHL_D)
    c, tg = cam((3, -8, 3.4), (0, 0, 1.3), 45, dof=2.5)
    def fn(f, u):
        p = ease((u - 0.35) / 0.3)
        KV(estr(m), f, 2.5 * (1 - p)); K(piece, f, s=(1, 1, max(0.001, 1 - p))); K(blade, f, s=(1, max(0.001, p), 1)); K(grip, f, s=max(0.001, p))
        K(c, f, loc=lerpv((3, -8, 3.4), (2, -7, 2.8), ease(u)))
    frames(fn)

def s_bg():
    if VAR == "hell":
        light_stage(); root, obs, keys = feder("bgf", c=1.2); root.location = (0, 0, 2); lights_light(t=(0, 0, 2)); c, tg = cam((10, -22, 6), (0, 0, 2), 40, dof=1.2)
    else:
        L.hall(dark=True); root, obs, keys = feder("bgf", c=1.2); root.location = (0, 0, 2); lights_dark(t=(0, 0, 2)); c, tg = cam((-10, -22, 6), (0, 0, 2), 40, dof=1.0)

def s_thumb():
    dark_stage()
    m = glowsteel("thumbglut", (0.2, 0.19, 0.19))
    root, obs, keys = feder("th", c=1.8, m=m, leaves=3); root.location = (0, 0, 2)
    KV(estr(m), 1, 2.2 if VAR != "b" else 0.0)
    if VAR == "b": [L.setmat(o, LACK) for o in obs]
    L.area("rim", (-10, 10, 8), 6, 4000, col=(1, .45, .15), target=(0, 0, 2)); L.area("rim2", (10, 10, 5), 5, 2500, col=(.5, .65, 1), target=(0, 0, 2))
    L.point("glut", (0, -2, 5), 1500, col=(1, .4, .1), r=2)
    if VAR == "c":
        bs = balls(120, r=0.06); rng = random.Random(4)
        for b in bs: b.location = (rng.uniform(-6, 6), rng.uniform(-1, 1), rng.uniform(2.5, 9))
    c, tg = cam((6, -15, 5), (-1.5, 0, 2.6), 45)

S = {k[2:]: v for k, v in globals().items() if k.startswith("s_") and callable(v)}
S[SCN]()
all_linear()
sc.frame_start, sc.frame_end = 1, N
sc.render.resolution_x, sc.render.resolution_y = (1280, 720) if SCN == "thumb" else (1920, 1080) if STILL else (960, 540)
if STILL: sc.cycles.samples = 48
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.06
if not STILL: sc.cycles.samples = int(os.environ.get("MW_SAMPLES", "5"))
sc.cycles.max_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.transparent_max_bounces = 4
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.blur_glossy = 1.0
try: sc.cycles.denoising_prefilter = "FAST"
except Exception: pass
sc.render.motion_blur_shutter = 0.5
os.makedirs(OUT, exist_ok=True)
sc.render.filepath = OUT + "/f_"
if len(sys.argv) > 6:
    f = int(sys.argv[6]); sc.frame_set(f); sc.render.filepath = OUT + f"/test_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    if os.environ.get("MW_RANGE"):
        a_, b_ = os.environ["MW_RANGE"].split("-"); sc.frame_start, sc.frame_end = int(a_), int(b_)
    bpy.ops.render.render(animation=True)
