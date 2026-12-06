"""Meisterwerk 007 – Fehmarnbelt-Tunnel: alle 3D-Szenen. Aufruf: python3 scenes.py <szene> <variante> <outdir> <frames> [still] [testframe]
Maßstab: 1 Blender-Einheit = 1 m. Standardelement 217 × 42 × 9 m, Achse entlang X. Unterwasser: Schotterbett-Oberkante z = 0,
Grabenrand z = 12, Meeresoberfläche z = 40. Übersicht (modell): Tunnel entlang Y von −9000 (Fehmarn) bis +9000 (Lolland)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import lib3d as L
SCN, VAR, OUT, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
STILL = len(sys.argv) > 5 and sys.argv[5] == "still"
sc = L.reset()
pi = math.pi

# ---------- Materialien ----------
ORANGE = (1.0, 0.16, 0.01)
def M(name, col, metal=0.0, rough=0.5, **kw): return L.mat(name, col, metal, rough, **kw)
BETON = None
BETON_N = M("beton_n", (0.36, 0.36, 0.35), 0, 0.9, bump=0.15)
FUGE = M("fugenband", (0.05, 0.05, 0.05), 0, 0.6)
STAHL = M("stahl", (0.55, 0.56, 0.6), 1.0, 0.3)
STAHL_D = M("stahl_d", (0.14, 0.14, 0.15), 0.9, 0.4)
GELB = M("gelb", (0.95, 0.62, 0.04), 0.2, 0.4)
ROT = M("rot", (0.55, 0.06, 0.04), 0.1, 0.45)
WEISS = M("weiss", (0.85, 0.86, 0.87), 0, 0.45)
GUMMI = M("gummi", (0.02, 0.02, 0.02), 0, 0.55)
SAND = M("sand", (0.46, 0.40, 0.30), 0, 0.95, bump=0.4)
SCHLICK = M("schlick", (0.16, 0.13, 0.10), 0, 0.7, bump=0.5)
KIES = M("kies", (0.30, 0.30, 0.29), 0, 0.95, bump=1.2)
STEIN = M("stein", (0.26, 0.25, 0.24), 0, 0.9, bump=1.5)
HOLZ = M("holz", (0.22, 0.14, 0.08), 0, 0.85, bump=0.6)
GRAS = M("gras", (0.16, 0.22, 0.10), 0, 0.95, bump=0.3)
FIGUR = M("figur", (0.55, 0.55, 0.57), 0, 0.6)
GHOST = M("ghost", (0.6, 0.75, 1.0), 0, 0.2, emit=(0.5, 0.7, 1.0), estr=0.8, alpha=0.18)
GLOW = M("glow", (1, 0.4, 0.1), 0, 0.4, emit=ORANGE, estr=6.0)
GLOW_W = M("glow_w", (1, 1, 1), 0, 0.4, emit=(1, 0.95, 0.85), estr=8.0)
GLOW_B = M("glow_b", (0.3, 0.6, 1), 0, 0.4, emit=(0.3, 0.6, 1.0), estr=4.0)
WASSER_T0 = M("wasser_t", (0.05, 0.25, 0.3), 0, 0.05, alpha=0.35)

def water_mat(name="wasser", col=(0.006, 0.030, 0.036), ripple=0.35):
    """Ostsee-Wasser: dunkel, spiegelnd, mit zwei Lagen Kräuselung (Bump) in Weltkoordinaten."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.09; b.inputs["IOR"].default_value = 1.33
    b.inputs["Specular IOR Level"].default_value = 0.6
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.06; n1.inputs["Detail"].default_value = 4
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 0.6; n2.inputs["Detail"].default_value = 3
    nt.links.new(geo.outputs["Position"], n1.inputs["Vector"]); nt.links.new(geo.outputs["Position"], n2.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(n1.outputs["Fac"], ad.inputs[0])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 0.35; nt.links.new(n2.outputs["Fac"], mu.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = ripple; bp.inputs["Distance"].default_value = 0.6
    nt.links.new(ad.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m
def tex_mat(name, col, var=0.25, rough=0.85, scale=0.15, bump=0.25, metal=0.0):
    """Material mit Farbvariation (Flecken, Schlieren) – gegen die glatte Bauklotz-Optik."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    e[0].position = 0.3; e[0].color = (col[0] * (1 - var), col[1] * (1 - var), col[2] * (1 - var), 1)
    e[1].position = 0.75; e[1].color = (min(1, col[0] * (1 + var)), min(1, col[1] * (1 + var)), min(1, col[2] * (1 + var)), 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if bump:
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.0; n2.inputs["Detail"].default_value = 10
        nt.links.new(geo.outputs["Position"], n2.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; nt.links.new(n2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m
BETON = tex_mat("beton", (0.50, 0.49, 0.47), 0.18, 0.85, 0.08, 0.15)
SAND = tex_mat("sand", (0.30, 0.27, 0.20), 0.35, 0.95, 0.03, 0.5)
SCHLICK = tex_mat("schlick", (0.13, 0.11, 0.08), 0.4, 0.7, 0.2, 0.6)
KIES = tex_mat("kies", (0.27, 0.27, 0.26), 0.45, 0.95, 1.5, 1.2)
GRAS = tex_mat("gras", (0.13, 0.19, 0.08), 0.45, 0.95, 0.004, 0.3)
def ghostmat(name, col=(1.0, 0.45, 0.15), a=0.22, e=0.7):
    return M(name, col, 0, 0.3, emit=col, estr=e, alpha=a)
def alpha(m): return m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
def estr(m): return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]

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
def seg(u, a, b): return clamp((u - a) / (b - a))
def frames(fn):
    for f in range(1, N + 1): fn(f, (f - 1) / max(N - 1, 1))
def cam(loc, tgt, lens=35, dof=None):
    c, tg = L.camera(loc, tgt, lens); c.data.clip_end = 60000; c.data.clip_start = 0.1
    if dof: c.data.dof.use_dof = True; c.data.dof.focus_object = tg; c.data.dof.aperture_fstop = dof
    return c, tg
def campath(c, tg, p0, p1, t0=None, t1=None, e=True):
    """Kamera (und Ziel) linear/eased von p0 nach p1 über alle Frames."""
    def fn(f, u):
        w = ease(u) if e else u
        K(c, f, loc=lerpv(p0, p1, w))
        if t0 is not None: K(tg, f, loc=lerpv(t0, t1, w))
    frames(fn)
def parent(ch, root):
    for o in ch: o.parent = root
    return root
def figur(loc, h=1.75, m=FIGUR, root=None):
    s = h / 1.75; x, y, z = loc; obs = []
    obs.append(L.cyl("bein1", 0.07 * s, 0.85 * s, loc=(x - 0.1 * s, y, z + 0.425 * s), m=m, verts=10))
    obs.append(L.cyl("bein2", 0.07 * s, 0.85 * s, loc=(x + 0.1 * s, y, z + 0.425 * s), m=m, verts=10))
    obs.append(L.cyl("rumpf", 0.18 * s, 0.65 * s, loc=(x, y, z + 1.17 * s), m=m, verts=14))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12 * s, location=(x, y, z + 1.62 * s), segments=14, ring_count=7); o = bpy.context.active_object; L.setmat(o, m); obs.append(o)
    if root is not None:
        for o in obs: o.parent = root
    return obs
def arrow(name, loc, d, length=8.0, r=0.6, m=GLOW):
    """Pfeil in Richtung d (Vektor), Spitze am Ende."""
    root = L.empty(name, loc); dv = Vector(d).normalized()
    sh = L.cyl(name + "_s", r * 0.45, length * 0.7, loc=(0, 0, length * 0.35), m=m, verts=12); sh.parent = root
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0, depth=length * 0.3, location=(0, 0, length * 0.85), vertices=16)
    co = bpy.context.active_object; L.setmat(co, m); co.parent = root
    root.rotation_mode = "QUATERNION"; root.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dv)
    return root

# ---------- Welt ----------
SKY = {}
def sky(elev=4.0, rot=230.0, strength=0.35, sun=3.0, clouds=None):
    w = sc.world; nt = w.node_tree; bg = nt.nodes["Background"]
    sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = "MULTIPLE_SCATTERING"
    sk.sun_elevation = math.radians(elev); sk.sun_rotation = math.radians(rot); sk.sun_disc = True
    try: sk.altitude = 50.0
    except Exception: pass
    nt.links.new(sk.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = sun; ld.angle = math.radians(0.8)
    if elev < 12: ld.color = (1.0, 0.55 + 0.03 * max(elev, 0), 0.3 + 0.04 * max(elev, 0))
    so = L.link(bpy.data.objects.new("sun", ld)); so.rotation_euler = (pi / 2 - math.radians(max(elev, 1)), 0, math.radians(rot) + pi / 2)
    SKY.update(node=sk, bg=bg, sun=so, ld=ld)
    sc.view_settings.exposure = -2.0 if elev > 40 else -1.6 if elev > 15 else -0.9 if elev > 6 else 0.0
    return sk
def grey_sky(strength=0.9):
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.30, 0.33, 0.36, 1); bg.inputs["Strength"].default_value = strength
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = 0.8; ld.angle = math.radians(15); ld.color = (0.85, 0.9, 1.0)
    so = L.link(bpy.data.objects.new("sun", ld)); so.rotation_euler = (0.6, 0, 1.0)
WAVE = {}
def sea(size=2400, amp=0.9, scale=14.0, res=300, z=0.0, m=None, rough=False):
    """Meer: feines Gitter mit Displace (Dünung) + Bump-Kräuselung im Material, dazu eine flache Fläche bis zum Horizont."""
    wm = m or water_mat()
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res, y_subdivisions=res, size=size, location=(0, 0, z)); ob = bpy.context.active_object; ob.name = "meer"
    tx = bpy.data.textures.new("wellen", "CLOUDS"); tx.noise_scale = scale; tx.noise_depth = 2
    e = L.empty("wellen_e", (0, 0, 0)); md = ob.modifiers.new("d", "DISPLACE"); md.texture = tx; md.strength = amp * (2.2 if rough else 1.0)
    md.texture_coords = "OBJECT"; md.texture_coords_object = e; md.mid_level = 0.5
    L.setmat(ob, wm); [setattr(p, "use_smooth", True) for p in ob.data.polygons]
    R_ = 40000.0; e2 = size / 2 - 10
    for nm, sx, sy, lx, ly in (("n", 2 * R_, R_ - e2, 0, (R_ + e2) / 2), ("s", 2 * R_, R_ - e2, 0, -(R_ + e2) / 2),
                               ("o", R_ - e2, 2 * e2, (R_ + e2) / 2, 0), ("w", R_ - e2, 2 * e2, -(R_ + e2) / 2, 0)):
        L.box("meer_fern_" + nm, (sx, sy, 0.1), loc=(lx, ly, z - 0.25), m=wm)
    WAVE.update(e=e, ob=ob)
    return ob, e
def waves(f, u, speed=1.0):
    if "e" in WAVE: K(WAVE["e"], f, loc=(u * 18 * speed * max(N, 24) / 60, u * 7 * speed * max(N, 24) / 60, 0))
def fog(col=(0.02, 0.11, 0.12), start=5.0, depth=160.0, power=1.0):
    """Unterwasser-Trübung per Mist-Pass im Compositor (billig statt Volumen)."""
    vl = sc.view_layers[0]; vl.use_pass_mist = True
    w = sc.world; w.mist_settings.start = start; w.mist_settings.depth = depth; w.mist_settings.falloff = "QUADRATIC" if power > 1 else "LINEAR"
    ng = bpy.data.node_groups.new("comp", "CompositorNodeTree"); sc.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers"); mx = ng.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["B"].default_value = (*col, 1)
    out = ng.nodes.new("NodeGroupOutput")
    ng.links.new(rl.outputs["Mist"], mx.inputs["Factor"]); ng.links.new(rl.outputs["Image"], mx.inputs["A"]); ng.links.new(mx.outputs["Result"], out.inputs[0])
def underwater(col=(0.010, 0.050, 0.058), depth=150.0, light=1.0):
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (*col, 1); bg.inputs["Strength"].default_value = 1.0
    ld = bpy.data.lights.new("oben", "SUN"); ld.energy = 3.0 * light; ld.angle = math.radians(6); ld.color = (0.6, 0.9, 0.85)
    so = L.link(bpy.data.objects.new("oben", ld)); so.rotation_euler = (0.35, 0.15, 0.4)
    L.area("fill", (0, -80, 60), 80, 4000 * light, col=(0.35, 0.65, 0.7), target=(0, 0, 0))
    fog(col, 4.0, depth)
    sc.view_settings.exposure = 0.0; sc.view_settings.look = "AgX - High Contrast"

# ---------- Bauteile ----------
EL_L, EL_B, EL_H = 217.0, 42.0, 9.0
# Querlage (y) der Wände: Außenwand, Straße, Wand, Straße, Wand, Gang, Wand, Bahn, Wand, Bahn, Außenwand
TUBES = [("strasse", 11.2), ("strasse", 11.2), ("gang", 2.4), ("bahn", 6.4), ("bahn", 6.4)]
WALL = (EL_B - sum(w for _, w in TUBES)) / 6.0
def tube_spans():
    y = -EL_B / 2 + WALL; out = []
    for kind, w in TUBES:
        out.append((kind, y, y + w)); y += w + WALL
    return out
class Element:
    """Tunnelelement als Gruppe: Boden, Decke, Wände je Segment (Fugen dazwischen), optional Stirnschotte und GINA-Dichtung."""
    def __init__(s, name, loc=(0, 0, 0), L_=EL_L, nseg=9, B=EL_B, H=EL_H, m=BETON, bulk=False, gina=False, simple=False, gap=0.25, under=0.0):
        s.root = L.empty(name, loc); s.L = L_; s.B = B; s.H = H; s.parts = {"roof": [], "floor": [], "walls": [], "bulk": [], "gina": [], "inner": []}
        fac = B / EL_B
        if simple:
            o = L.box(name + "_b", (L_, B, H), loc=(0, 0, H / 2), m=m); o.parent = s.root; s.parts["roof"].append(o); return
        sl = L_ / nseg; t = 1.1
        for k in range(nseg):
            x = -L_ / 2 + sl * (k + 0.5); w = sl - gap
            for nm, sz, lc in (("floor", (w, B, t), (x, 0, t / 2)), ("roof", (w, B, t), (x, 0, H - t / 2))):
                o = L.box(f"{name}_{nm}{k}", sz, loc=lc, m=m); o.parent = s.root; s.parts[nm].append(o)
            ys = [-B / 2 + WALL * fac / 2]; yy = -B / 2 + WALL * fac
            for _, wtube in TUBES: yy += wtube * fac; ys.append(yy + WALL * fac / 2); yy += WALL * fac
            for j, y in enumerate(ys):
                o = L.box(f"{name}_w{k}_{j}", (w, WALL * fac, H - 2 * t), loc=(x, y, H / 2), m=m); o.parent = s.root; s.parts["walls"].append(o)
            band = L.box(f"{name}_fb{k}", (gap * 0.9, B - 0.4, H - 0.4), loc=(x + sl / 2, 0, H / 2), m=FUGE); band.parent = s.root
        if under > 0:  # Untergeschoss des Spezialelements
            o = L.box(name + "_ug", (L_ - 0.4, B, under), loc=(0, 0, -under / 2), m=m); o.parent = s.root; s.parts["floor"].append(o)
        if bulk:
            for sx in (-1, 1):
                p = L.box(f"{name}_sch{sx}", (0.5, B - 1.2, H - 1.2), loc=(sx * (L_ / 2 - 0.6), 0, H / 2), m=STAHL_D); p.parent = s.root; s.parts["bulk"].append(p)
                for r in range(5):
                    rb = L.box(f"{name}_ri{sx}{r}", (0.6, 0.35, H - 1.6), loc=(sx * (L_ / 2 - 0.25), -B / 2 + 4 + r * (B - 8) / 4, H / 2), m=STAHL_D); rb.parent = s.root; s.parts["bulk"].append(rb)
        if gina:
            gx = L_ / 2 + 0.35; th = 0.7
            for nm, sz, lc in (("o", (th, B - 0.6, th), (gx, 0, H - 0.6)), ("u", (th, B - 0.6, th), (gx, 0, 0.6)),
                               ("l", (th, th, H - 1.2), (gx, -B / 2 + 0.6, H / 2)), ("r", (th, th, H - 1.2), (gx, B / 2 - 0.6, H / 2))):
                o = L.box(f"{name}_gina{nm}", sz, loc=lc, m=GUMMI); o.parent = s.root; s.parts["gina"].append(o)
                bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.3; bv.segments = 4
def tug(name, loc, rot=0.0, scale=1.0):
    root = L.empty(name, loc); root.rotation_euler = (0, 0, rot)
    hull = L.box(name + "_h", (30, 11, 4), loc=(0, 0, 0.6), m=ROT); bv = hull.modifiers.new("bv", "BEVEL"); bv.width = 2.5; bv.segments = 3
    for nm, sz, lc, m in (("_d", (28, 10, 1.0), (0.5, 0, 2.9), STAHL_D), ("_k", (8, 7, 5), (4, 0, 5.8), WEISS), ("_b", (5, 6.5, 2.5), (4.5, 0, 9.4), WEISS),
                          ("_m", (0.6, 0.6, 6), (4, 0, 13), STAHL_D)):
        o = L.box(name + nm, sz, loc=lc, m=m); o.parent = root
    hull.parent = root; root.scale = (scale,) * 3
    return root
def tow(a, b, r=0.18):
    """Schleppleine zwischen zwei Punkten (statisch)."""
    av, bv_ = Vector(a), Vector(b); d = bv_ - av
    c = L.cyl("leine", r, d.length, loc=(av + bv_) / 2, m=STAHL_D, verts=6)
    c.rotation_mode = "QUATERNION"; c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); return c
def pontoon(name, loc, B=60.0):
    """IVY-Absenkponton: Plattform quer über dem Elementende, 4 Windentürme, Seile nach unten."""
    root = L.empty(name, loc)
    for nm, sz, lc, m in (("_deck", (16, B, 3.0), (0, 0, 1.0), GELB), ("_h1", (16, 8, 5), (0, -B / 2 + 4, -0.8), GELB), ("_h2", (16, 8, 5), (0, B / 2 - 4, -0.8), GELB),
                          ("_hut", (6, 8, 5), (3, B / 2 - 10, 5), WEISS)):
        o = L.box(name + nm, sz, loc=lc, m=m); o.parent = root
    winches = []
    for i, (dx, dy) in enumerate([(-4, -16), (4, -16), (-4, 16), (4, 16)]):
        t = L.box(f"{name}_t{i}", (2.5, 2.5, 6), loc=(dx, dy, 5.5), m=STAHL_D); t.parent = root
        dr = L.cyl(f"{name}_dr{i}", 1.2, 3.0, loc=(dx, dy, 3.6), rot=(pi / 2, 0, 0), m=STAHL, verts=20); dr.parent = root; winches.append(dr)
    return root, winches
def cables(pont_loc, el, n=4, length=4.0, name="seil"):
    out = []
    for i, (dx, dy) in enumerate([(-4, -16), (4, -16), (-4, 16), (4, 16)][:n]):
        c = L.cyl(f"{name}{i}", 0.25, 1.0, loc=(pont_loc[0] + dx, pont_loc[1] + dy, 0), m=STAHL, verts=6); out.append(c)
    return out
def set_cables(cs, f, pont_loc, top_z, bot_z):
    for c, (dx, dy) in zip(cs, [(-4, -16), (4, -16), (-4, 16), (4, 16)]):
        ln = max(top_z - bot_z, 0.1); K(c, f, loc=(pont_loc[0] + dx, pont_loc[1] + dy, (top_z + bot_z) / 2), s=(1, 1, ln))
def ferry(name, loc, rot=0.0):
    root = L.empty(name, loc); root.rotation_euler = (0, 0, rot)
    for nm, sz, lc, m in (("_h", (142, 25, 8), (0, 0, 1), WEISS), ("_r", (142, 25.4, 2.2), (0, 0, -2.2), STAHL_D), ("_d1", (120, 24, 6), (-4, 0, 8), WEISS),
                          ("_d2", (70, 22, 5), (-10, 0, 13.5), WEISS), ("_br", (14, 24, 4), (30, 0, 17), STAHL_D), ("_sch", (8, 6, 9), (-30, 0, 20), STAHL_D)):
        o = L.box(name + nm, sz, loc=lc, m=m); o.parent = root
    win = M("fenster_f", (0.05, 0.06, 0.08), 0.3, 0.1, emit=(1, 0.8, 0.55), estr=1.2)
    o = L.box(name + "_win", (110, 24.2, 1.0), loc=(-4, 0, 9.5), m=win); o.parent = root
    return root
def land(name, x0, x1, y0, y1, h=4.0, m=GRAS, z=0.0):
    return L.box(name, (abs(x1 - x0), abs(y1 - y0), h), loc=((x0 + x1) / 2, (y0 + y1) / 2, z + h / 2 - 2), m=m)
def trench_world(length=1400, depth=12.0, width=100.0, seabed=SAND, with_bed=True):
    """Graben am Meeresgrund (x = Tunnelachse): Sohle z=0 (Schotterbett), Böschungen bis z=depth."""
    w2 = width / 2
    bed = L.box("sohle", (length, width * 0.75, 1.0), loc=(0, 0, -0.5), m=KIES if with_bed else seabed)
    for s in (-1, 1):
        pts = [(s * w2 * 0.38, 0.0), (s * w2, depth), (s * 1500, depth), (s * 1500, -2), (s * w2 * 0.38, -2)]
        bm = bmesh.new(); vs = [bm.verts.new((-length / 2, y, z)) for y, z in pts]; fc = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[fc]); top = [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=top, vec=(length, 0, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("bank"); bm.to_mesh(me); bm.free(); ob = L.link(bpy.data.objects.new("bank", me)); L.setmat(ob, seabed)
        sub = ob.modifiers.new("s", "SUBSURF"); sub.levels = 0
    # Steine/Unebenheiten am Rand
    rng = random.Random(5)
    for i in range(60):
        x = rng.uniform(-length / 2, length / 2); y = rng.choice((-1, 1)) * rng.uniform(w2 * 0.6, w2 * 1.6)
        z = depth if abs(y) > w2 else (abs(y) - w2 * 0.38) / (w2 * 0.62) * depth
        bpy.ops.mesh.primitive_ico_sphere_add(radius=rng.uniform(0.4, 1.8), subdivisions=1, location=(x, y, z)); o = bpy.context.active_object; L.setmat(o, STEIN)
        o.scale = (1, rng.uniform(0.6, 1.2), rng.uniform(0.4, 0.8))
def surface_from_below(z=40.0):
    """Wasseroberfläche von unten: flache, leuchtende Fläche mit Kräuselung im Material (billig)."""
    m = water_mat("oberflaeche", (0.2, 0.5, 0.5), ripple=0.8)
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (0.35, 0.75, 0.7, 1); b.inputs["Emission Strength"].default_value = 0.9
    return L.box("oberflaeche", (6000, 6000, 0.1), loc=(0, 0, z), m=m)

# =====================================================================================
# Szenen
# =====================================================================================
# ---------------- meer: Element auf der Ostsee ----------------
def s_meer():
    v = VAR
    if v == "final":
        return s_unter_final()
    if v == "sturm": grey_sky(0.7)
    elif v in ("hook", "rahmen", "belt"): sky(1.2, 235, 0.45, 2.6)
    elif v in ("warten",): sky(9, 210, 0.35, 3.0)
    else: sky(6, 225, 0.4, 3.0)
    ob, we = sea(amp=0.9 if v != "sturm" else 1.6, rough=(v == "sturm"))
    draft = 8.0
    spez = v == "warten"
    el = Element("el", (0, 0, -draft), L_=39 if spez else EL_L, nseg=2 if spez else 9, B=47 if spez else EL_B, H=13 if spez else EL_H,
                 bulk=True, gina=True, under=0.0)
    if spez: el.root.location = (0, 0, -12)
    pts = []
    if v in ("hafen", "schlepp", "schlepp2", "warten", "hook", "rahmen", "belt"):
        # Hafen/Küste im Hintergrund: Fabrikhallen und Kaimauer
        if v in ("hafen", "schlepp2", "warten"):
            for i in range(3):
                L.box(f"halle{i}", (300, 100, 38), loc=(-120 + i * 60, 260 + i * 115, 19), m=M(f"hw{i}", (0.42, 0.44, 0.47), 0.4, 0.5))
            L.box("kai", (1200, 30, 8), loc=(0, 140, 1), m=BETON_N); land("ufer", -1500, 1500, 150, 1200, 6, GRAS)
            for i in range(6):
                L.box(f"lm{i}", (2, 2, 30), loc=(-300 + i * 120, 128, 15), m=STAHL_D); L.point(f"ll{i}", (-300 + i * 120, 125, 30), 4000, col=(1, .8, .5), r=2)
        elif v in ("hook", "rahmen", "belt"):
            land("kueste", -6000, 6000, 2600, 4000, 12, GRAS)
    tugs = []
    if v in ("schlepp", "schlepp2", "hafen", "hook", "rahmen", "belt"):
        spots = [(-170, -30, 0.25), (-170, 30, -0.25), (-160, 0, 0.0), (150, -60, 2.2), (150, 60, -2.2)]
        for i, (x, y, r) in enumerate(spots):
            if v == "hafen" and i > 1: continue
            t = tug(f"tug{i}", (x, y, 0), r + (pi if x > 0 else 0)); tugs.append(t)
    pons = []
    if v in ("ivy", "winden", "belt", "ballast", "sinkt", "sturm", "hook", "rahmen", "schlepp"):
        for sx in (-1, 1):
            p, wn = pontoon(f"ivy{sx}", (sx * (EL_L / 2 - 10), 0, 0)); pons.append((p, wn))
    sink = {"sinkt": (-draft, -26.0), "ballast": (-draft, -8.6)}.get(v)
    cabs = []
    if v in ("winden", "sinkt", "sturm", "belt", "hook", "rahmen", "ballast"):
        for p, wn in pons: cabs.append((p.location.copy(), cables(p.location, el)))
    gl = None
    if v == "ballast":
        gm = ghostmat("elg", (0.7, 0.85, 1.0), 0.25, 0.4)
        for parts in el.parts.values():
            for o in parts: L.setmat(o, gm)
        gl = []
        for kind, a, b in tube_spans():
            if kind == "gang": continue
            o = L.box("ballast", (EL_L - 4, (b - a) - 0.4, 1.0), loc=(0, (a + b) / 2, 1.1), m=GLOW); o.parent = el.root; gl.append(o)
        ob.data.materials[0] = WASSER_T if False else ob.data.materials[0]
        alpha(ob.data.materials[0]).default_value = 0.55
    # Kamera je Variante
    if v in ("hook", "rahmen"):
        if v == "hook":
            c, tg = cam((-170, -80, 7.0), (-30, 0, 1.0), 30); P0, P1 = ((-170, -80, 7.0), (-135, -62, 5.0))
        else:
            c, tg = cam((170, -85, 7.0), (30, 0, 1.0), 30); P0, P1 = ((170, -85, 7.0), (140, -68, 5.5))
    elif v in ("schlepp", "schlepp2"):
        c, tg = cam((-520, -380, 260), (-40, 0, 0), 30); P0, P1 = ((-520, -380, 260), (-460, -300, 220))
    elif v == "hafen":
        c, tg = cam((-260, -260, 60), (0, 60, 0), 28); P0, P1 = ((-260, -260, 60), (-220, -230, 50))
    elif v == "ivy":
        c, tg = cam((60, -120, 30), (EL_L / 2 - 10, 0, 2), 30); P0, P1 = ((60, -120, 30), (90, -95, 22))
    elif v == "winden":
        c, tg = cam((EL_L / 2 - 30, -36, 12), (EL_L / 2 - 10, -16, 4), 40, dof=2.8); P0, P1 = ((EL_L / 2 - 30, -36, 12), (EL_L / 2 - 24, -30, 10))
    elif v == "belt":
        c, tg = cam((-420, -520, 60), (0, 0, 0), 32); P0, P1 = ((-420, -520, 60), (-360, -470, 52))
    elif v == "ballast":
        c, tg = cam((-150, -210, 40), (0, 0, -4), 32); P0, P1 = ((-150, -210, 40), (-120, -190, 30))
    elif v == "sinkt":
        c, tg = cam((-200, -230, 50), (0, 0, -6), 30); P0, P1 = ((-200, -230, 50), (-180, -200, 36))
    elif v == "sturm":
        c, tg = cam((-260, -220, 20), (0, 0, 2), 32); P0, P1 = ((-260, -220, 20), (-230, -200, 18))
    elif v == "warten":
        c, tg = cam((-80, -95, 14), (0, 20, 2), 30); P0, P1 = ((-80, -95, 14), (-68, -86, 12))
    else:
        c, tg = cam((-200, -200, 60), (0, 0, 0), 30); P0, P1 = ((-200, -200, 60), (-180, -180, 50))
    drift = 30.0 if v in ("schlepp", "schlepp2", "belt") else 6.0
    def fn(f, u):
        waves(f, u, 2.0 if v == "sturm" else 1.0)
        w = ease(u)
        K(c, f, loc=lerpv(P0, P1, w))
        dx = drift * u
        base = el.root.location
        z = -draft
        if sink: z = lerp(sink[0], sink[1], ease(seg(u, 0.1, 1.0)))
        if v == "warten": z = -12
        roll = 0.012 * math.sin(u * 9) if v != "sturm" else 0.03 * math.sin(u * 14)
        K(el.root, f, loc=(dx, 0, z + (0.15 * math.sin(u * 7) if not sink else 0)), rot=(roll, 0.004 * math.sin(u * 5), 0))
        for i, t in enumerate(tugs):
            x0, y0, z0 = t.location
            K(t, f, loc=(t["x0"] + dx if "x0" in t else x0 + dx, y0, 0.3 * math.sin(u * 8 + i)), rot=(0.03 * math.sin(u * 9 + i), 0, t.rotation_euler.z))
        for (p, wn), sx in zip(pons, (-1, 1)):
            pz = 0.2 * math.sin(u * 8 + sx) if v != "sturm" else 1.0 * math.sin(u * 12 + sx)
            K(p, f, loc=(sx * (EL_L / 2 - 10) + dx, 0, pz), rot=(0.02 * math.sin(u * 10 + sx) * (3 if v == "sturm" else 1), 0, 0))
            for d_ in wn: K(d_, f, rot=(pi / 2, u * (14 if v in ("winden", "sinkt") else 2), 0))
        for (pl, cs), sx in zip(cabs, (-1, 1)):
            set_cables(cs, f, (sx * (EL_L / 2 - 10) + dx, 0), 3.0, z + EL_H)
        if gl:
            for o in gl: K(o, f, s=(1, 1, 0.05 + 0.95 * ease(seg(u, 0.05, 0.8))))
    for t in tugs: t["x0"] = t.location.x
    frames(fn)
    sc.render.film_transparent = False

# ---------------- unter: unter Wasser am Graben ----------------
def s_unter_final():
    global VAR
    VAR = "final"; s_unter()
def s_unter():
    v = VAR
    underwater(light=1.15 if v in ("erstes", "tief") else 1.0)
    trench_world(length=1600)
    laid = {"erstes": 1, "spezial": 2}.get(v, 3)
    els = []
    for i in range(laid):
        e = Element(f"liegt{i}", (-EL_L / 2 - 0.6 - i * (EL_L + 0.6), 0, 0.2), gina=(i == 0)); els.append(e)
    new = None
    if v in ("sinken", "andock", "tief", "seile", "laser", "zieh", "final", "bett"):
        new = Element("neu", (EL_L / 2 + 6, 0, 30), bulk=True, gina=False)
    if v == "spezial":
        Element("spez", (EL_L / 2 + 30, 0, 4.0), L_=39, nseg=2, B=47, H=13, under=4.0)
        figur((EL_L / 2 + 6, -26, 0), 1.75)
    if v in ("schutz", "anker", "erstes", "spezial"):
        for e in els:
            for o in e.parts["bulk"]: o.hide_render = True
    surface_from_below(46)
    if v in ("sinken", "seile", "tief", "final"):
        cs = [L.cyl(f"seil{i}", 0.22, 1.0, m=STAHL, verts=6) for i in range(8)]
    else:
        cs = []
    lasers = []
    if v == "laser":
        for i, (yy, zz) in enumerate([(-14, 6), (0, 3), (14, 6)]):
            b = L.cyl(f"las{i}", 0.08, 1.0, rot=(0, pi / 2, 0), m=GLOW, verts=8); lasers.append((b, yy, zz))
    rocks = []
    if v in ("schutz", "anker"):
        rng = random.Random(11)
        for i in range(140 if v == "schutz" else 220):
            x = rng.uniform(-EL_L * 1.4, 0); y = rng.uniform(-26, 26)
            r_ = rng.uniform(0.5, 1.3)
            bpy.ops.mesh.primitive_ico_sphere_add(radius=r_, subdivisions=1, location=(x, y, 30)); o = bpy.context.active_object; L.setmat(o, STEIN)
            ztgt = EL_H + 0.6 + rng.uniform(0, 1.5) if abs(y) < 21 else rng.uniform(1, 8)
            rocks.append((o, x, y, ztgt, rng.random()))
        side = [L.box(f"kies{s}", (EL_L * 2.4, 10, 7), loc=(-EL_L * 0.7, s * 26, 3.5), m=KIES) for s in (-1, 1)]
    if v == "anker":
        an = L.empty("anker", (-150, -60, 16)); bar = L.box("ank_s", (1.2, 1.2, 9), loc=(0, 0, 4.5), m=STAHL_D); bar.parent = an
        for s in (-1, 1):
            fl = L.box("ank_f", (1.0, 5, 1.0), loc=(0, s * 2.2, 0.4), m=STAHL_D, rot=(s * 0.5, 0, 0)); fl.parent = an
        ch = L.cyl("kette", 0.3, 60, loc=(-150, -60, 46), m=STAHL_D, verts=6); ch.parent = an
    if v == "bett":
        rk = L.box("rechen", (6, 60, 1.2), loc=(60, 0, 1.2), m=GELB)
        L.box("rohr", (1.2, 1.2, 44), loc=(60, 0, 23), m=STAHL_D).parent = rk
    # Kamera
    cams = {
        "sinken": ((140, -95, 14), (EL_L / 2, 0, 18), (120, -80, 8), (EL_L / 2, 0, 8)),
        "andock": ((46, -72, 24), (0, 0, 4), (34, -58, 19), (0, 0, 4)),
        "tief": ((-30, -75, 4), (EL_L / 2, 0, 26), (-20, -68, 4), (EL_L / 2, 0, 24)),
        "seile": ((170, -110, 22), (EL_L / 2, 0, 20), (160, -100, 18), (EL_L / 2, 0, 12)),
        "bett": ((200, -80, 18), (60, 0, 0), (140, -66, 14), (20, 0, 2)),
        "laser": ((10, -55, 22), (6, 0, 5), (8, -48, 20), (4, 0, 5)),
        "zieh": ((-10, -60, 16), (6, 0, 5), (-6, -52, 14), (4, 0, 5)),
        "schutz": ((-60, -110, 34), (-EL_L * 0.6, 0, 6), (-90, -95, 30), (-EL_L * 0.6, 0, 6)),
        "anker": ((-60, -130, 28), (-150, -20, 10), (-80, -120, 24), (-150, -10, 10)),
        "erstes": ((-260, -80, 20), (-EL_L / 2, 0, 4), (-230, -60, 16), (-EL_L / 2, 0, 4)),
        "spezial": ((60, -110, 18), (40, 0, 4), (50, -95, 15), (40, 0, 4)),
        "final": ((40, -95, 26), (EL_L / 2, 0, 10), (30, -80, 16), (EL_L / 2 - 20, 0, 4)),
    }
    p0, t0, p1, t1 = cams.get(v, cams["sinken"])
    c, tg = cam(p0, t0, 30)
    def fn(f, u):
        w = ease(u); K(c, f, loc=lerpv(p0, p1, w)); K(tg, f, loc=lerpv(t0, t1, w))
        if new:
            if v in ("sinken", "seile", "final"): z = lerp(30 if v != "final" else 24, 6 if v == "sinken" else 10 if v == "seile" else 0.2, ease(u)); x = EL_L / 2 + (6 if v != "final" else lerp(14, 0.6, ease(seg(u, .5, 1))))
            elif v == "tief": z = lerp(26, 22, u); x = EL_L / 2 + 6
            elif v == "andock": z = 0.2; x = EL_L / 2 + lerp(3.0, 0.9, ease(u))
            elif v == "laser": z = 0.4; x = EL_L / 2 + lerp(8.0, 2.0, ease(u))
            elif v == "zieh": z = 0.2; x = EL_L / 2 + lerp(2.0, 0.65, ease(u))
            elif v == "bett": z = 34; x = EL_L / 2 + 6
            else: z = 0.2; x = EL_L / 2 + 0.6
            K(new.root, f, loc=(x, 0, z), rot=(0.004 * math.sin(u * 6), 0, 0))
            for i, cc in enumerate(cs):
                sx = -1 if i < 4 else 1; dx, dy = [(-4, -16), (4, -16), (-4, 16), (4, 16)][i % 4]
                xx = x + sx * (EL_L / 2 - 10) + dx; top = 48; bot = z + EL_H
                K(cc, f, loc=(xx, dy, (top + bot) / 2), s=(1, 1, top - bot))
        for b, yy, zz in lasers:
            x0_ = 0.0; x1_ = (EL_L / 2 + lerp(8.0, 2.0, ease(u))) - EL_L / 2
            K(b, f, loc=((x0_ + x1_) / 2 + 0.2, yy, zz), s=(1, 1, max(x1_ - x0_, 0.05)))
        if v == "bett": K(rk, f, loc=(lerp(80, -120, u), 0, 1.2))
        for o, x, y, zt, r in rocks:
            st = 0.05 + 0.7 * ((x + EL_L * 1.4) / (EL_L * 1.4)) * 0.6 + r * 0.25
            z = lerp(36, zt, ease(seg(u, st, st + 0.25)))
            if v == "anker": z = zt
            K(o, f, loc=(x, y, z))
        if v == "anker":
            K(an, f, loc=(lerp(-150, -130, u), lerp(-60, -24, ease(u)), lerp(16, 11.5, ease(seg(u, 0, .7)))), rot=(0, lerp(0.9, 0.5, u), 0.2))
    frames(fn)

# ---------------- fuge: Schema der Dichtung ----------------
def s_fuge():
    v = VAR
    underwater(light=0.9)
    a = Element("a", (-EL_L / 2 - 1.0, 0, 0), bulk=True, gina=False)
    b = Element("b", (EL_L / 2 + 1.0, 0, 0), bulk=True, gina=False)
    # GINA am Element b (Richtung a): Ring auf der -x Stirnseite
    gina = []
    gx = -EL_L / 2 - 0.35; th = 0.7
    for nm, sz, lc in (("o", (th, EL_B - 0.6, th), (gx, 0, EL_H - 0.6)), ("u", (th, EL_B - 0.6, th), (gx, 0, 0.6)),
                       ("l", (th, th, EL_H - 1.2), (gx, -EL_B / 2 + 0.6, EL_H / 2)), ("r", (th, th, EL_H - 1.2), (gx, EL_B / 2 - 0.6, EL_H / 2))):
        o = L.box("gina" + nm, sz, loc=lc, m=GUMMI); o.parent = b.root; gina.append(o)
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.3; bv.segments = 4
    L.box("bett", (800, 60, 1), loc=(0, 0, -0.5), m=KIES)
    wm = M("fugenwasser", (0.15, 0.55, 0.75), 0, 0.1, emit=(0.2, 0.6, 0.9), estr=1.2, alpha=0.55)
    water = L.box("wasser", (1.3, EL_B - 2.2, EL_H - 2.2), loc=(0, 0, EL_H / 2), m=wm) if v in ("kontakt", "pumpen") else None
    arrows = []
    if v in ("druck", "quetsch"):
        for yy in (-12, 0, 12):
            for zz in (3, 6.5):
                ar = arrow("ar", (EL_L + 16, yy, zz), (-1, 0, 0), 10, 1.0); arrows.append(ar)
    spot = None
    if v == "schaden":
        spot = L.box("riss", (0.75, 3.0, 0.75), loc=(gx, -6, EL_H - 0.6), m=GLOW); spot.parent = b.root
    open_ = v == "omega"
    if open_:
        # Innenansicht: Straßenröhre, Kamera in a, Schotte klappen weg
        for o in a.parts["bulk"] + b.parts["bulk"]: o.hide_render = True
        doors = []
        for s_, el, x in ((1, a, -0.9), (-1, b, 0.9)):
            for kind, ya, yb in tube_spans()[:1]:
                d = L.box("tuer", (0.4, yb - ya, EL_H - 2.3), loc=(x, (ya + yb) / 2, EL_H / 2), m=STAHL_D); doors.append((d, s_))
        om = L.box("omega", (0.6, 11.0, 0.5), loc=(0, (tube_spans()[0][1] + tube_spans()[0][2]) / 2, 1.4), m=GLOW)
        for i in range(10):
            L.box(f"lampe{i}", (6, 0.5, 0.15), loc=(-80 + i * 18, (tube_spans()[0][1] + tube_spans()[0][2]) / 2, EL_H - 1.2), m=GLOW_W)
        yc = (tube_spans()[0][1] + tube_spans()[0][2]) / 2
        for i in range(6): L.point(f"innenlicht{i}", (-60 + i * 12, yc, 6.5), 900, col=(1, .95, .88), r=1.0)
        c, tg = cam((-30, yc + 2, 3.5), (5, yc, 3.5), 24)
        def fn(f, u):
            K(c, f, loc=(lerp(-30, -14, ease(u)), yc + 2, 3.5))
            for d, s_ in doors: K(d, f, rot=(0, 0, s_ * 1.4 * ease(seg(u, .35, .8))), loc=(d.location.x - s_ * 0.0, yc - (yb - ya) / 2 * 0 if False else d.location.y, d.location.z))
            K(om, f, s=(1, max(0.02, ease(seg(u, 0, .35))), 1))
        frames(fn); return
    cams = {"gina": ((-14, -26, 12), (-EL_L / 2 + EL_L / 2 + 0.6, -14, EL_H - 1), (-8, -22, 11), (0.6, -16, EL_H - 1)),
            "kontakt": ((-34, -48, 16), (0, 0, 4), (-26, -42, 14), (0, 0, 4)),
            "pumpen": ((-22, -40, 14), (0, 0, 4), (-18, -36, 12), (0, 0, 4)),
            "druck": ((175, -70, 26), (205, 0, 4), (165, -62, 22), (200, 0, 4)),
            "quetsch": ((-26, -44, 16), (0, 0, 4), (-22, -40, 14), (0, 0, 4)),
            "schaden": ((-6, -22, 12), (0.6, -6, EL_H - 0.6), (-3, -14, 10.5), (0.6, -6, EL_H - 0.6))}
    p0, t0, p1, t1 = cams[v]
    c, tg = cam(p0, t0, 35 if v not in ("gina", "schaden") else 45, dof=(2.2 if v in ("gina", "schaden") else None))
    def fn(f, u):
        w = ease(u); K(c, f, loc=lerpv(p0, p1, w)); K(tg, f, loc=lerpv(t0, t1, w))
        bx = EL_L / 2 + 1.0
        sq = 1.0
        if v == "kontakt": bx = EL_L / 2 + lerp(2.0, 1.0, ease(seg(u, 0, .5)))
        if v == "quetsch":
            k = ease(seg(u, .15, .45)); bx = EL_L / 2 + lerp(1.0, 0.55, k); sq = lerp(1.0, 0.45, k)
            if u > 0.15 and u < 0.5: K(c, f, loc=lerpv(p0, p1, w)[:2] + (lerpv(p0, p1, w)[2] + 0.25 * math.sin(u * 140) * (1 - seg(u, .15, .5)),))
        K(b.root, f, loc=(bx, 0, 0))
        for o in gina:
            K(o, f, s=(sq, 1, 1))
        if water is not None:
            lvl = 1.0 if v == "kontakt" else max(0.02, 1 - ease(seg(u, .15, .85)))
            K(water, f, loc=(bx - EL_L / 2 - 0.35 - 0.3, 0, 1.1 + (EL_H - 2.2) * lvl / 2), s=(1, 1, lvl))
        for i, ar in enumerate(arrows):
            k = ease(seg(u, .1 + 0.04 * i, .5 + 0.04 * i))
            K(ar, f, s=max(0.01, k), loc=(EL_L + 16 - (4 * math.sin(u * 12) if v == "druck" else 0), ar.location.y, ar.location.z))
        if spot is not None: KV(spot.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], f, 2 + 6 * (0.5 + 0.5 * math.sin(u * 16)))
    frames(fn)

# ---------------- modell: Übersicht über den Belt ----------------
def coast(name, pts, h=8.0, m=None):
    o = prism(name, pts, m or GRAS, -6.0, h + 6.0); return o
def prism(name, pts, m=None, z0=0.0, h=1.0):
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in pts]; fc = bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=[fc])
    if fc.normal.z < 0: fc.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[fc]); top = [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=(0, 0, 1)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = L.link(bpy.data.objects.new(name, me)); ob.location = (0, 0, z0); ob.scale = (1, 1, h)
    if m: L.setmat(ob, m)
    return ob
def wiggle(pts, amp, seed=1, n=6):
    rng = random.Random(seed); out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        for k in range(n):
            t = k / n; out.append((x0 + (x1 - x0) * t + rng.uniform(-amp, amp) * (k > 0), y0 + (y1 - y0) * t + rng.uniform(-amp, amp) * (k > 0)))
    return out
def s_modell():
    v = VAR
    if v == "absenk": return s_absenk()
    sky(28 if v != "bruecke" else 12, 200, 0.3, 1.3)
    sc.view_settings.exposure = -2.4 if v != "bruecke" else -1.3
    wm = water_mat("meer_m", (0.01, 0.06, 0.075), ripple=0.1); alpha(wm).default_value = 0.7
    L.box("meer", (120000, 120000, 1), loc=(0, 0, -0.5), m=wm)
    L.box("grund", (120000, 120000, 1), loc=(0, 0, -40), m=SAND)
    # Küsten (vereinfacht): Fehmarn im Süden, Lolland im Norden, Festland jenseits des Fehmarnsunds
    coast("fehmarn", wiggle([(-14000, -9150), (-2000, -9000), (6000, -9400), (9000, -12000), (9000, -31000), (-14000, -31000)], 260, 2))
    coast("lolland", wiggle([(-40000, 9300), (-6000, 9150), (2500, 9250), (14000, 9900), (40000, 10600), (40000, 40000), (-40000, 40000)], 300, 3))
    coast("festland", wiggle([(-40000, -32200), (40000, -32400), (40000, -80000), (-40000, -80000)], 250, 4))
    hl = M("tunnel_g", (1, .5, .2), 0, .3, emit=(1, .45, .15), estr=7.0, alpha=0.6)
    hot = M("tunnel_o", (1, .3, .05), 0, .3, emit=ORANGE, estr=12.0)
    n = 89; step = 18000 / n
    elems = []; trench = None
    if v == "graben":
        trench = L.box("graben", (260, 18000, 2), loc=(0, 0, -6), m=M("graben_m", (0.3, 0.12, 0.04), 0, 0.9, emit=(1, .35, .1), estr=3.0))
    if v not in ("bruecke", "graben", "sund", "oeresund"):
        for i in range(n):
            y = -9000 + step * (i + 0.5)
            o = L.box(f"e{i}", (150, step * 0.92, 12), loc=(0, y, 4), m=hl); elems.append(o)
    laid = {"stand": 4, "stand2": 4, "stand3": 4}.get(v, 0)
    for i in range(laid): L.setmat(elems[n - 1 - i], hot)  # dänische Seite (Norden) zuerst
    if v == "bruecke":
        gm = ghostmat("br", (0.6, 0.75, 1.0), 0.35, 1.5)
        L.box("deck", (40, 18000, 6), loc=(0, 0, 65), m=gm)
        for i in range(-12, 13): L.box(f"pf{i}", (12, 12, 70), loc=(0, i * 720, 30), m=gm)
        for y in (-600, 600): L.box(f"py{y}", (14, 14, 280), loc=(0, y, 140), m=gm)
    if v == "oeresund":
        grey = M("oe_m", (0.75, 0.77, 0.8), 0.2, 0.35, emit=(0.8, 0.85, 0.9), estr=3.0)
        for i in range(89): L.box(f"fb{i}", (80, 217 * 0.94, 14), loc=(-250, -9000 + 217 * (i + 0.5), -10), m=hot)
        for i in range(20): L.box(f"oe{i}", (80, 176 * 0.94, 14), loc=(250, -9000 + 176 * (i + 0.5), -10), m=grey)
    if v == "sund":
        gm = ghostmat("st", (1, .5, .2), 0.4, 3.0)
        L.box("sundtunnel", (40, 2000, 8), loc=(0, -31600, -20), m=gm)
    cams = {
        "wachsen": ((-9000, -24000, 15000), (0, 0, 0), (-8000, -22000, 14000), (0, 500, 0)),
        "wachsen2": ((9000, -24000, 14000), (0, 0, 0), (8000, -22000, 13000), (0, 0, 0)),
        "graben": ((-9000, -24000, 15000), (0, 0, 0), (-8000, -22000, 14000), (0, 500, 0)),
        "stand": ((-3000, 1500, 3300), (0, 7600, -20), (-2600, 2600, 2900), (0, 7900, -20)),
        "stand2": ((2600, 2200, 2600), (0, 8000, -20), (2200, 3000, 2300), (0, 8200, -20)),
        "stand3": ((-6000, -12000, 9000), (0, 0, 0), (-5200, -10500, 8200), (0, 1000, 0)),
        "bruecke": ((-2600, -3200, 700), (0, 0, 60), (-2100, -2300, 560), (0, 300, 60)),
        "sund": ((-7000, -26000, 2600), (0, -31600, 0), (-5200, -28200, 1900), (0, -31600, 0)),
        "oeresund": ((-3500, -11500, 4200), (0, -5000, -10), (-3000, -10200, 3600), (0, -4000, -10)),
    }
    p0, t0, p1, t1 = cams[v]
    c, tg = cam(p0, t0, 32)
    def fn(f, u):
        K(c, f, loc=lerpv(p0, p1, ease(u))); K(tg, f, loc=lerpv(t0, t1, ease(u)))
        if v == "wachsen":
            for i, o in enumerate(elems):
                k = ease(seg(u, i / n * 0.8, i / n * 0.8 + 0.08)); K(o, f, s=(1, max(0.01, k), 1))
        if v == "wachsen2":
            for i, o in enumerate(elems):
                d = min(i, n - 1 - i) / (n / 2)
                k = ease(seg(u, d * 0.8, d * 0.8 + 0.1)); K(o, f, s=(1, max(0.01, k), 1))
        if trench is not None:
            k = max(0.01, ease(seg(u, 0, .8))); K(trench, f, s=(1, k, 1), loc=(0, -9000 + 9000 * k, -6))
    frames(fn)
    if v == "wachsen2":
        for o in elems: L.setmat(o, hot)
def s_absenk():
    """Schema-Diorama: Element von der Küste über das Wasser in den Graben (Wasser halbdurchsichtig)."""
    for o in list(bpy.data.objects):
        if o.type != "LIGHT": bpy.data.objects.remove(o)
    sky(18, 210, 0.35, 3.5)
    wm = M("meer_d", (0.04, 0.2, 0.25), 0, 0.1, alpha=0.4)
    L.box("wasser", (3000, 600, 40), loc=(400, 0, 20), m=wm)
    L.box("grund", (3000, 600, 2), loc=(400, 0, 11), m=SAND)
    L.box("grabenL", (2400, 140, 13), loc=(700, 0, 5), m=M("gr", (0.12, 0.11, 0.09), 0, 0.9))
    land("kueste", -1600, -500, -300, 300, 52, GRAS)
    el = Element("el", (-800, 0, 31.5), simple=True)
    gx = [Element(f"g{i}", (300 + i * 218, 0, 0.5), simple=True, m=BETON_N) for i in range(4)]
    c, tg = cam((-260, -560, 150), (-80, 0, 20), 30)
    def fn(f, u):
        K(c, f, loc=lerpv((-260, -560, 150), (-120, -520, 120), ease(u))); K(tg, f, loc=lerpv((-80, 0, 20), (60, 0, 10), ease(u)))
        a = ease(seg(u, 0, .5)); b = ease(seg(u, .5, 1))
        x = lerp(-800, 82, a); z = 31.5 + 0.3 * math.sin(u * 20) if a < 1 else lerp(31.5, 0.5, b)
        K(el.root, f, loc=(x, 0, z))
    frames(fn)

# ---------------- faehre ----------------
def s_faehre():
    sky(2.0, 240, 0.45, 2.6); sea(amp=0.9)
    fe = ferry("fae", (0, 0, 0), 0.0)
    land("fehmarn", -6000, 6000, -4000, -900, 10, GRAS)
    c, tg = cam((-60, -190, 14), (0, 0, 8), 32)
    def fn(f, u):
        waves(f, u); K(fe, f, loc=(lerp(-20, 60, u), 0, 0.3 * math.sin(u * 6)))
        K(c, f, loc=(lerp(-60, 30, u), -190, 14)); K(tg, f, loc=(lerp(0, 60, u), 0, 8))
    frames(fn)

# ---------------- bagger: Graben ausheben ----------------
def magnor(loc):
    root = L.empty("magnor", loc)
    for nm, sz, lc, m in (("_p", (64, 26, 6), (0, 0, 0), GELB), ("_d", (62, 24, 1), (0, 0, 3.5), STAHL_D), ("_hs", (16, 12, 8), (-14, 0, 8), GELB),
                          ("_ka", (6, 6, 5), (-8, 6, 14), WEISS)):
        o = L.box("mg" + nm, sz, loc=lc, m=m); o.parent = root
    for i, (x, y) in enumerate([(-28, -10), (-28, 10), (28, 0)]):
        o = L.cyl(f"spud{i}", 1.2, 50, loc=(x, y, 10), m=STAHL_D, verts=16); o.parent = root
    boom = L.empty("boom", (0, 0, 10)); boom.parent = root
    b1 = L.box("b1", (34, 3.0, 3.0), loc=(17, 0, 0), m=GELB); b1.parent = boom
    stick = L.empty("stick", (34, 0, 0)); stick.parent = boom
    s1 = L.box("s1", (3, 2.4, 22), loc=(0, 0, -11), m=GELB); s1.parent = stick
    bucket = L.box("bucket", (6.0, 5.0, 4.5), loc=(1.5, 0, -23), m=STAHL_D); bucket.parent = stick
    cont = L.box("container", (6.06, 2.44, 2.59), loc=(20, 9, 5.3), m=M("cont", (0.12, 0.3, 0.55), 0.3, 0.5))
    cont.parent = root
    return root, boom, stick
def s_bagger():
    v = VAR
    if v in ("graben", "fertig"):
        underwater(); trench_world(length=1600, with_bed=(v == "fertig")); surface_from_below(46)
        c, tg = cam((420, -30, 18), (0, 0, 2), 28)
        def fn(f, u):
            K(c, f, loc=(lerp(420, 120, ease(u)), lerp(-30, -6, u), lerp(18, 10, u))); K(tg, f, loc=(lerp(0, -300, u), 0, 2))
        frames(fn); return
    sky(14, 215, 0.35, 3.2); sea(amp=0.6)
    if v == "flotte":
        rng = random.Random(4); ships = []
        for i in range(14):
            x = rng.uniform(-200, 200); y = -2600 + i * 380 + rng.uniform(-60, 60)
            kind = i % 3
            if kind == 0:
                r_, b_, s_ = magnor((x, y, 0)); ships.append((r_, 0))
            else:
                h = L.empty(f"sb{i}", (x, y, 0))
                for nm, sz, lc, m in (("_h", (90, 18, 6), (0, 0, 0), ROT if kind == 1 else STAHL_D), ("_b", (12, 16, 9), (36, 0, 7), WEISS), ("_r", (60, 1.2, 1.2), (-10, 9.5, 3), STAHL)):
                    o = L.box(f"sb{i}{nm}", sz, loc=lc, m=m); o.parent = h
                wake = L.box(f"wake{i}", (160, 10, 0.2), loc=(-120, 0, 0.6), m=M("wake", (0.9, 0.93, 0.95), 0, 0.6, alpha=0.5)); wake.parent = h
                ships.append((h, 1))
        L.box("linie", (100, 6000, 0.3), loc=(0, 0, 0.2), m=M("lin", (0.05, 0.08, 0.08), 0, 0.3, alpha=0.25))
        c, tg = cam((-700, -1700, 520), (0, -600, 0), 30)
        def fn(f, u):
            waves(f, u); K(c, f, loc=lerpv((-700, -1700, 520), (-600, -1450, 460), ease(u)))
            for i, (o, k) in enumerate(ships):
                if k: K(o, f, loc=(o["x0"], o["y0"] + 40 * u * (1 if i % 2 else -1), 0))
        for o, k in ships: o["x0"], o["y0"] = o.location.x, o.location.y
        frames(fn); return
    if v == "magnor":
        root, boom, stick = magnor((0, 0, 0))
        L.box("schute", (60, 20, 7), loc=(10, 30, 0.5), m=STAHL_D)
        mud = L.box("schlamm", (5.5, 4.5, 3.0), loc=(0, 0, 0), m=SCHLICK); mud.parent = stick; mud.location = (1.5, 0, -22.5)
        c, tg = cam((-40, -90, 22), (20, 0, 4), 32)
        def fn(f, u):
            waves(f, u); K(c, f, loc=lerpv((-40, -90, 22), (-30, -76, 18), ease(u)))
            ph = u * 1.0
            K(boom, f, rot=(0, lerp(0.35, -0.45, ease(seg(u, 0.05, 0.6))), 0))
            K(stick, f, rot=(0, lerp(-0.2, 0.9, ease(seg(u, 0.05, 0.7))), 0))
            K(boom.parent, f, rot=(0, 0, lerp(0, 0.5, ease(seg(u, .6, 1)))))
        frames(fn); return
    if v == "findling":
        cr = L.empty("kran", (0, 0, 0))
        L.box("ponton", (40, 22, 5), loc=(0, 0, 0), m=GELB)
        jib = L.box("ausleger", (50, 2, 2), loc=(25, 0, 28), m=GELB, rot=(0, -0.35, 0))
        L.box("turm", (5, 5, 22), loc=(0, 0, 13), m=GELB)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=2.3, subdivisions=3, location=(46, 0, -6)); st = bpy.context.active_object; L.setmat(st, STEIN)
        dm = st.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("st", "CLOUDS"); tx.noise_scale = 1.2; dm.texture = tx; dm.strength = 0.8
        st.scale = (1.3, 1.0, 0.85)
        rope = L.cyl("seil", 0.12, 1, m=STAHL_D, verts=6)
        gr = L.box("greifer", (3, 3, 2), loc=(46, 0, 0), m=STAHL_D)
        c, tg = cam((0, -80, 12), (30, 0, 8), 30)
        def fn(f, u):
            waves(f, u); z = lerp(-5, 12, ease(seg(u, 0.1, 0.9)))
            K(st, f, loc=(46, 0, z), rot=(0, 0, 0.3 * u)); K(gr, f, loc=(46, 0, z + 3.2))
            K(rope, f, loc=(46, 0, (45 + z + 4) / 2), s=(1, 1, 45 - z - 4))
            K(c, f, loc=lerpv((0, -80, 12), (8, -72, 12), ease(u))); K(tg, f, loc=(32, 0, lerp(6, 10, ease(u))))
        frames(fn); return
    if v == "land":
        isl = L.box("neuland", (2200, 420, 6), loc=(0, 300, -4), m=SAND)
        green = L.box("gruen", (1900, 300, 6), loc=(0, 360, -4.5), m=GRAS)
        lag = L.box("lagune", (500, 120, 1), loc=(-300, 330, 0.3), m=water_mat("lag", (0.03, 0.12, 0.13)))
        land("lolland", -4000, 4000, 520, 3000, 10, GRAS)
        c, tg = cam((-600, -1400, 900), (0, 300, 0), 30)
        def fn(f, u):
            waves(f, u); K(c, f, loc=lerpv((-600, -1400, 900), (-450, -1250, 800), ease(u)))
            K(isl, f, loc=(0, 300, lerp(-4.5, 1.8, ease(seg(u, 0, .6)))), s=(lerp(0.4, 1, ease(seg(u, 0, .6))), 1, 1))
            K(green, f, loc=(0, 360, lerp(-6, 2.4, ease(seg(u, .4, 1)))))
            K(lag, f, loc=(-300, 330, lerp(-2, 2.6, ease(seg(u, .55, 1)))))
        frames(fn); return

# ---------------- fischzaun: Steinzeit-Fund ----------------
def s_fischzaun():
    sky(5, 230, 0.4, 2.8)
    L.box("schlick", (400, 400, 1), loc=(0, 0, -0.5), m=SCHLICK)
    wm = water_mat("flach", (0.05, 0.08, 0.06)); alpha(wm).default_value = 0.35
    L.box("wasser", (400, 400, 0.1), loc=(0, 0, 0.25), m=wm)
    rng = random.Random(8)
    for i in range(46):
        x = -30 + i * 1.3 + rng.uniform(-0.2, 0.2); y = 0.6 * math.sin(i * 0.25)
        o = L.cyl(f"pf{i}", rng.uniform(0.05, 0.09), rng.uniform(0.6, 1.4), loc=(x, y, 0.2), m=HOLZ, verts=8); o.rotation_euler = (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0)
    for k in range(5):
        o = L.box(f"fl{k}", (60, 0.04, 0.05), loc=(0, 0.05 * k, 0.05 + 0.08 * k), m=HOLZ)
        o.rotation_euler = (0, 0, 0.02 * k)
    for i in range(20):
        L.box(f"grab{i}", (0.3, 0.3, 0.6), loc=(rng.uniform(-30, 30), rng.uniform(4, 12), 0.1), m=STAHL_D)
    c, tg = cam((-24, -5, 1.6), (-16, 0, 0.2), 28, dof=2.0)
    def fn(f, u):
        K(c, f, loc=(lerp(-24, 8, u), -5, 1.6)); K(tg, f, loc=(lerp(-16, 16, u), 0, 0.2))
    frames(fn)

# ---------------- fabrik: Tunnelfabrik ----------------
def hall_inside(dark=False):
    L.box("boden", (900, 400, 1), loc=(0, 0, -0.5), m=tex_mat("hb", (0.20, 0.20, 0.19), 0.3, 0.7, 0.05, 0.2))
    wc = M("hw", (0.4, 0.41, 0.43) if not dark else (0.12, 0.12, 0.13), 0.4, 0.5)
    L.box("w1", (900, 1, 40), loc=(0, 130, 20), m=wc); L.box("w2", (900, 1, 40), loc=(0, -130, 20), m=wc)
    L.box("dach", (900, 262, 1), loc=(0, 0, 40.5), m=wc)
    lamps = []
    for i in range(-6, 7):
        for j in (-80, -30, 30, 80):
            o = L.box(f"oberl{i}_{j}", (30, 3, 0.3), loc=(i * 60, j, 39.6), m=GLOW_W); lamps.append(o)
    for i in range(-7, 8):
        L.box(f"tr{i}", (1.2, 262, 2.5), loc=(i * 60, 0, 38), m=STAHL_D)
    L.area("hall_key", (0, -60, 36), 200, 70000 if not dark else 20000, col=(1, .95, .88), target=(0, 0, 0))
    sc.view_settings.look = "AgX - High Contrast"
    return lamps
def rebar(name, size, step=1.5, r=0.045, loc=(0, 0, 0)):
    nx, ny, nz = [max(1, int(s / step)) for s in size]
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); ob = bpy.context.active_object; ob.name = name
    ob.scale = (size[0], size[1], size[2]); bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).x) > 0.1], cuts=nx - 1, use_grid_fill=True)
    bm.to_mesh(ob.data); bm.free()
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).y) > 0.1], cuts=ny - 1, use_grid_fill=True)
    bm.to_mesh(ob.data); bm.free()
    wf = ob.modifiers.new("wf", "WIREFRAME"); wf.thickness = r * 2; wf.use_replace = True
    L.setmat(ob, M("bewehrung", (0.32, 0.18, 0.12), 0.7, 0.5)); return ob
def formwork(name, x, sl, open_=0.0):
    """Gelbe Außenschalung links/rechts + Deckenschalung; open_ 0..1 fährt sie auseinander."""
    out = []
    for s in (-1, 1):
        o = L.box(f"{name}_sw{s}", (sl, 1.2, EL_H + 3), loc=(x, s * (EL_B / 2 + 0.8 + 6 * open_), EL_H / 2 + 1), m=GELB); out.append(o)
        for k in range(4):
            r = L.box(f"{name}_st{s}{k}", (1.0, 3.0, EL_H + 2), loc=(x - sl / 2 + 2 + k * (sl - 4) / 3, s * (EL_B / 2 + 2.6 + 6 * open_), EL_H / 2 + 1), m=STAHL_D); out.append(r)
    return out
def s_fabrik():
    v = VAR
    if v in ("hallen", "hallen2"):
        sky(1.6 if v == "hallen" else 7, 240, 0.45, 2.6); sea(amp=0.5)
        land("land", -3000, 3000, 150, 3000, 6, GRAS)
        hm = M("hallw", (0.5, 0.52, 0.55), 0.5, 0.4)
        for i in range(3):
            L.box(f"h{i}", (420, 110, 40), loc=(-460 + i * 460, 380, 22), m=hm)
            for j in range(12): L.box(f"hl{i}{j}", (30, 0.5, 2), loc=(-460 + i * 460 - 180 + j * 33, 324.6, 30), m=GLOW_W)
        L.box("becken", (1500, 160, 2), loc=(0, 220, 2.2), m=water_mat("bk"))
        L.box("kaimauer", (1600, 10, 8), loc=(0, 140, 2), m=BETON_N)
        Element("el", (-200, 220, -5), bulk=True)
        for i in range(8): L.point(f"mast{i}", (-700 + i * 200, 150, 30), 20000, col=(1, .75, .45), r=3)
        P0, P1 = ((-900, -700, 260), (-700, -600, 220)) if v == "hallen" else ((500, -500, 180), (250, -420, 150))
        c, tg = cam(P0, (0, 320, 10), 30)
        def fn(f, u):
            waves(f, u); K(c, f, loc=lerpv(P0, P1, ease(u)))
        frames(fn); return
    dark = v == "dunkel"
    lamps = hall_inside(dark=False)
    sl = EL_L / 9
    figs = []
    if v in ("linien", "dunkel"):
        for li in range(6):
            y = -100 + li * 40
            for k in range(3 + li % 3):
                L.box(f"seg{li}_{k}", (sl - 0.3, 30, 7), loc=(-200 + k * sl, y, 3.5), m=BETON)
            for o in formwork(f"fw{li}", -200 - sl, sl):
                o.scale = (1, 30 / 42, 0.8); o.location.y = y + (o.location.y) * 30 / 42
            for k in range(6):
                figs += figur((-260 + random.random() * 200, y + 18 + random.random() * 4, 0), 1.8)
        c, tg = cam((-420, -118, 30), (-120, 0, 4), 26)
        p0, p1, t0, t1 = (-420, -118, 30), (-330, -105, 20), (-120, 0, 4), (-110, 10, 4)
        def fn(f, u):
            K(c, f, loc=lerpv(p0, p1, ease(u))); K(tg, f, loc=lerpv(t0, t1, ease(u)))
            if dark:
                for i, o in enumerate(lamps):
                    col = (i // 4)
                    KV(o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], f, 8.0 * (1 - ease(seg(u, 0.1 + 0.05 * col, 0.2 + 0.05 * col))))
                bpy.data.objects["hall_key"].data.energy = 70000 * (1 - ease(seg(u, .1, .8))) + 3000; bpy.data.objects["hall_key"].data.keyframe_insert("energy", frame=f)
        frames(fn)
        if dark:
            for i in range(6): L.point(f"not{i}", (-300 + i * 60, -120, 30), 3000, col=(1, .2, .05), r=1)
        return
    if v in ("mass",):
        sky(30, 210, 0.35, 3.5)
        for o in list(bpy.data.objects):
            if o.name.startswith(("w1", "w2", "dach", "oberl", "tr", "hall_key")): bpy.data.objects.remove(o)
        Element("el", (0, 0, 0), bulk=True)
        fm = M("rasen", (0.12, 0.3, 0.08), 0, 0.9); lm = GLOW_W
        for k, x in enumerate((-52.5, 52.5)):
            L.box(f"feld{k}", (105, 68, 0.2), loc=(x, -70, 0.1), m=fm)
            L.box(f"lin{k}", (105, 0.5, 0.25), loc=(x, -70 - 34, 0.12), m=lm); L.box(f"lin2{k}", (105, 0.5, 0.25), loc=(x, -70 + 34, 0.12), m=lm)
            L.box(f"lin3{k}", (0.5, 68, 0.25), loc=(x, -70, 0.12), m=lm)
        figur((-100, -28, 0), 1.75)
        c, tg = cam((-160, -240, 110), (0, -30, 0), 30)
        campath(c, tg, (-160, -240, 110), (-120, -220, 95)); return
    if v in ("explode", "explode2", "offen", "fertig", "stahl", "schalung", "guss", "schieben", "zahnpasta"):
        pass
    if v in ("explode", "explode2"):
        for o in list(bpy.data.objects):
            if o.name.startswith(("w1", "w2", "dach", "oberl", "tr")): bpy.data.objects.remove(o)
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.022, 1)
        bpy.data.objects["hall_key"].data.energy = 60000
        L.area("rim", (-120, 160, 80), 60, 90000, col=(1, .8, .6), target=(0, 0, 4))
        el = Element("el", (0, 0, 0), L_=60, nseg=3, bulk=False)
        glows = []
        if v == "explode2":
            for kind, a, b in tube_spans():
                o = L.box("luft", (58, (b - a) - 0.2, EL_H - 2.4), loc=(0, (a + b) / 2, EL_H / 2), m=M("luft", (0.5, 0.8, 1.0), 0, 0.2, emit=(0.4, 0.75, 1.0), estr=1.5, alpha=0.35)); glows.append(o)
        c, tg = cam((-70, -80, 55), (0, 0, 4), 30)
        def fn(f, u):
            K(c, f, loc=lerpv((-70, -80, 55), (-58, -70, 46), ease(u)))
            k = ease(seg(u, 0.1, 0.55)) if v == "explode" else 1.0
            for o in el.parts["roof"]: K(o, f, loc=(o["x0"], 0, EL_H - 0.55 + 16 * k))
            for o in el.parts["walls"]: K(o, f, loc=(o["x0"], o["y0"] * (1 + 0.5 * k), EL_H / 2 + 6 * k * (1 if v == "explode" else 1)))
            for g in glows: K(g, f, loc=(0, g["y0"] * 1.5, EL_H / 2 + 6), s=(1, 1, max(0.02, ease(seg(u, 0, .4)))))
        for o in el.parts["roof"] + el.parts["walls"]: o["x0"], o["y0"] = o.location.x, o.location.y
        for g in glows: g["y0"] = g.location.y
        frames(fn); return
    if v == "offen":
        el = Element("el", (0, 0, 0), bulk=False)
        lights = []
        for i, (kind, a, b) in enumerate(tube_spans()):
            col = {"strasse": (1, .55, .2), "bahn": (.4, .7, 1), "gang": (.4, 1, .5)}[kind]
            m_ = M(f"tl{i}", col, 0, .3, emit=col, estr=0.0)
            o = L.box(f"tlicht{i}", (EL_L - 2, (b - a) - 0.3, 0.2), loc=(0, (a + b) / 2, EL_H - 1.3), m=m_); lights.append(m_)
        c, tg = cam((-EL_L / 2 - 36, -8, 6), (-EL_L / 2, 0, 4.5), 30)
        def fn(f, u):
            K(c, f, loc=lerpv((-EL_L / 2 - 36, -8, 6), (-EL_L / 2 - 28, -4, 5), ease(u)))
            for i, m_ in enumerate(lights): KV(m_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], f, 5.0 * ease(seg(u, 0.1 + 0.15 * i, 0.2 + 0.15 * i)))
        frames(fn); return
    if v == "stahl":
        cage = rebar("korb", (sl - 1, EL_B - 1, EL_H - 1), step=1.6, loc=(0, 0, EL_H / 2))
        fw = formwork("fw", 0, sl, open_=1.0)
        for i in range(10): figur((-14 + i * 3, -30, 0), 1.75)
        c, tg = cam((-40, -70, 22), (0, 0, 4), 28)
        def fn(f, u):
            K(c, f, loc=lerpv((-40, -70, 22), (-30, -58, 18), ease(u)))
            K(cage, f, s=(1, 1, max(0.02, ease(seg(u, 0, .6)))), loc=(0, 0, EL_H / 2 * max(0.02, ease(seg(u, 0, .6)))))
            k = ease(seg(u, .6, 1.0))
            for o in fw: K(o, f, loc=(o.location.x, o["y0"] - math.copysign(6 * k, o["y0"]), o.location.z))
        for o in fw: o["y0"] = o.location.y
        frames(fn); return
    if v in ("schalung", "guss", "schieben", "zahnpasta", "fertig"):
        prev = []
        nprev = {"schalung": 2, "guss": 3, "schieben": 4, "zahnpasta": 0, "fertig": 9}[v]
        for k in range(nprev):
            o = L.box(f"vs{k}", (sl - 0.25, EL_B, EL_H), loc=(sl * (k + 1), 0, EL_H / 2), m=BETON); prev.append(o)
        L.box("schiene", (900, 2, 0.4), loc=(200, -15, 0.2), m=STAHL); L.box("schiene2", (900, 2, 0.4), loc=(200, 15, 0.2), m=STAHL)
        fw = formwork("fw", 0, sl, open_=0.0)
        cur = L.box("guss", (sl - 0.3, EL_B - 0.2, EL_H), loc=(0, 0, EL_H / 2), m=BETON)
        figs = figur((-14, -36, 0), 1.75)
        if v == "schalung":
            c, tg = cam((-30, -75, 8), (0, 0, 6), 24)
            def fn(f, u):
                K(c, f, loc=lerpv((-30, -75, 8), (-22, -66, 7), ease(u)))
                k = ease(seg(u, 0.1, 0.8))
                for o in fw: K(o, f, loc=(o.location.x, o["y0"] + math.copysign(6 * (1 - k), o["y0"]), o.location.z))
                K(cur, f, s=(1, 1, 0.01), loc=(0, 0, 0.05))
            for o in fw: o["y0"] = o.location.y
            frames(fn); return
        if v == "guss":
            arm = L.empty("arm", (-30, -40, 26)); a1 = L.box("a1", (40, 1.6, 1.6), loc=(20, 0, 0), m=GELB); a1.parent = arm
            hose = L.cyl("schlauch", 0.5, 12, loc=(38, 0, -6), m=STAHL_D, verts=10); hose.parent = arm
            c, tg = cam((-40, -60, 30), (0, 0, 4), 28)
            def fn(f, u):
                K(c, f, loc=lerpv((-40, -60, 30), (-32, -52, 26), ease(u)))
                h = max(0.02, ease(seg(u, 0, 1))); K(cur, f, s=(1, 1, h), loc=(0, 0, EL_H * h / 2))
                K(arm, f, rot=(0, 0, 0.9 + 0.25 * math.sin(u * 5)))
            frames(fn); return
        if v == "schieben":
            c, tg = cam((-50, -80, 20), (10, 0, 4), 26)
            def fn(f, u):
                K(c, f, loc=lerpv((-50, -80, 20), (-40, -72, 18), ease(u)))
                d = sl * ease(seg(u, 0.05, 0.55))
                for k, o in enumerate(prev): K(o, f, loc=(sl * (k + 1) + d, 0, EL_H / 2))
                K(cur, f, loc=(d, 0, EL_H / 2), s=1)
                k2 = ease(seg(u, .0, .15)); k3 = ease(seg(u, .6, .8))
                for o in fw: K(o, f, loc=(o.location.x, o["y0"] + math.copysign(6 * (k2 - k3) if u < .6 else 6 * (1 - k3), o["y0"]), o.location.z))
                if not hasattr(fn, "n"): pass
            for o in fw: o["y0"] = o.location.y
            nxt = L.box("next", (sl - 0.3, EL_B - 0.2, EL_H), loc=(0, 0, EL_H / 2), m=BETON_N)
            def fn2(f, u):
                fn(f, u); h = max(0.01, ease(seg(u, .8, 1.0))); K(nxt, f, s=(1, 1, h), loc=(0, 0, EL_H * h / 2))
            frames(fn2); return
        if v == "zahnpasta":
            for o in list(bpy.data.objects):
                if o.name.startswith(("dach", "oberl", "tr")): bpy.data.objects.remove(o)
            segs = [L.box(f"zs{k}", (sl - 0.25, EL_B, EL_H), loc=(0, 0, EL_H / 2), m=BETON) for k in range(9)]
            cur.hide_render = True
            L.area("oben", (110, 0, 200), 300, 400000, target=(110, 0, 0)); sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.08, 0.08, 0.085, 1)
            c, tg = cam((110, -140, 260), (110, 0, 0), 30)
            def fn(f, u):
                n_ = u * 9.0
                for k, o in enumerate(segs):
                    born = k; age = clamp(n_ - born, 0, 9)
                    x = sl * age if n_ >= born else 0; s_ = 1.0 if n_ >= born else 0.01
                    K(o, f, loc=(x, 0, EL_H / 2), s=(1, 1, s_))
            frames(fn); return
        if v == "fertig":
            for o in fw: o.hide_render = True
            cur.hide_render = True
            for o in list(bpy.data.objects):
                if o.name.startswith("oberl"): pass
            bpy.data.objects["hall_key"].data.energy = 90000
            c, tg = cam((-70, -100, 24), (60, 0, 4), 26)
            campath(c, tg, (-70, -100, 24), (60, -105, 20), (60, 0, 4), (150, 0, 4)); return

# ---------------- becken: Aufschwimmen ----------------
def s_becken():
    v = VAR
    if v == "streifen":
        sky(4, 225, 0.4, 3.0); sea(amp=0.5)
        el = Element("el", (0, 0, -8.0), bulk=True)
        for i in range(5): figur((-60 + i * 3, -22.5, 1.0), 1.75)
        c, tg = cam((-80, -55, 2.6), (0, 0, 0.6), 32)
        def fn(f, u):
            waves(f, u); K(c, f, loc=lerpv((-80, -55, 2.6), (-64, -48, 2.2), ease(u)))
            K(el.root, f, loc=(0, 0, -8.0 + 0.12 * math.sin(u * 6)))
        frames(fn); return
    sky(8, 220, 0.4, 3.0)
    L.box("sohle", (420, 120, 2), loc=(0, 0, -1), m=BETON_N)
    for s in (-1, 1):
        L.box(f"bw{s}", (420, 6, 22), loc=(0, s * 63, 10), m=BETON_N)
    L.box("bw_e", (6, 132, 22), loc=(-213, 0, 10), m=BETON_N)
    land("um", -1200, 1200, 66, 1200, 21, GRAS); land("um2", -1200, 1200, -1200, -66, 21, GRAS)
    el = Element("el", (0, 0, 0.3), bulk=(v != "bulk"))
    water = None
    if v in ("flut", "luft"):
        wm = water_mat("bw", (0.03, 0.12, 0.13));
        if v == "luft": alpha(wm).default_value = 0.4
        water = L.box("wasser", (418, 120, 1), loc=(0, 0, 0), m=wm)
    if v == "bulk":
        sch = []
        for sx in (-1, 1):
            p = L.box(f"sch{sx}", (0.5, EL_B - 1.2, EL_H - 1.2), loc=(sx * (EL_L / 2 - 0.6), 0, 40), m=STAHL_D); sch.append((p, sx))
        c, tg = cam((-EL_L / 2 - 50, -40, 16), (-EL_L / 2, 0, 4), 30)
        def fn(f, u):
            K(c, f, loc=lerpv((-EL_L / 2 - 50, -40, 16), (-EL_L / 2 - 40, -32, 13), ease(u)))
            for p, sx in sch: K(p, f, loc=(sx * (EL_L / 2 - 0.6), 0, lerp(30, EL_H / 2, ease(seg(u, 0.05, 0.7)))))
        frames(fn); return
    arrows = []
    if v == "luft":
        gm = ghostmat("elg", (0.7, 0.85, 1.0), 0.25, 0.4)
        for parts in el.parts.values():
            for o in parts: L.setmat(o, gm)
        for kind, a, b in tube_spans():
            L.box("luft", (EL_L - 3, (b - a) - 0.3, EL_H - 2.4), loc=(0, (a + b) / 2, EL_H / 2 + 0.3), m=M("luftm", (0.5, 0.8, 1.0), 0, 0.2, emit=(0.4, 0.75, 1.0), estr=1.2, alpha=0.3))
        arrows.append(arrow("g", (40, 0, 30), (0, 0, -1), 18, 2.0, GLOW))
        arrows.append(arrow("a", (-40, 0, -2), (0, 0, 1), 22, 2.2, GLOW_B))
    c, tg = cam((-260, -170, 60), (0, 0, 4), 30)
    def fn(f, u):
        K(c, f, loc=lerpv((-260, -170, 60), (-220, -150, 46), ease(u)))
        lvl = 2 + 18 * ease(seg(u, 0.0, 0.85)) if v == "flut" else 16.0
        if water is not None: K(water, f, loc=(0, 0, lvl / 2), s=(1, 1, lvl))
        if v == "flut": K(el.root, f, loc=(0, 0, 0.3 + max(0, lvl - 8.2) * 1.0))
        if v == "luft": K(el.root, f, loc=(0, 0, 8.0))
        for i, a in enumerate(arrows): K(a, f, s=max(0.01, ease(seg(u, 0.1 + 0.3 * i, 0.4 + 0.3 * i))))
    frames(fn)

# ---------------- innen: im fertigen Tunnel ----------------
def s_innen():
    v = VAR
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.0, 0.0, 1)
    wi = 11.2; h = 6.8
    L.box("fahrbahn", (2000, wi, 0.4), loc=(0, 0, -0.2), m=M("asphalt", (0.05, 0.05, 0.055), 0, 0.6))
    for s in (-1, 1): L.box(f"wand{s}", (2000, 0.6, h), loc=(0, s * (wi / 2 + 0.3), h / 2), m=M("tw", (0.75, 0.76, 0.78), 0, 0.4))
    L.box("decke", (2000, wi + 1.2, 0.6), loc=(0, 0, h + 0.3), m=M("td", (0.3, 0.3, 0.32), 0, 0.6))
    for i in range(-60, 60):
        L.box(f"st{i}", (3, 0.15, 0.05), loc=(i * 9, 0, 0.02), m=WEISS)
        L.box(f"lb{i}", (6, 0.3, 0.12), loc=(i * 9, -wi / 2 + 1.5, h - 0.05), m=GLOW_W)
        L.box(f"lr{i}", (6, 0.3, 0.12), loc=(i * 9, wi / 2 - 1.5, h - 0.05), m=GLOW_W)
    for i in range(-10, 10):
        L.box(f"fuge{i}", (0.15, wi + 1.0, h + 0.4), loc=(i * 217 / 9 * 4 + 3, 0, h / 2), m=M("fugeI", (0.4, 0.4, 0.42), 0.6, 0.3))
    for i in range(-20, 20):
        L.box(f"not{i}", (0.6, 0.1, 0.3), loc=(i * 50, -wi / 2, 1.2), m=M("ng", (0.1, 1, 0.3), 0, .4, emit=(0.1, 1, 0.3), estr=4))
    if v == "auto":
        car = L.empty("auto", (0, -2.8, 0))
        for nm, sz, lc, m in (("_k", (4.6, 1.85, 0.8), (0, 0, 0.6), M("lack", (0.5, 0.05, 0.03), 0.6, 0.25)), ("_d", (2.4, 1.7, 0.6), (-0.3, 0, 1.25), M("scheibe", (0.02, 0.02, 0.03), 0.2, 0.05))):
            o = L.box("car" + nm, sz, loc=lc, m=m); o.parent = car
        for s in (-1, 1):
            hl = L.point(f"sch{s}", (2.4, s * 0.7, 0.7), 60, col=(1, .95, .85), r=0.1); hl.parent = car
            tl = L.box(f"rl{s}", (0.05, 0.3, 0.12), loc=(-2.32, s * 0.7, 0.8), m=M("rueck", (1, 0, 0), 0, .4, emit=(1, 0.02, 0.0), estr=10)); tl.parent = car
        c, tg = cam((-30, 2.5, 2.0), (0, -2.5, 1.0), 24)
        def fn(f, u):
            x = lerp(-10, 140, u); K(car, f, loc=(x, -2.8, 0)); K(c, f, loc=(x - 16 + 4 * u, 2.2, 2.2)); K(tg, f, loc=(x + 8, -2.4, 1.0))
        frames(fn); return
    if v == "durch":
        for o in figur((0, 0, 0), 1.75): pass
        fg = [o for o in bpy.data.objects if o.name.startswith(("bein", "rumpf", "Sphere"))]
        root = L.empty("fig", (-20, 1.5, 0)); parent(fg, root)
        for o in fg: o.location.x -= 0;
        for i in range(-3, 4):
            L.box(f"rest{i}", (0.3, 0.8, h), loc=(i * 24.1 + 12, -wi / 2 + 0.4, h / 2), m=STAHL_D)
            L.box(f"om{i}", (0.6, wi, 0.25), loc=(i * 24.1 + 12, 0, 0.13), m=GLOW)
        c, tg = cam((-34, -3.5, 1.7), (0, 1.5, 1.4), 26)
        def fn(f, u):
            x = lerp(-20, 20, u); K(root, f, loc=(x, 1.5, 0.03 * abs(math.sin(u * 40))))
            K(c, f, loc=(x - 14, -3.5, 1.7)); K(tg, f, loc=(x + 4, 1.5, 1.3))
        frames(fn); return

# ---------------- Hintergrund + Thumbnail ----------------
def s_bg():
    if VAR == "dunkel":
        sky(0.8, 240, 0.45, 2.4); sea(amp=0.8); Element("el", (0, 0, -8), bulk=True); land("k", -6000, 6000, 2600, 4000, 12, GRAS)
        cam((-260, -150, 3.0), (0, 0, 0.5), 30)
    else:
        sky(12, 220, 0.35, 3.2); sea(amp=0.6); Element("el", (0, 0, -8), bulk=True); cam((-260, -150, 30), (0, 0, 0.5), 30)
def s_thumb():
    if VAR == "a":   # Dämmerung, Element schwimmt, Schlepper
        sky(-0.4, 245, 0.7, 2.6); sea(amp=0.7); Element("el", (0, 0, -8), bulk=True)
        tug("t1", (-150, -35, 0), 0.25); tug("t2", (-150, 35, 0), -0.25)
        for sx in (-1, 1): pontoon(f"p{sx}", (sx * (EL_L / 2 - 10), 0, 0))
        cam((-210, -120, 4), (0, 0, 2), 30)
    elif VAR == "b":  # unter Wasser: Element schwebt über dem Graben
        underwater(light=1.3); trench_world(length=1600); surface_from_below(46)
        Element("l0", (-EL_L / 2 - 0.6, 0, 0.2), gina=True); Element("n", (EL_L / 2 + 3, 0, 8), bulk=True)
        for i in range(8): L.cyl(f"s{i}", 0.22, 30, loc=(EL_L / 2 + 3 + (-1 if i < 4 else 1) * (EL_L / 2 - 10), [-16, 16][i % 2], 32), m=STAHL, verts=6)
        cam((70, -90, 6), (20, 0, 6), 28)
    else:  # Fabrik: Element in der dunklen Halle, Gegenlicht
        hall_inside(dark=True); Element("el", (60, 0, 0), bulk=True); figur((-30, -30, 0), 1.8)
        bpy.data.objects["hall_key"].data.energy = 6000
        L.area("gegen", (200, 40, 20), 40, 120000, col=(1, .55, .25), target=(40, 0, 4))
        cam((-60, -70, 8), (40, 0, 4), 26)

S = {k[2:]: v for k, v in globals().items() if k.startswith("s_") and callable(v)}
S[SCN]()
for ob in list(bpy.data.objects):
    a = getattr(ob, "animation_data", None)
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
if os.environ.get("MW_DRY"): sys.exit(0)
os.makedirs(OUT, exist_ok=True)
sc.render.filepath = OUT + "/f_"
if len(sys.argv) > 6:
    f = int(sys.argv[6]); sc.frame_set(f); sc.render.filepath = OUT + f"/test_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    if os.environ.get("MW_RANGE"):
        a_, b_ = os.environ["MW_RANGE"].split("-"); sc.frame_start, sc.frame_end = int(a_), int(b_)
    bpy.ops.render.render(animation=True)
