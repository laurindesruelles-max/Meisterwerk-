"""Meisterwerk 008 – Kochertalbrücke: alle 3D-Szenen. Aufruf: python3 scenes.py <szene> <variante> <outdir> <frames> [still] [testframe]
Maßstab: 1 Blender-Einheit = 1 m. Brücke entlang X (−564 … +564), Talgrund (Kocher) z = 0, Fahrbahn-Oberkante z = 185,
Hohlkasten 8,6 × 6,5 m (z 178,5 … 185), Fahrbahnplatte 31,3 m breit auf Schrägstreben (alle 7,67 m), 8 Pfeiler bei x = ±69, ±207, ±345, ±483."""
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
    sc.view_settings.exposure = -2.4 if elev > 15 else -1.8 if elev > 6 else -0.8 if elev > 2 else 0.0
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

# =====================================================================================
# 008 Kochertalbrücke
# =====================================================================================
import numpy as np
RFPS = 8.0
DUR = max(N - 2, 1) / RFPS                       # Sekunden Echtzeit dieses Shots
XP = [-483.0, -345.0, -207.0, -69.0, 69.0, 207.0, 345.0, 483.0]
DECK, BOXB, BOXH, SLAB_B = 185.0, 8.6, 6.5, 31.3
PTOP = DECK - BOXH                                # 178,5 – Pfeilerkopf = Unterkante Hohlkasten
GD = [0, 75, 150, 207, 276, 345, 414, 483, 530, 564, 620, 800, 5000]
GZ = [0, 0, 6, 22, 42, 70, 100, 138, 160, 179, 183.5, 184.2, 184.5]
def G(d): return float(np.interp(abs(d), GD, GZ))
def vc(y): return 35 * math.sin(y / 260.0) + 15 * math.sin(y / 90.0)   # Talmitte (Mäander)
def ground(x, y=0.0): return G(x - vc(y))
BETON = tex_mat("beton08", (0.21, 0.205, 0.195), 0.16, 0.85, 0.06, 0.12)
BETON_ALT = tex_mat("beton_alt", (0.36, 0.35, 0.33), 0.25, 0.9, 0.08, 0.2)
BETON_NEU = tex_mat("beton_neu", (0.32, 0.31, 0.30), 0.08, 0.8, 0.06, 0.1)
ASPH = tex_mat("asphalt", (0.06, 0.06, 0.065), 0.25, 0.8, 0.3, 0.1)
WHITE_L = M("markierung", (0.8, 0.8, 0.8), 0, 0.5)
SCHAL = M("schalung", (0.85, 0.45, 0.05), 0.2, 0.5)
HAUS = M("haus", (0.75, 0.70, 0.62), 0, 0.8); DACH = M("dach", (0.35, 0.12, 0.08), 0, 0.7)
def glowmat(name, col=ORANGE, a=0.35, e=3.0):
    return M(name, (1, .5, .2), 0, 0.4, emit=col, estr=e, alpha=a)

def terrain_mat():
    m = bpy.data.materials.new("gelaende"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.012; nz.inputs["Detail"].default_value = 6
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 0.006; nt.links.new(geo.outputs["Position"], vor.inputs["Vector"])
    def mix(fac, a, b_):
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        if isinstance(fac, float): mx.inputs["Factor"].default_value = fac
        else: nt.links.new(fac, mx.inputs["Factor"])
        for k, v in (("A", a), ("B", b_)):
            if isinstance(v, tuple): mx.inputs[k].default_value = (*v, 1)
            else: nt.links.new(v, mx.inputs[k])
        return mx.outputs["Result"]
    def mr(src, a, b_):
        r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = a; r.inputs["From Max"].default_value = b_
        nt.links.new(src, r.inputs["Value"]); return r.outputs["Result"]
    wald = mix(nz.outputs["Fac"], (0.025, 0.045, 0.02), (0.05, 0.075, 0.03))
    wiese = mix(nz.outputs["Fac"], (0.10, 0.16, 0.05), (0.16, 0.20, 0.08))
    feld = mix(vor.outputs["Color"], (0.20, 0.20, 0.08), (0.30, 0.24, 0.12))
    c1 = mix(mr(sp.outputs["Z"], 3.0, 12.0), wiese, wald)
    c2 = mix(mr(sp.outputs["Z"], 168.0, 180.0), c1, feld)
    nt.links.new(c2, b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def world(trees=True, size=4200, res=340, cut=None, river=True):
    """Kochertal: Gelände (Profil G quer zum Tal), Kocher, Wald an den Hängen, Felder oben."""
    YL = 3.0
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res, y_subdivisions=int(res * 1.7), size=1, location=(0, 0, 0)); t = bpy.context.active_object; t.name = "gelaende"
    me = t.data; rng = np.random.default_rng(3)
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    co[:, 0] *= size; co[:, 1] *= size * YL
    xs, ys = co[:, 0], co[:, 1]
    cen = 35 * np.sin(ys / 260.0) + 15 * np.sin(ys / 90.0)
    z = np.interp(np.abs(xs - cen), GD, GZ)
    z += (np.sin(xs / 37.0 + ys / 53.0) * 2.0 + np.sin(ys / 23.0) * 1.2) * np.clip(z / 20.0, 0, 1) * np.clip((184 - z) / 10, 0, 1)
    far = np.clip((np.abs(ys) - 3800.0) / 1800.0, 0, 1); far = far * far * (3 - 2 * far)
    z = z + (184.0 - z) * far
    co[:, 2] = z; me.vertices.foreach_set("co", co.ravel()); me.update()
    for p in me.polygons: p.use_smooth = True
    L.setmat(t, terrain_mat())
    vg = t.vertex_groups.new(name="wald")
    idx = [i for i in range(len(z)) if 6 < z[i] < 176 and not (cut and abs(xs[i]) < cut[0] and abs(ys[i]) < cut[1])]
    vg.add(idx, 1.0, "REPLACE")
    R_ = 30000.0; e2 = size / 2 - 5; e3 = size * YL / 2 - 5
    fm = M("fern", (0.10, 0.12, 0.06), 0, 0.95)
    for nm, sx, sy, lx, ly in (("n", 2 * R_, R_ - e3, 0, (R_ + e3) / 2 + 80), ("s", 2 * R_, R_ - e3, 0, -(R_ + e3) / 2 - 80),
                               ("o", R_ - e2, 2 * e3, (R_ + e2) / 2, 0), ("w", R_ - e2, 2 * e3, -(R_ + e2) / 2, 0)):
        L.box("fern_" + nm, (sx, sy, 1), loc=(lx, ly, 183.8), m=fm)
    if river:
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=4, y_subdivisions=300, size=1, location=(0, 0, 0)); r = bpy.context.active_object; r.name = "kocher"
        rc = np.zeros(len(r.data.vertices) * 3); r.data.vertices.foreach_get("co", rc); rc = rc.reshape(-1, 3)
        yy = rc[:, 1] * size * YL; rc[:, 0] = rc[:, 0] * 26 + 35 * np.sin(yy / 260.0) + 15 * np.sin(yy / 90.0); rc[:, 1] = yy; rc[:, 2] = 0.6
        r.data.vertices.foreach_set("co", rc.ravel()); r.data.update(); L.setmat(r, water_mat("kocher_w", (0.01, 0.025, 0.02), 0.6)); r.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.25
    if trees:
        bpy.ops.mesh.primitive_cone_add(radius1=3.2, radius2=0, depth=13, vertices=7, location=(0, 0, -500)); tr = bpy.context.active_object; tr.name = "baum"
        L.setmat(tr, M("nadel", (0.02, 0.05, 0.02), 0, 0.9))
        bpy.ops.mesh.primitive_ico_sphere_add(radius=4.0, subdivisions=1, location=(0, 0, -520)); lb = bpy.context.active_object; lb.name = "laub"
        L.setmat(lb, M("laubm", (0.05, 0.08, 0.025), 0, 0.9)); lb.scale = (1, 1, 1.3)
        col = bpy.data.collections.new("baeume"); sc.collection.children.link(col)
        for o in (tr, lb):
            sc.collection.objects.unlink(o); col.objects.link(o); o.location = (0, 0, 0)
        col.hide_render = False
        ps = t.modifiers.new("ps", "PARTICLE_SYSTEM"); pset = ps.particle_system.settings
        pset.type = "HAIR"; pset.use_advanced_hair = True; pset.count = int(os.environ.get("MW_TREES", "40000")); pset.hair_length = 1.0
        pset.render_type = "COLLECTION"; pset.instance_collection = col; pset.use_collection_pick_random = True
        pset.particle_size = 1.0; pset.size_random = 0.5; pset.use_rotations = True; pset.rotation_mode = "OB_Z"; pset.phase_factor_random = 2.0
        pset.distribution = "RAND"; pset.use_even_distribution = True
        ps.particle_system.vertex_group_density = "wald"
        for o in (tr, lb): o.hide_viewport = True
    return t

# ---------- Brücke ----------
def pier(name, x, h=None, grow=1.0, m=None, hollow=False):
    """Hohlpfeiler: oben 5,0 (x) × 8,6 (y), nach unten gekrümmt breiter bis max. 9,5 × 15 (beim höchsten)."""
    zb = ground(x) - 2.0; h = h or (PTOP - zb); fr = min(1.0, h / 180.0)
    bx, by = 5.0 + 4.5 * fr, 8.6 + 6.4 * fr
    bm = bmesh.new(); rings = []
    nlev = 14
    for k in range(nlev + 1):
        s = k / nlev; w = (1 - s) ** 2.2
        hx = (5.0 + (bx - 5.0) * w) / 2; hy = (8.6 + (by - 8.6) * w) / 2; zz = zb + s * h
        rings.append([bm.verts.new((x + sx * hx, sy * hy, zz)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for a, b in zip(rings, rings[1:]):
        for i in range(4): bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(rings[-1]); bm.faces.new(list(reversed(rings[0])))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = L.link(bpy.data.objects.new(name, me)); L.setmat(ob, m or BETON)
    bv = ob.modifiers.new("bv", "BEVEL"); bv.width = 0.25; bv.segments = 2
    return ob, zb, h

def strut_array(name, x0, x1, side, m=None, count=None):
    """Schrägstreben einer Seite: von der Kastenunterkante (y=±4,3, z=179,2) zur Plattenunterseite (y=±13,8, z=184,4)."""
    dy, dz = 13.8 - 4.3, 184.4 - 179.2; ln = math.hypot(dy, dz)
    ang = math.atan2(dz, dy)
    o = L.box(name, (0.55, 0.75, ln), loc=(x0, side * (4.3 + dy / 2), 179.2 + dz / 2), m=m or BETON)
    o.rotation_euler = (side * (ang - pi / 2), 0, 0)
    ar = o.modifiers.new("arr", "ARRAY"); ar.use_relative_offset = False; ar.use_constant_offset = True
    ar.constant_offset_displace = (7.67, 0, 0); ar.count = count if count is not None else int((x1 - x0) / 7.67) + 1
    return o

def deck_parts(x0=-564.0, x1=564.0, wings=True, m=None, lanes=True, rails=True, six=False):
    """Hohlkasten + Fahrbahnplatte + Streben + Kappen + Geländer + Markierung."""
    m = m or BETON; Lx = x1 - x0; xc = (x0 + x1) / 2; out = {}
    out["box"] = L.box("kasten", (Lx, BOXB, BOXH - 0.45), loc=(xc, 0, PTOP + (BOXH - 0.45) / 2), m=m)
    if not wings:
        out["top"] = L.box("kastendecke", (Lx, BOXB + 0.6, 0.45), loc=(xc, 0, DECK - 0.225), m=m); return out
    out["slab"] = L.box("platte", (Lx, SLAB_B, 0.45), loc=(xc, 0, DECK - 0.225), m=m)
    out["struts"] = [strut_array(f"strebe{s}", x0 + 3.8, x1, s, m) for s in (-1, 1)]
    for s in (-1, 1):
        L.box(f"kappe{s}", (Lx, 2.0, 0.35), loc=(xc, s * 14.65, DECK + 0.17), m=BETON_NEU)
        if rails:
            L.box(f"gel{s}", (Lx, 0.1, 0.1), loc=(xc, s * 15.5, DECK + 1.3), m=STAHL)
            p = L.box(f"gelp{s}", (0.08, 0.08, 1.2), loc=(x0 + 1, s * 15.5, DECK + 0.75), m=STAHL)
            a = p.modifiers.new("a", "ARRAY"); a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (2.5, 0, 0); a.count = int(Lx / 2.5)
    L.box("asphalt", (Lx, 27.0, 0.08), loc=(xc, 0, DECK + 0.04), m=ASPH)
    L.box("mittelwand", (Lx, 0.6, 0.85), loc=(xc, 0, DECK + 0.45), m=BETON_NEU)
    if lanes:
        lane_w = 3.5 if six else 3.75
        for s in (-1, 1):
            for yy in ([1.0, 1 + 3 * lane_w] if six else [1.0, 1 + 2 * lane_w]):
                L.box(f"rand{s}{yy}", (Lx, 0.2, 0.02), loc=(xc, s * yy, DECK + 0.09), m=WHITE_L)
            for k in range(1, 3 if six else 2):
                d_ = L.box(f"str{s}{k}", (6, 0.15, 0.02), loc=(x0 + 3, s * (1 + k * lane_w), DECK + 0.09), m=WHITE_L)
                a = d_.modifiers.new("a", "ARRAY"); a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (18, 0, 0); a.count = int(Lx / 18)
    return out

def bridge(full=True, m=None, six=False):
    piers = [pier(f"pf{i}", x, m=m)[0] for i, x in enumerate(XP)]
    parts = deck_parts(m=m, six=six)
    for s in (-1, 1):   # Widerlager
        L.box(f"wl{s}", (24, 34, 14), loc=(s * 576, 0, DECK - 7.2), m=m or BETON)
    return piers, parts

def road(z=DECK, x_from=564, x_to=2200):
    for s in (-1, 1):
        xc = s * (x_from + x_to) / 2; Lx = x_to - x_from
        L.box(f"damm{s}", (Lx, 46, 6), loc=(xc, 0, z - 3.2), m=M("damm", (0.12, 0.14, 0.07), 0, 0.95))
        L.box(f"bahn{s}", (Lx, 29, 0.1), loc=(xc, 0, z + 0.02), m=ASPH)
        L.box(f"mw{s}", (Lx, 0.6, 0.85), loc=(xc, 0, z + 0.45), m=BETON_NEU)
        for yy in (1.0, 8.5):
            for sg in (-1, 1): L.box(f"rl{s}{yy}{sg}", (Lx, 0.2, 0.02), loc=(xc, sg * yy, z + 0.09), m=WHITE_L)

# ---------- Verkehr ----------
VCOL = [(0.8, 0.8, 0.8), (0.55, 0.57, 0.6), (0.1, 0.18, 0.45), (0.5, 0.08, 0.05), (0.85, 0.85, 0.82), (0.15, 0.3, 0.2), (0.75, 0.55, 0.1)]
_vm = {}
def vmat(i):
    if i not in _vm: _vm[i] = M(f"lack{i}", VCOL[i % len(VCOL)], 0.4, 0.35)
    return _vm[i]
HEAD = M("scheinw", (1, 1, 1), 0, 0.3, emit=(1, 0.92, 0.8), estr=25.0)
TAIL = M("rueckl", (1, 0, 0), 0, 0.3, emit=(1, 0.05, 0.02), estr=18.0)
def vehicle(name, kind, ci, lights=False):
    root = L.empty(name, (0, 0, 0))
    if kind == "lkw":
        tr = L.box(name + "_t", (13.6, 2.55, 3.4), loc=(-2.0, 0, 2.1), m=vmat(ci)); tr.parent = root
        cb = L.box(name + "_c", (2.4, 2.5, 3.0), loc=(6.4, 0, 1.9), m=vmat(ci + 3)); cb.parent = root
        ws = L.box(name + "_w", (0.1, 2.2, 1.0), loc=(7.62, 0, 2.6), m=M("glas", (0.02, 0.02, 0.03), 0.5, 0.05)); ws.parent = root
        for xx in (-7, -5.5, -4, 5.5): 
            w_ = L.box(name + f"_r{xx}", (1.0, 2.6, 1.0), loc=(xx, 0, 0.5), m=GUMMI); w_.parent = root
        fx, rx, hz = 7.6, -8.85, 1.0
    else:
        bd = L.box(name + "_b", (4.5, 1.8, 0.75), loc=(0, 0, 0.6), m=vmat(ci)); bd.parent = root
        tp = L.box(name + "_d", (2.4, 1.6, 0.6), loc=(-0.3, 0, 1.25), m=M("glas2", (0.03, 0.03, 0.04), 0.5, 0.1)); tp.parent = root
        fx, rx, hz = 2.26, -2.26, 0.65
    if lights:
        for sy in (-1, 1):
            h = L.box(name + f"_h{sy}", (0.05, 0.3, 0.15), loc=(fx, sy * 0.85, hz), m=HEAD); h.parent = root
            t_ = L.box(name + f"_tl{sy}", (0.05, 0.3, 0.15), loc=(rx, sy * 0.85, hz), m=TAIL); t_.parent = root
    return root
def traffic(n=28, x0=-2000, x1=2000, lights=False, seed=7, dens=1.0, six=False, start_empty=False, xmin=None):
    """Fahrzeuge in beiden Richtungen; Lkw rechts (langsam), Pkw links (schnell). Position je Frame linear (Echtzeit)."""
    rng = random.Random(seed); out = []
    lane_w = 3.5 if six else 3.75
    for i in range(int(n * dens)):
        dirn = 1 if i % 2 == 0 else -1
        lk = rng.random() < 0.3
        lane = (2 if six else 1) if lk else rng.choice([0, 1] if not six else [0, 1])
        y = -dirn * (1 + lane_w * (lane + 0.5))
        v = (22 if lk else rng.uniform(30, 38))
        xs = rng.uniform(x0, x1) if not start_empty else (x0 - rng.uniform(0, 600)) if dirn > 0 else (x1 + rng.uniform(0, 600))
        ob = vehicle(f"v{i}", "lkw" if lk else "pkw", rng.randrange(7), lights)
        ob.rotation_euler = (0, 0, 0 if dirn > 0 else pi)
        for f in (1, N):
            t_ = (f - 1) / RFPS; xx = xs + dirn * v * t_
            span = x1 - x0
            K(ob, f, loc=(xx, y, DECK + 0.1))
        out.append(ob)
    return out

def tower_crane(name, loc, h=60.0, jib=45.0, rot0=0.0):
    root = L.empty(name, loc)
    mast = L.box(name + "_m", (2.2, 2.2, h), loc=(0, 0, h / 2), m=GELB); mast.parent = root
    turn = L.empty(name + "_dreh", (0, 0, h)); turn.parent = root; turn.rotation_euler = (0, 0, rot0)
    for nm, sz, lc, m_ in (("_j", (jib, 1.6, 1.8), (jib / 2 - 6, 0, 1.5), GELB), ("_g", (10, 2, 1.4), (-10, 0, 1.5), GELB),
                           ("_ca", (3, 2.5, 2.5), (-14, 0, -0.5), STAHL_D), ("_k", (2.5, 2.5, 3), (0, 0, 0.5), WEISS)):
        o = L.box(name + nm, sz, loc=lc, m=m_); o.parent = turn
    hook = L.cyl(name + "_seil", 0.05, 20, loc=(jib * 0.7, 0, -9), m=STAHL_D, verts=6); hook.parent = turn
    return root, turn

def form_platform(name, x, z, scale=1.0):
    """Kletterschalung am Pfeilerkopf: Schalwände + Arbeitsbühne + Geländer."""
    root = L.empty(name, (x, 0, z)); fr = 1.0
    for sx, sy, sz_, lc in ((7.0, 0.5, 5.0, (0, -5.0, 2.5)), (7.0, 0.5, 5.0, (0, 5.0, 2.5)), (0.5, 10.4, 5.0, (-3.5, 0, 2.5)), (0.5, 10.4, 5.0, (3.5, 0, 2.5))):
        o = L.box(name + f"_s{lc}", (sx, sy, sz_), loc=lc, m=SCHAL); o.parent = root
    pl = L.box(name + "_b", (11, 14.4, 0.3), loc=(0, 0, -0.6), m=STAHL_D); pl.parent = root
    for s in (-1, 1):
        g = L.box(name + f"_g{s}", (11, 0.08, 1.1), loc=(0, s * 7.2, 0.0), m=GELB); g.parent = root
    return root

def traveller(name, x, dirn):
    """Vorbauwagen (Freivorbau): Stahlrahmen über dem Kasten, hängende Schalung."""
    root = L.empty(name, (x, 0, PTOP))
    for nm, sz, lc in (("_o1", (7, 0.6, 0.8), (dirn * 2.0, -3.6, 8.2)), ("_o2", (7, 0.6, 0.8), (dirn * 2.0, 3.6, 8.2)),
                       ("_v1", (0.5, 0.5, 4.0), (dirn * -1.0, -3.6, 6.4)), ("_v2", (0.5, 0.5, 4.0), (dirn * -1.0, 3.6, 6.4)),
                       ("_v3", (0.5, 0.5, 4.0), (dirn * 5.0, -3.6, 6.4)), ("_v4", (0.5, 0.5, 4.0), (dirn * 5.0, 3.6, 6.4)),
                       ("_q", (0.6, 7.8, 0.6), (dirn * 5.0, 0, 8.4))):
        o = L.box(name + nm, sz, loc=lc, m=GELB); o.parent = root
    for nm, sz, lc in (("_su", (5, 10.0, 0.4), (dirn * 2.6, 0, -0.6)), ("_sl", (5, 0.4, 7.2), (dirn * 2.6, -5.0, 3.0)), ("_sr", (5, 0.4, 7.2), (dirn * 2.6, 5.0, 3.0))):
        o = L.box(name + nm, sz, loc=lc, m=SCHAL); o.parent = root
    return root

def arm(name, xk, dirn, m=None):
    """Kragarm-Stück (Freivorbau): Mesh von 0 … dirn·1 in x, Länge per scale.x (Material in Weltkoordinaten bleibt stabil)."""
    bm = bmesh.new()
    vs = [bm.verts.new((x_, y_, z_)) for x_ in (0, dirn) for y_ in (-BOXB / 2, BOXB / 2) for z_ in (PTOP, DECK)]
    for f_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([vs[i] for i in f_])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = L.link(bpy.data.objects.new(name, me)); ob.location = (xk, 0, 0); L.setmat(ob, m or BETON)
    return ob

def sky08(elev=3.0, rot=250.0, strength=0.4, sun=3.0):
    s = sky(elev, rot, strength, sun)
    return s
def house(loc, rot=0.0):
    root = L.empty("haus", loc); root.rotation_euler = (0, 0, rot)
    b = L.box("haus_k", (9, 7, 5.6), loc=(0, 0, 2.8), m=HAUS); b.parent = root
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-4.8, -3.8, 5.6), (4.8, -3.8, 5.6), (4.8, 3.8, 5.6), (-4.8, 3.8, 5.6), (-4.8, 0, 8.6), (4.8, 0, 8.6))]
    for f_ in ((0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)): bm.faces.new([vs[i] for i in f_])
    me = bpy.data.meshes.new("dach"); bm.to_mesh(me); bm.free(); d = L.link(bpy.data.objects.new("dach", me)); L.setmat(d, DACH); d.parent = root
    for i, (x_, z_) in enumerate(((-2.5, 1.6), (2.5, 1.6), (-2.5, 4.2), (2.5, 4.2))):
        w_ = L.box(f"fen{i}", (1.4, 0.1, 1.2), loc=(x_, -3.52, z_), m=M("fen", (0.05, 0.06, 0.08), 0.3, 0.1)); w_.parent = root
    return root

# =====================================================================================
# Szenen
# =====================================================================================
ALT = VAR.endswith("2"); BASEVAR = VAR[:-1] if ALT else VAR
def path(c, tg, P, T=None):
    if ALT:
        P = [(-p[0], p[1] * 1.08, p[2]) for p in P]; T = [(-p[0], p[1], p[2]) for p in T] if T else T
    """Kamera über Stützpunkte P (und Ziele T), weich interpoliert über alle Frames."""
    def at(pts, u):
        n = len(pts) - 1; x = min(u * n, n - 1e-6); i = int(x); w = ease(x - i) if n > 1 else ease(u)
        if n == 1: w = ease(u)
        return lerpv(pts[i], pts[i + 1], w if n > 1 else ease(u))
    def fn(f, u):
        K(c, f, loc=at(P, u))
        if T: K(tg, f, loc=at(T, u))
    frames(fn)

def s_tal():
    v = BASEVAR
    night = v == "nacht"
    if v in ("hook", "rahmen", "unten", "lkw"): sky(2.0, 250, 0.5, 2.6)
    elif night: sky(-2.5, 250, 0.6, 0.0); sc.view_settings.exposure = 1.6
    elif v in ("kocher", "serpentine", "wettbewerb"): sky(9, 120, 0.4, 3.0)
    elif v in ("fertig",): sky(14, 140, 0.35, 3.2)
    else: sky(22, 200, 0.35, 3.2)
    nobridge = v in ("kocher", "serpentine", "wettbewerb")
    world(trees=True)
    road()
    if not nobridge:
        bridge(six=v in ("abriss2",))
    if v in ("hook", "rahmen", "lkw", "ueber", "unten", "hoehe", "nacht", "abriss", "pruef", "streben", "denkmal", "sechs"):
        traffic(70 if v in ("ueber", "abriss") else 46, lights=v in ("hook", "rahmen", "nacht", "unten", "lkw"), seed=hash(v) % 97)
    if v == "hook":      # Dämmerung: Kamera gleitet knapp über dem Wald auf die Brücke zu und steigt
        c, tg = cam((-150, -1150, 60), (0, 0, 150), 30)
        path(c, tg, [(-150, -1150, 60), (-80, -520, 120), (-20, -140, 170)], [(0, 0, 150), (0, 0, 175), (60, 0, 185)])
    elif v == "rahmen":  # Rahmen am Ende: von der Brücke weg, ganze Länge im Abendlicht
        c, tg = cam((40, -90, 188), (0, 0, 185), 26)
        path(c, tg, [(40, -90, 188), (-120, -700, 210), (-300, -1500, 260)], [(0, 0, 185), (0, 0, 170), (0, 0, 150)])
    elif v == "lkw":     # Fahrbahnhöhe, seitlich außen: Lkw donnern vorbei, Tal darunter
        c, tg = cam((-60, -46, 183.0), (40, -4, 186), 28)
        path(c, tg, [(-60, -46, 183.0), (-20, -44, 183.6)], [(40, -4, 186), (80, -4, 186)])
    elif v == "ueber":   # hohe Luftaufnahme, ganze Länge
        c, tg = cam((-900, -1100, 620), (0, 0, 120), 30)
        path(c, tg, [(-900, -1100, 620), (300, -1250, 560)], [(0, 0, 120), (0, 0, 120)])
    elif v == "abriss":  # Hochebene: kleine Überführungen über die A6 (werden ersetzt), die große bleibt
        for i, xx in enumerate((-1500, -1050, 950, 1400, 1900)):
            gm = glowmat(f"g{i}", ORANGE, 0.85, 2.5)
            L.box(f"ueb{i}", (14, 70, 2.2), loc=(xx, 0, DECK + 7.0), m=gm)
            for s in (-1, 1): L.box(f"uebp{i}{s}", (2, 2, 6.5), loc=(xx, s * 22, DECK + 3.2), m=gm)
            a_ = alpha(gm); e_ = estr(gm)
            for f in range(1, N + 1, 3):
                u = (f - 1) / max(N - 1, 1); p = 0.5 + 0.5 * math.sin(u * 14 + i)
                KV(e_, f, 1.0 + 3.0 * p)
        c, tg = cam((-2200, -420, 330), (-700, 0, 180), 28)
        path(c, tg, [(-2200, -420, 330), (-1900, -560, 300)], [(-700, 0, 180), (-300, 0, 180)])
    elif v == "unten":   # Talgrund am Kocher, Blick steil nach oben
        c, tg = cam((40, -140, 4), (0, 0, 180), 20)
        path(c, tg, [(40, -140, 4), (25, -90, 6)], [(-30, 0, 160), (20, 0, 182)])
    elif v == "hoehe":   # Seitenansicht: Kirchturm (161,5 m) und Statue (93 m) wachsen neben dem höchsten Pfeiler
        gm1 = glowmat("turmg", (1, .55, .2), 0.6, 1.8); gm2 = glowmat("statg", (1, .7, .35), 0.6, 1.8)
        tw = L.empty("turm", (-150, -60, 0))
        for nm, sz, lc in (("_s", (16, 16, 100), (0, 0, 50)), ("_o", (11, 11, 30), (0, 0, 115))):
            o = L.box("turm" + nm, sz, loc=lc, m=gm1); o.parent = tw
        bpy.ops.mesh.primitive_cone_add(radius1=6.5, radius2=0.3, depth=31.5, vertices=8, location=(0, 0, 145.75)); sp_ = bpy.context.active_object; L.setmat(sp_, gm1); sp_.parent = tw
        st = L.empty("statue", (150, -60, 0))
        for nm, sz, lc in (("_p", (20, 20, 46), (0, 0, 23)), ("_k", (9, 8, 36), (0, 0, 64)), ("_a", (2.2, 2.2, 14), (3.5, 0, 87))):
            o = L.box("st" + nm, sz, loc=lc, m=gm2); o.parent = st
        o = L.cyl("st_kopf", 3, 5, loc=(0, 0, 84), m=gm2); o.parent = st
        def fn(f, u):
            K(tw, f, s=(1, 1, max(0.001, ease(seg(u, 0.05, 0.4))))); K(st, f, s=(1, 1, max(0.001, ease(seg(u, 0.45, 0.75)))))
        frames(fn)
        c, tg = cam((0, -560, 100), (0, 0, 98), 30)
        path(c, tg, [(0, -560, 100), (10, -520, 102)], [(0, 0, 98), (0, 0, 100)])
    elif v == "kocher":  # Flug tief über dem Kocher durchs Tal (noch ohne Brücke), am Ende Laserlinie in 185 m Höhe
        ln = L.box("linie", (1128, 0.8, 0.8), loc=(0, 0, DECK), m=GLOW); 
        def fn(f, u): K(ln, f, s=(max(0.001, ease(seg(u, 0.6, 0.95))), 1, 1))
        frames(fn)
        c, tg = cam((vc(-900), -900, 25), (vc(-500), -500, 20), 26)
        path(c, tg, [(vc(-900), -900, 25), (vc(-450), -450, 40), (-60, -260, 110)], [(vc(-500), -500, 20), (0, 0, 60), (0, 0, 175)])
    elif v == "serpentine":  # Geister-Serpentine ins Tal und wieder hinauf
        pts = []
        for s in (-1, 1):
            pass
        cu = bpy.data.curves.new("serp", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY")
        P_ = [(-900, 0), (-560, 0), (-520, 60), (-480, -60), (-420, 60), (-360, -60), (-280, 60), (-180, -40), (-60, 30), (60, -30), (180, 40), (280, -60), (360, 60), (420, -60), (480, 60), (520, -60), (560, 0), (900, 0)]
        sp.points.add(len(P_) - 1)
        for i, (x_, y_) in enumerate(P_): sp.points[i].co = (x_, y_, ground(x_, y_) + 2.5, 1)
        cu.bevel_depth = 3.0; cu.bevel_resolution = 1; cu.use_fill_caps = True
        ob = L.link(bpy.data.objects.new("serp", cu)); gm = glowmat("serpg", ORANGE, 0.8, 3.0); ob.data.materials.append(gm)
        ln = L.box("linie", (1128, 1.2, 1.2), loc=(0, 0, DECK), m=GLOW_W)
        def fn(f, u):
            cu.bevel_factor_end = ease(seg(u, 0.02, 0.5)); cu.keyframe_insert("bevel_factor_end", frame=f)
            KV(alpha(gm), f, 0.8 * (1 - ease(seg(u, 0.55, 0.7))) + 0.001)
            K(ln, f, s=(max(0.001, ease(seg(u, 0.68, 0.95))), 1, 1))
        frames(fn)
        c, tg = cam((-700, -1300, 420), (0, 0, 90), 30)
        path(c, tg, [(-700, -1300, 420), (-300, -1350, 380)], [(0, 0, 90), (0, 0, 110)])
    elif v == "wettbewerb":  # Hängebrücke, Bogenbrücke als Geister – dann die Balkenbrücke
        g1 = glowmat("hg", (0.4, .7, 1), 0.5, 2.0); g2 = glowmat("bg", (0.4, .7, 1), 0.5, 2.0)
        hb = L.empty("haenge", (0, 0, 0)); ab = L.empty("bogen", (0, 0, 0))
        for s in (-1, 1):
            o = L.box(f"pyl{s}", (8, 30, 260), loc=(s * 380, 0, ground(s * 380) + 130), m=g1); o.parent = hb
        o = L.box("h_deck", (1128, 30, 4), loc=(0, 0, DECK), m=g1); o.parent = hb
        cu = bpy.data.curves.new("kab", "CURVE"); cu.dimensions = "3D"
        for yy in (-14, 14):
            sp = cu.splines.new("POLY"); xs_ = np.linspace(-564, 564, 41); sp.points.add(len(xs_) - 1)
            for i, x_ in enumerate(xs_):
                zz = (DECK + 4 + 10) if abs(x_) > 380 else DECK + 14 + 90 * ((x_ / 380) ** 2)
                if abs(x_) > 380: zz = DECK + 104 - 90 * ((abs(x_) - 380) / 184)
                sp.points[i].co = (x_, yy, zz, 1)
        cu.bevel_depth = 1.0; kb = L.link(bpy.data.objects.new("kab", cu)); cu.materials.append(g1); kb.parent = hb
        cu2 = bpy.data.curves.new("bog", "CURVE"); cu2.dimensions = "3D"
        sp = cu2.splines.new("POLY"); xs_ = np.linspace(-420, 420, 41); sp.points.add(len(xs_) - 1)
        for i, x_ in enumerate(xs_): sp.points[i].co = (x_, 0, ground(420) + (DECK - 8 - ground(420)) * (1 - (x_ / 420) ** 2) ** 0.8, 1)
        cu2.bevel_depth = 6.0; bo = L.link(bpy.data.objects.new("bogen_c", cu2)); cu2.materials.append(g2); bo.parent = ab
        o = L.box("b_deck", (1128, 30, 4), loc=(0, 0, DECK), m=g2); o.parent = ab
        piers_, parts = bridge()
        real = piers_ + [o_ for o_ in bpy.data.objects if o_.name.startswith(("kasten", "platte", "strebe", "kappe", "gel", "asphalt", "mittelwand", "rand", "str", "wl"))]
        def fn(f, u):
            K(hb, f, s=(1, 1, max(0.001, 1 if seg(u, 0.0, 0.08) >= 1 and u < 0.32 else (ease(seg(u, 0, 0.08)) if u < 0.1 else 1 - ease(seg(u, 0.28, 0.34))))))
            K(ab, f, s=(1, 1, max(0.001, ease(seg(u, 0.36, 0.44)) * (1 - ease(seg(u, 0.6, 0.66))))))
            for o_ in real: K(o_, f, s=(1, 1, max(0.001, ease(seg(u, 0.68, 0.9)))))
        for o_ in real:   # Brücke wächst aus der Fahrbahnhöhe heraus (Ursprung oben)
            pass
        frames(fn)
        c, tg = cam((-150, -1050, 250), (0, 0, 130), 30)
        path(c, tg, [(-150, -1050, 250), (120, -1000, 235)], [(0, 0, 130), (0, 0, 135)])
    elif v == "nacht":   # Nacht: Lichterströme über dem dunklen Tal
        L.area("mond", (0, -2000, 2000), 800, 2e7, col=(0.5, 0.6, 0.9), target=(0, 0, 100))
        c, tg = cam((-260, -900, 150), (0, 0, 170), 32)
        path(c, tg, [(-260, -900, 150), (-160, -950, 160)], [(0, 0, 170), (60, 0, 175)])
    elif v == "fertig":  # 18.12.1979: die ersten Autos rollen über die leere Brücke
        traffic(8, x0=-700, x1=700, seed=3, start_empty=True)
        c, tg = cam((-700, -60, 205), (-450, 0, 186), 30)
        path(c, tg, [(-700, -60, 205), (-200, -70, 200)], [(-450, 0, 186), (100, 0, 186)])
    elif v == "pruef":   # Brückenuntersichtgerät: Arm klappt über das Geländer unter die Fahrbahn
        root = L.empty("bug", (-150, -11, DECK + 0.1))
        tk = L.box("bug_t", (11, 2.5, 3.2), loc=(0, 0, 1.9), m=GELB); tk.parent = root
        L.box("bug_c", (2.4, 2.5, 2.8), loc=(6.6, 0, 1.6), m=WEISS).parent = root
        a1 = L.empty("a1", (0, -1.2, 3.6)); a1.parent = root
        L.box("a1b", (1.0, 7.0, 1.0), loc=(0, -3.5, 0), m=GELB).parent = a1
        a2 = L.empty("a2", (0, -7.0, 0)); a2.parent = a1
        L.box("a2b", (1.0, 1.0, 12.0), loc=(0, 0, -6), m=GELB).parent = a2
        a3 = L.empty("a3", (0, 0, -12)); a3.parent = a2
        L.box("a3b", (1.0, 16, 1.0), loc=(0, 8, 0), m=GELB).parent = a3
        bk = L.box("korb", (2.4, 2.4, 1.1), loc=(0, 16, 0.6), m=GELB); bk.parent = a3
        figur((0, 16, 0.0), 1.8, root=a3)
        def fn(f, u):
            K(a1, f, rot=(0, 0, 0)); K(a2, f, rot=(-pi / 2 * (1 - ease(seg(u, 0.05, 0.45))), 0, 0))
            K(a3, f, rot=(0, 0, pi * (1 - ease(seg(u, 0.35, 0.8)))))
        frames(fn)
        c, tg = cam((-110, -70, 168), (-150, -8, 178), 26)
        path(c, tg, [(-110, -70, 168), (-125, -55, 172)], [(-150, -8, 178), (-150, -2, 178)])
    elif v == "streben":  # unter der Fahrbahn: Reihe der Schrägstreben, oben rollt der Verkehr
        c, tg = cam((-260, -40, 168), (-120, -8, 181), 26)
        path(c, tg, [(-260, -40, 168), (-200, -42, 171)], [(-120, -8, 181), (-40, -8, 182)])
    elif v == "denkmal":  # langsamer Orbit um den höchsten Pfeiler im goldenen Licht
        c, tg = cam((260, -260, 60), (69, 0, 110), 30)
        path(c, tg, [(260, -260, 60), (330, -120, 80), (320, 60, 95)], [(69, 0, 110), (69, 0, 120), (69, 0, 125)])
    elif v == "sechs":    # künftige sechs Spuren: Markierungen glühen orange auf
        gm = glowmat("sechsg", ORANGE, 0.9, 4.0)
        for sg in (-1, 1):
            for k in (1, 2):
                d_ = L.box(f"s6{sg}{k}", (6, 0.18, 0.03), loc=(-563, sg * (1 + k * 3.5), DECK + 0.13), m=gm)
                a = d_.modifiers.new("a", "ARRAY"); a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (12, 0, 0); a.count = 94
        def fn(f, u): KV(estr(gm), f, 0.01 + 5.0 * ease(seg(u, 0.2, 0.55)))
        frames(fn)
        c, tg = cam((-420, -120, 260), (-150, 0, 186), 30)
        path(c, tg, [(-420, -120, 260), (-300, -140, 240)], [(-150, 0, 186), (-50, 0, 186)])
    elif v == "baustelle":  # Instandsetzung unter Verkehr: gelbe Baken, verengte Spuren, Arbeitsbühnen
        for sg in (-1, 1):
            o = L.box(f"bake{sg}", (0.6, 0.4, 1.0), loc=(-400, sg * 9.5, DECK + 0.5), m=GELB)
            a = o.modifiers.new("a", "ARRAY"); a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (8, 0, 0); a.count = 100
        L.box("buehne", (60, 6, 2.5), loc=(-150, -17, DECK - 4), m=GELB)
        for k in range(4): figur((-170 + k * 12, -16, DECK - 2.75), 1.8)
        traffic(40, seed=21, dens=1.0)
        c, tg = cam((-330, -120, 230), (-150, 0, 186), 30)
        path(c, tg, [(-330, -120, 230), (-250, -140, 220)], [(-150, 0, 186), (-80, 0, 186)])
    else:
        c, tg = cam((-900, -1100, 500), (0, 0, 120), 30)

def s_bau():
    """Bauzustände: Pfeiler wachsen (Kletterschalung), Freivorbau, Flügel."""
    v = BASEVAR
    sky(12, 130, 0.38, 3.2)
    world(trees=True)
    road(x_from=600)
    if v == "wachsen":   # Zeitraffer: alle 8 Pfeiler wachsen, Plattformen klettern mit
        objs = []
        for i, x in enumerate(XP):
            p, zb, h = pier(f"pf{i}", x); p.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -zb)))
            p.location = (0, 0, zb); fpl = form_platform(f"fp{i}", x, zb); objs.append((p, fpl, zb, h, i))
            cr, turn = tower_crane(f"kr{i}", (x + 14, 14, zb), h=min(h + 20, 200), jib=40, rot0=i)
            cr.scale = (1, 1, 1)
        def fn(f, u):
            for p, fpl, zb, h, i in objs:
                g = ease(seg(u, 0.02 + 0.03 * abs(3.5 - i) / 3.5, 0.92)); K(p, f, s=(1, 1, max(0.002, g))); K(fpl, f, loc=(XP[i], 0, zb + h * g))
        frames(fn)
        c, tg = cam((-700, -1000, 260), (0, 0, 90), 30)
        path(c, tg, [(-700, -1000, 260), (-300, -1050, 300)], [(0, 0, 90), (0, 0, 110)])
    elif v == "kletter":  # Nah: Pfeilerkopf in ~120 m, Beton steigt, die Schalung klettert zweimal
        x = -69.0; zb = ground(x) - 2; h0 = 120.0
        p, zb, h = pier("pf", x, h=h0); 
        cn = L.box("frisch", (5.0, 8.6, 4.5), loc=(x, 0, zb + h0 + 2.25), m=BETON_NEU)
        fp = form_platform("fp", x, zb + h0)
        for k in range(3): figur((x - 4 + k * 3, -6.2, zb + h0 - 0.45), 1.8)
        cr, turn = tower_crane("kr", (x + 16, 10, zb), h=h0 + 25, jib=40)
        bucket = L.cyl("kuebel", 1.0, 1.8, loc=(x, 0, zb + h0 + 12), m=STAHL_D)
        def fn(f, u):
            cyc = min(1.999, u * 2); k = int(cyc); w = cyc - k
            fill = ease(seg(w, 0.0, 0.6)); climb = ease(seg(w, 0.7, 0.95))
            base = zb + h0 + 4.5 * k
            K(cn, f, loc=(x, 0, base + 2.25 * fill), s=(1, 1, max(0.002, fill)))
            K(fp, f, loc=(x, 0, base + 4.5 * climb))
            K(p, f, s=(1, 1, 1 + (4.5 * k + 4.5 * fill * 0) / h0))
            K(turn, f, rot=(0, 0, 0.6 + 0.5 * math.sin(u * 6)))
            K(bucket, f, loc=(x + 2 * math.sin(u * 6), 0, base + 9 + 3 * math.sin(u * 12)))
        frames(fn)
        P0 = (x - 30, -34, zb + h0 + 6); c, tg = cam(P0, (x, 0, zb + h0 + 2), 30)
        path(c, tg, [P0, (x - 22, -30, zb + h0 + 14)], [(x, 0, zb + h0 + 2), (x, 0, zb + h0 + 7)])
    elif v in ("leer", "freivorbau", "treffen", "spitze", "spann"):
        piers_ = [pier(f"pf{i}", x)[0] for i, x in enumerate(XP)]
        for s in (-1, 1): L.box(f"wl{s}", (24, 34, 14), loc=(s * 576, 0, DECK - 7.2), m=BETON)
        if v == "leer":
            gl = L.box("geist", (1128, 8.6, 6.5), loc=(0, 0, PTOP + 3.25), m=glowmat("gg", ORANGE, 0.05, 0.8))
            c, tg = cam((-280, -120, 150), (-140, 30, 160), 26)
            path(c, tg, [(-280, -120, 150), (-140, -40, 168), (-20, 20, 172)], [(-140, 30, 160), (0, 60, 175), (130, 40, 178)])
            return
        arms = []
        trav = []
        for i, xk in enumerate(XP):
            stub = L.box(f"stub{i}", (10, BOXB + 0.08, BOXH + 0.06), loc=(xk, 0, PTOP + BOXH / 2 + 0.01), m=BETON)
            for d in (-1, 1):
                a_ = arm(f"arm{i}{d}", xk, d); arms.append((a_, i, d))
                trav.append((traveller(f"vw{i}{d}", xk, d), i, d))
        def ext(u, i):
            return 5 + 64 * ease(seg(u, 0.0, 1.0))
        if v == "freivorbau":
            def fn(f, u):
                e_ = 5 + 26 * (math.floor(u * 6) + ease(seg((u * 6) % 1, 0.5, 0.9))) / 6
                for a_, i, d in arms: K(a_, f, s=(max(0.01, e_), 1, 1))
                for t_, i, d in trav: K(t_, f, loc=(XP[i] + d * e_, 0, PTOP))
            frames(fn)
            c, tg = cam((-69 - 60, -70, 190), (-69, 0, 180), 26)
            path(c, tg, [(-69 - 60, -70, 190), (-69 + 30, -80, 196)], [(-69, 0, 180), (-69, 0, 181)])
        elif v == "spann":   # Spannglieder leuchten im (durchsichtigen) Kasten, neuer Abschnitt wird angepresst
            gm = glowmat("kast", (0.6, 0.7, 0.8), 0.25, 0.4)
            for a_, i, d in arms: L.setmat(a_, gm)
            tend = []
            for k in range(6):
                for d in (-1, 1):
                    t_ = L.box(f"sp{k}{d}", (1, 0.25, 0.25), loc=(-69, (k - 2.5) * 1.2, DECK - 0.7 - 0.25 * (k % 2)), m=GLOW); t_.data.transform(__import__("mathutils").Matrix.Translation((d * 0.5, 0, 0))); tend.append((t_, d))
            def fn(f, u):
                e_ = 20 + 18 * ease(seg(u, 0.1, 0.55))
                for a_, i, d in arms: K(a_, f, s=(max(0.01, e_ if i in (3,) else 20), 1, 1))
                for t_, i, d in trav: K(t_, f, loc=(XP[i] + d * (e_ if i == 3 else 20), 0, PTOP))
                for t_, d in tend: K(t_, f, s=(max(0.01, (e_ - 1) * ease(seg(u, 0.5, 0.85))), 1, 1))
            frames(fn)
            c, tg = cam((-69 + 20, -85, 200), (-69, 0, 182), 30)
            path(c, tg, [(-69 + 20, -85, 200), (-69 - 10, -80, 196)], [(-69, 0, 182), (-69, 0, 182)])
        elif v == "treffen":
            def fn(f, u):
                e_ = 52 + 17 * ease(seg(u, 0.05, 0.8))
                for a_, i, d in arms: K(a_, f, s=(max(0.01, e_), 1, 1))
                for t_, i, d in trav: K(t_, f, loc=(XP[i] + d * e_, 0, PTOP), s=max(0.001, 1 - ease(seg(u, 0.8, 0.86))))
            frames(fn)
            cl = L.box("schluss", (2.0, BOXB + 0.2, BOXH + 0.2), loc=(0, 0, PTOP + BOXH / 2), m=glowmat("sg", ORANGE, 0.7, 4))
            def fn2(f, u): K(cl, f, s=(1, 1, max(0.001, ease(seg(u, 0.8, 0.9)))))
            frames(fn2)
            c, tg = cam((0, -95, 172), (0, 0, 181), 28)
            path(c, tg, [(0, -95, 172), (-15, -80, 178)], [(0, 0, 181), (0, 0, 182)])
        elif v == "spitze":  # Figur an der Spitze eines Arms, Blick 180 m hinab
            e_ = 45
            for a_, i, d in arms: a_.scale = (e_, 1, 1)
            for t_, i, d in trav: t_.location = (XP[i] + d * e_, 0, PTOP)
            fg = figur((69 - 43.5, -2.0, DECK), 1.8)
            c, tg = cam((69 - 58, -22, DECK + 6), (69 - 42, 0, DECK - 20), 24)
            path(c, tg, [(69 - 58, -22, DECK + 6), (69 - 54, -18, DECK + 2)], [(69 - 42, 0, DECK - 10), (69 - 36, 4, 20)])
    elif v in ("kasten", "frage", "fluegel", "unter", "zeitraffer"):
        if v == "zeitraffer":
            objs = []
            for i, x in enumerate(XP):
                p, zb, h = pier(f"pf{i}", x); p.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -zb))); p.location = (0, 0, zb); objs.append((p, i))
            arms = [(arm(f"arm{i}{d}", xk, d), i, d) for i, xk in enumerate(XP) for d in (-1, 1)]
            sl = L.box("platte", (1128, SLAB_B, 0.45), loc=(0, 0, DECK - 0.225), m=BETON); sl.data.transform(__import__("mathutils").Matrix.Translation((564, 0, 0))); sl.location = (-564, 0, DECK - 0.225)
            sts = [strut_array(f"strebe{s}", -564 + 3.8, 564, s) for s in (-1, 1)]
            def fn(f, u):
                for p, i in objs: K(p, f, s=(1, 1, max(0.002, ease(seg(u, 0.0, 0.4)))))
                for a_, i, d in arms: K(a_, f, s=(max(0.01, 69 * ease(seg(u, 0.42, 0.72))), 1, 1))
                w = ease(seg(u, 0.75, 0.98)); K(sl, f, s=(max(0.001, w), 1, 1))
                for st in sts:
                    st.modifiers["arr"].count = max(1, int(w * 147)); st.keyframe_insert('modifiers["arr"].count', frame=f)
            frames(fn)
            c, tg = cam((-800, -1000, 360), (0, 0, 110), 30)
            path(c, tg, [(-800, -1000, 360), (-200, -1150, 330)], [(0, 0, 110), (0, 0, 130)])
            return
        for i, x in enumerate(XP): pier(f"pf{i}", x)
        for s in (-1, 1): L.box(f"wl{s}", (24, 34, 14), loc=(s * 576, 0, DECK - 7.2), m=BETON)
        if v in ("kasten", "frage"):
            deck_parts(wings=False)
            pass
            if v == "frage":
                gp = L.box("geistplatte", (1128, SLAB_B, 0.45), loc=(0, 0, DECK + 0.4), m=glowmat("gp", ORANGE, 0.3, 2.0))
                def fn(f, u): K(gp, f, s=(1, max(0.01, ease(seg(u, 0.1, 0.6))), 1))
                frames(fn)
                c, tg = cam((-520, -130, 235), (-280, 0, 182), 30)
                path(c, tg, [(-520, -130, 235), (-470, -150, 225)], [(-280, 0, 182), (-200, 0, 182)])
            else:
                c, tg = cam((-590, -40, 186), (-560, -8, 183), 30)
                path(c, tg, [(-590, -40, 186), (-605, -30, 190)], [(-560, -8, 183), (-560, -6, 183)])
        else:  # Flügel: Streben und Platte wachsen den Kasten entlang
            deck_parts(wings=False)
            sl = L.box("platte", (1128, SLAB_B, 0.45), loc=(0, 0, DECK - 0.225), m=BETON); sl.data.transform(__import__("mathutils").Matrix.Translation((564, 0, 0))); sl.location = (-564, 0, DECK - 0.225)
            sts = [strut_array(f"strebe{s}", -564 + 3.8, 564, s) for s in (-1, 1)]
            span = (0.15, 0.9)
            def fn(f, u):
                w = ease(seg(u, *span)) * (0.35 if v == "unter" else 1.0) + (0.12 if v == "unter" else 0.0)
                K(sl, f, s=(max(0.001, w), 1, 1))
                for st in sts:
                    st.modifiers["arr"].count = max(1, int(w * 147)); st.keyframe_insert('modifiers["arr"].count', frame=f)
            frames(fn)
            if v == "unter":
                c, tg = cam((-540, -22, 170), (-300, 0, 182), 24)
                path(c, tg, [(-540, -22, 170), (-470, -24, 172)], [(-300, 0, 182), (-200, 0, 182)])
            else:
                c, tg = cam((-700, -420, 300), (-100, 0, 175), 30)
                path(c, tg, [(-700, -420, 300), (-500, -480, 280)], [(-100, 0, 175), (0, 0, 175)])
    else:
        c, tg = cam((-700, -1000, 260), (0, 0, 90), 30)

def s_pfeiler():
    """Höchster Pfeiler im Tal: maß (Kopf/Fuß), explode (Hohlpfeiler – Wände fahren auseinander), wind (Kraftfluss)."""
    v = BASEVAR
    sky(16, 140, 0.36, 3.2)
    world(trees=True, cut=(40, 40))
    x = 69.0
    for i, xx in enumerate(XP):
        if xx != x: pier(f"pf{i}", xx)
    deck_parts()
    if v == "explode":
        zb = ground(x) - 2; h = PTOP - zb; zc = zb + h * 0.55
        segs_ = []
        ws = 0.7
        for k, (dx, dy, sx, sy) in enumerate(((0, -1, 1, 0), (0, 1, 1, 0), (-1, 0, 0, 1), (1, 0, 0, 1))):
            # vier Wände eines Pfeilerabschnitts (40 m hoch) in der Mitte des Pfeilers
            wx = 6.2 if sx else ws; wy = 10.0 if sy else ws
            o = L.box(f"wand{k}", (wx, wy, 40), loc=(x + dx * (3.1 - ws / 2), dy * (5.0 - ws / 2), zc), m=BETON); segs_.append((o, dx, dy))
        lo, _, _ = pier("pf_u", x, h=(zc - 20) - zb)
        up = L.box("pf_o", (6.2, 10.0, PTOP - (zc + 20)), loc=(x, 0, (zc + 20 + PTOP) / 2), m=BETON)
        core = L.box("hohl", (4.6, 8.4, 39.6), loc=(x, 0, zc), m=glowmat("hohlg", ORANGE, 0.25, 1.2))
        def fn(f, u):
            o_ = ease(seg(u, 0.15, 0.5)) * (1 - ease(seg(u, 0.85, 1.0)))
            for o, dx, dy in segs_: K(o, f, loc=(x + dx * (3.1 - ws / 2 + 9 * o_), dy * (5.0 - ws / 2 + 9 * o_), zc))
        frames(fn)
        c, tg = cam((x - 70, -90, zc + 25), (x, 0, zc), 32)
        path(c, tg, [(x - 70, -90, zc + 25), (x - 40, -100, zc + 10)], [(x, 0, zc), (x, 0, zc)])
    elif v == "mass":
        p, zb, h = pier("pf", x)
        c, tg = cam((x - 30, -260, 95), (x, 0, 90), 26)
        path(c, tg, [(x - 30, -260, 95), (x + 20, -250, 90)], [(x, 0, 92), (x, 0, 88)])
    elif v == "wind":
        gm = bpy.data.materials.new("kraft"); gm.use_nodes = True; nt = gm.node_tree; b = nt.nodes["Principled BSDF"]
        geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
        r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 175; r.inputs["From Max"].default_value = 0; nt.links.new(sp.outputs["Z"], r.inputs["Value"])
        cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].color = (0.1, 0.25, 0.6, 1); e[1].color = (1.0, 0.25, 0.02, 1)
        nt.links.new(r.outputs["Result"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"]); nt.links.new(cr.outputs["Color"], b.inputs["Emission Color"])
        es = b.inputs["Emission Strength"]
        p, zb, h = pier("pf", x, m=gm)
        arrs = [arrow(f"w{k}", (x, -60, 40 + k * 32), (0, 1, 0), length=22, r=2.2) for k in range(5)]
        def fn(f, u):
            KV(es, f, 2.5 * ease(seg(u, 0.25, 0.7)))
            for k, a_ in enumerate(arrs):
                s_ = max(0.001, ease(seg(u, 0.05 + 0.04 * k, 0.3 + 0.04 * k))); K(a_, f, loc=(x, -60 + 30 * s_ - 30 + 2 * math.sin(u * 20 + k), 40 + k * 32), s=s_)
        frames(fn)
        c, tg = cam((x + 160, -300, 100), (x, 0, 90), 28)
        path(c, tg, [(x + 160, -300, 100), (x + 120, -320, 80)], [(x, 0, 92), (x, 0, 70)])

def studio(dark=True):
    """Dunkle Werkhalle (Meisterwerk-Studio) für Detail-Modelle."""
    L.box("boden", (600, 400, 1), loc=(0, 0, -0.5), m=tex_mat("hb", (0.16, 0.16, 0.155), 0.3, 0.7, 0.05, 0.2))
    wc = M("hw", (0.10, 0.10, 0.11), 0.4, 0.5)
    L.box("w1", (600, 1, 60), loc=(0, 120, 30), m=wc)
    for i in range(-5, 6): L.box(f"fe{i}", (14, 0.3, 4), loc=(i * 40, 119.4, 42), m=M(f"fen{i}", (1, 1, 1), emit=(0.8, 0.85, 1), estr=1.2))
    for i in range(-5, 6): L.box(f"tr{i}", (1.4, 1.4, 60), loc=(i * 40, 118, 30), m=STAHL_D)
    L.area("key", (-40, -80, 70), 60, 120000, col=(1, .92, .82), target=(0, 0, 6))
    L.area("rim", (60, 80, 30), 40, 60000, col=(1, .55, .25), target=(0, 0, 6))
    sc.view_settings.look = "AgX - High Contrast"

def s_studio():
    v = VAR
    studio()
    if v == "krucke":    # Explosionsansicht eines Brückenabschnitts: Platte hebt ab, Streben fliegen seitlich weg
        Lx = 46.0
        box_ = L.box("kasten", (Lx, BOXB, BOXH - 0.45), loc=(0, 0, (BOXH - 0.45) / 2), m=BETON)
        slab = L.box("platte", (Lx, SLAB_B, 0.45), loc=(0, 0, BOXH - 0.225), m=BETON)
        sts = []
        for s in (-1, 1):
            st = strut_array(f"st{s}", -Lx / 2 + 3.8, Lx / 2, s); st.location.z -= PTOP; sts.append((st, s, st.location.copy()))
        def fn(f, u):
            o_ = ease(seg(u, 0.1, 0.4)) * (1 - ease(seg(u, 0.72, 0.95)))
            K(slab, f, loc=(0, 0, BOXH - 0.225 + 14 * o_))
            for st, s, l0 in sts: K(st, f, loc=(l0.x, l0.y + s * 10 * o_, l0.z + 4 * o_))
        frames(fn)
        c, tg = cam((-48, -62, 24), (0, 0, 8), 30)
        path(c, tg, [(-48, -62, 24), (-36, -68, 20)], [(0, 0, 9), (0, 0, 8)])
    elif v == "durchbieg":   # Lkw fährt über ein Feld, das Feld biegt sich (stark überhöht)
        Lx = 120.0
        for s in (-1, 1): L.box(f"aufl{s}", (5, BOXB, 14), loc=(s * Lx / 2, 0, 5), m=BETON)
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=2, size=1); g = bpy.context.active_object
        # Feld aus Kasten + Platte als ein unterteilter Quader
        bm = bmesh.new(); 
        bmesh.ops.create_cube(bm, size=1.0)
        me = bpy.data.meshes.new("feld"); bm.to_mesh(me); bm.free(); bpy.data.objects.remove(g)
        fe = L.link(bpy.data.objects.new("feld", me)); fe.scale = (Lx, SLAB_B, 6.5); bpy.context.view_layer.objects.active = fe; fe.select_set(True)
        bpy.ops.object.transform_apply(scale=True)
        bm = bmesh.new(); bm.from_mesh(fe.data)
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).x) > 1], cuts=60, use_grid_fill=True)
        bm.to_mesh(fe.data); bm.free(); fe.location = (0, 0, 12 + 3.25); L.setmat(fe, BETON_NEU)
        sk0 = fe.shape_key_add(name="basis"); sk1 = fe.shape_key_add(name="bieg")
        for i, vv in enumerate(fe.data.vertices):
            xx = vv.co.x; sk1.data[i].co.z = vv.co.z - 3.0 * math.cos(pi * xx / Lx) if abs(xx) <= Lx / 2 else vv.co.z
        tr = vehicle("lkw", "lkw", 0); 
        def fn(f, u):
            xx = -Lx / 2 - 15 + (Lx + 30) * u; K(tr, f, loc=(xx, -6, 18.6 - 3.0 * max(0, math.cos(pi * xx / Lx)) * math.sin(pi * clamp((xx + Lx / 2) / Lx)) * (1 if abs(xx) < Lx / 2 else 0)))
            sk1.value = math.sin(pi * clamp((xx + Lx / 2) / Lx)) if abs(xx) < Lx / 2 else 0.0; sk1.keyframe_insert("value", frame=f)
        frames(fn)
        c, tg = cam((20, -110, 16), (0, 0, 12), 30)
        path(c, tg, [(20, -110, 16), (-10, -105, 18)], [(0, 0, 12), (0, 0, 12)])
    elif v in ("kasten", "kasten2"):   # Größenvergleich: Kasten-Abschnitt neben zweistöckigem Haus
        L.box("kasten", (40, BOXB, BOXH), loc=(0, 0, BOXH / 2), m=BETON)
        house((0, -12.5, 0)); figur((-6, -9, 0), 1.8)
        gp = None
        if v == "kasten":
            c, tg = cam((-34, -44, 5), (0, -3, 3.4), 32)
            path(c, tg, [(-34, -44, 5), (-26, -48, 7)], [(0, -3, 3.4), (0, -3, 3.4)])
        else:
            c, tg = cam((48, -10, 9), (0, -2, 3), 28)
            path(c, tg, [(48, -10, 9), (44, -22, 8)], [(0, -2, 3), (0, -4, 3)])
    elif v in ("lager", "heben", "neu"):  # Lagertausch auf dem Pfeilerkopf (Hubweg stark überhöht)
        L.box("pfk", (5.0, 8.6, 12), loc=(0, 0, -6), m=BETON_ALT)
        kas = L.box("kas", (40, BOXB, BOXH), loc=(0, 0, 1.0 + BOXH / 2), m=BETON_ALT)
        old = [L.cyl(f"alt{s}", 0.9, 0.6, loc=(0, s * 2.6, 0.3), m=M(f"rost{s}", (0.25, 0.1, 0.05), 0.6, 0.7)) for s in (-1, 1)]
        new = [L.cyl(f"neu{s}", 1.0, 0.7, loc=(0, s * 2.6, 0.35), m=STAHL) for s in (-1, 1)]
        for n_ in new:
            r_ = L.cyl(n_.name + "r", 1.02, 0.12, loc=(0, n_.location.y, 0.62), m=GLOW); r_.parent = n_
        pr = []
        for k in range(6):
            yy = -3.6 + k * 1.44; xx = -2.1 if k % 2 else 2.1
            p_ = L.cyl(f"presse{k}", 0.35, 0.6, loc=(xx, yy, 0.3), m=M("presse", (0.7, 0.08, 0.04), 0.3, 0.4)); pr.append(p_)
        figs = figur((-5, -6.5, 0.02), 1.8)
        L.box("plattform", (7, 11, 0.3), loc=(0, 0, -0.15), m=BETON_ALT)
        for o_ in bpy.data.objects:
            if o_.name in ("key", "rim"): o_.data.energy *= 0.25
        L.point("unterlicht", (-6, -9, 0.6), 250, col=(1, .7, .45), r=1.0); L.point("unterlicht2", (6, 9, 0.6), 120, col=(.7, .8, 1), r=1.0)
        lift = 0.0
        def fn(f, u):
            if v == "lager": l_ = 0.0; out_ = ease(seg(u, 0.5, 0.9)); in_ = 0.0
            elif v == "heben": l_ = 0.35 * ease(seg(u, 0.15, 0.6)); out_ = ease(seg(u, 0.65, 0.95)); in_ = 0.0
            else: l_ = 0.35 * (1 - ease(seg(u, 0.6, 0.9))); out_ = 1.0; in_ = 1 - ease(seg(u, 0.05, 0.5))
            K(kas, f, loc=(0, 0, 1.0 + BOXH / 2 + l_))
            for p_ in pr: K(p_, f, s=(1, 1, 1 + l_ / 0.6 * 1.0))
            for o_ in old: K(o_, f, loc=(-14 * out_ if v != "neu" else -30, o_.location.y, 0.3))
            for n_ in new: K(n_, f, loc=(14 * in_ if v == "neu" else 30, n_.location.y, 0.35))
        frames(fn)
        L.area("front", (2, -14, 0.8), 6, 2500, col=(1, .85, .7), target=(0, 0, 0.5))
        c, tg = cam((-5, -15, 1.4), (0, 0, 0.7), 24)
        path(c, tg, [(-5, -15, 1.4), (-2, -13, 1.1)], [(0, 0, 0.7), (0, 0, 0.6)])

def s_innen():
    """Im Hohlkasten: verstärkter Boden, neue Spannglieder, Arbeitslampen. loch: runde Öffnung, darunter das Tal."""
    v = VAR
    sky(18, 140, 0.3, 3.0)
    world(trees=True, cut=None)
    x0, x1 = -200, -60
    ins = M("innen", (0.42, 0.41, 0.39), 0, 0.9, bump=0.2)
    Lx = x1 - x0; xc = (x0 + x1) / 2; t = 0.45
    L.box("boden_k", (Lx, BOXB, t), loc=(xc, 0, PTOP + t / 2), m=ins)
    if v == "loch":
        b_ = bpy.data.objects["boden_k"]; cut_ = L.cyl("cut", 0.8, 3, loc=(-130, 0, PTOP), verts=48); L.boolean(b_, cut_)
        ring = L.cyl("rand", 0.9, 0.12, loc=(-130, 0, PTOP + t + 0.02), m=STAHL); bl = L.cyl("rand_i", 0.8, 0.14, loc=(-130, 0, PTOP + t + 0.02)); L.boolean(ring, bl)
    L.box("decke_k", (Lx, BOXB, t), loc=(xc, 0, DECK - t / 2), m=ins)
    for s in (-1, 1): L.box(f"steg{s}", (Lx, 0.5, BOXH), loc=(xc, s * (BOXB / 2 - 0.25), PTOP + BOXH / 2), m=ins)
    for s in (-1, 1): L.box(f"stirn{s}", (0.5, BOXB, BOXH), loc=(xc + s * Lx / 2, 0, PTOP + BOXH / 2), m=ins)
    lamps = []
    for k in range(8):
        lx = x0 + 8 + k * 16
        lm = L.box(f"lampe{k}", (1.2, 0.2, 0.1), loc=(lx, 0, DECK - t - 0.12), m=GLOW_W); L.point(f"pl{k}", (lx, 0, DECK - t - 0.6), 900, col=(1, .9, .75), r=0.4)
    if v == "spann":
        neu = L.box("verst", (60, BOXB - 1.0, 0.01), loc=(-130, 0, PTOP + t), m=BETON_NEU)
        tend = []
        for s in (-1, 1):
            for k in range(3):
                tt = L.box(f"sg{s}{k}", (1, 0.12, 0.12), loc=(x0 + 2, s * (BOXB / 2 - 0.7), PTOP + 1.2 + k * 0.35), m=GLOW); tt.data.transform(__import__("mathutils").Matrix.Translation((0.5, 0, 0))); tend.append(tt)
        for k in range(3): figur((-150 + k * 9, (-1) ** k * 1.4, PTOP + t), 1.8)
        def fn(f, u):
            K(neu, f, s=(1, 1, max(1, 60 * ease(seg(u, 0.05, 0.4)))))
            for i, tt in enumerate(tend): K(tt, f, s=(max(0.01, (Lx - 4) * ease(seg(u, 0.35 + 0.03 * i, 0.85))), 1, 1))
        frames(fn)
        c, tg = cam((x0 + 6, -2.4, PTOP + 2.0), (x1, 0.6, PTOP + 1.8), 22)
        path(c, tg, [(x0 + 6, -2.4, PTOP + 2.0), (x0 + 22, -2.2, PTOP + 2.1)], [(x1, 0.6, PTOP + 1.8), (x1, 0.4, PTOP + 1.6)])
    else:
        figur((-127.5, 1.6, PTOP + t), 1.8)
        c, tg = cam((-131.6, -1.2, PTOP + 2.4), (-130, 0, PTOP), 22)
        path(c, tg, [(-131.6, -1.2, PTOP + 2.4), (-130.25, -0.15, PTOP + 1.9)], [(-130, 0, PTOP), (-130, 0, 0)])

def s_fuge():
    """Fahrbahnübergang am Widerlager: Lamellen öffnen und schließen sich (Wärme/Kälte), Autos rollen darüber."""
    v = VAR
    sky(20, 150, 0.35, 3.0)
    world(trees=False)
    road(x_from=566)
    deck_parts()
    L.box("wl", (24, 34, 14), loc=(576, 0, DECK - 7.2), m=BETON)
    lam = []
    for k in range(12):
        o = L.box(f"lam{k}", (0.12, 27, 0.2), loc=(563 + k * 0.25, 0, DECK + 0.02), m=STAHL); lam.append(o)
    gap = L.box("spalt", (3.2, 27, 0.6), loc=(564.4, 0, DECK - 0.25), m=GUMMI)
    vs = traffic(10, x0=200, x1=900, seed=5)
    if VAR == "b":
        def fn0(f, u): pass
    def fn(f, u):
        s_ = 0.5 + 0.5 * math.sin(u * 2 * pi * 1.0)
        for k, o in enumerate(lam): K(o, f, loc=(563 + k * (0.08 + 0.18 * s_), 0, DECK + 0.02))
    frames(fn)
    if VAR == "b":
        c, tg = cam((572, 14, DECK + 3.5), (563, -4, DECK), 26)
        path(c, tg, [(572, 14, DECK + 3.5), (570, 10, DECK + 2.2)], [(563, -4, DECK), (564, -6, DECK)])
    else:
        c, tg = cam((555, -22, DECK + 1.2), (565, -2, DECK), 30)
        path(c, tg, [(555, -22, DECK + 1.2), (558, -20, DECK + 2.4)], [(565, -2, DECK), (565, 0, DECK)])

def s_rahmede():
    """Andere Talbrücke (Schema, 70 m hoch, 450 m lang): gesperrt / Sprengung."""
    v = VAR
    grey_sky(0.8); sc.view_settings.exposure = -0.4
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=200, y_subdivisions=200, size=3000); t = bpy.context.active_object
    co = np.zeros(len(t.data.vertices) * 3); t.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    co[:, 2] = np.interp(np.abs(co[:, 0]), [0, 40, 230, 400, 3000], [0, 0, 66, 70, 72]); t.data.vertices.foreach_set("co", co.ravel()); t.data.update()
    L.setmat(t, terrain_mat())
    for p in t.data.polygons: p.use_smooth = True
    xs_ = [-150, -75, 0, 75, 150]
    hm = BETON_ALT
    pls = []
    for i, x in enumerate(xs_):
        zb = float(np.interp(abs(x), [0, 40, 230, 400], [0, 0, 66, 70]))
        pls.append(L.box(f"rp{i}", (4, 10, 66 - zb), loc=(x, 0, zb + (66 - zb) / 2), m=hm))
    segs_ = [L.box(f"rd{i}", (75, 24, 4), loc=(-187.5 + 75 * i + 37.5 * 0 + 0, 0, 68), m=STAHL_D) for i in range(6)]
    for s in (-1, 1): L.box(f"rw{s}", (40, 30, 8), loc=(s * 245, 0, 67), m=hm)
    for s in (-1, 1):
        for k in range(6):
            L.box(f"bake{s}{k}", (0.4, 3.0, 1.2), loc=(s * 232, -9 + k * 3.6, 70.6), m=ROT if k % 2 else WEISS)
    if v == "gesperrt":
        c, tg = cam((-260, -150, 74), (-60, 0, 62), 30)
        path(c, tg, [(-260, -150, 74), (-200, -190, 72)], [(-60, 0, 62), (0, 0, 60)])
    else:
        rng = random.Random(4)
        dust = []
        dm = M("staub", (0.55, 0.52, 0.48), 0, 1.0, alpha=0.35)
        for k in range(160):
            x = rng.uniform(-200, 200); y = rng.uniform(-40, 40)
            bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=2, location=(x, y, 4)); o = bpy.context.active_object; L.setmat(o, dm)
            dust.append((o, x, y, rng.uniform(14, 34), rng.uniform(0.16, 0.3)))
        flash = [L.point(f"blitz{i}", (x, -8, 30), 0, col=(1, .6, .3), r=4) for i, x in enumerate(xs_)]
        def fn(f, u):
            t0 = 0.12
            for i, p in enumerate(pls):
                k_ = ease(seg(u, t0 + 0.01 * i, t0 + 0.25)); K(p, f, rot=(0, 0.25 * k_ * (1 if i % 2 else -1), 0), s=(1, 1, max(0.05, 1 - 0.85 * k_)))
            for i, sg in enumerate(segs_):
                d_ = seg(u, t0 + 0.02, t0 + 0.3); zz = 68 - 66 * d_ * d_
                K(sg, f, loc=(sg.location.x, 0, max(2, zz)), rot=(0, (0.15 if i % 2 else -0.15) * d_, 0))
            for i, fl in enumerate(flash):
                fl.data.energy = 4e6 * max(0, 1 - abs(u - t0 - 0.005 * i) / 0.02); fl.data.keyframe_insert("energy", frame=f)
            for o, x, y, r, st in dust:
                g_ = seg(u, st, 1.0); K(o, f, loc=(x, y, 4 + r * 0.8 * g_), s=max(0.001, r * ease(g_)))
        frames(fn)
        if VAR == "spreng":
            c, tg = cam((-250, -210, 80), (0, 0, 40), 30)
            path(c, tg, [(-250, -210, 80), (-270, -240, 84)], [(0, 0, 40), (0, 0, 32)])
        else:
            c, tg = cam((60, -520, 30), (0, 0, 45), 34)
            path(c, tg, [(60, -520, 30), (90, -540, 34)], [(0, 0, 45), (0, 0, 40)])

def s_bg():
    if VAR == "dunkel": sky(0.5, 250, 0.45, 2.4); sc.view_settings.exposure = 0.2
    else: sky(14, 140, 0.35, 3.2)
    world(trees=True); road(); bridge()
    cam((-900, -1000, 260), (0, 0, 140), 30)

def s_thumb():
    if VAR == "a":   # Dämmerung von unten: der riesige Pfeiler und die Brücke gegen den Abendhimmel
        sky(1.0, 250, 0.55, 2.4); world(trees=True); road(); bridge(); traffic(40, lights=True, seed=11)
        cam((40, -260, 22), (20, 0, 165), 18)
    elif VAR == "b":  # Freivorbau-Arme über dem Abgrund
        sky(3.0, 240, 0.5, 2.6); world(trees=True)
        for i, x in enumerate(XP): pier(f"pf{i}", x)
        for i, xk in enumerate(XP):
            L.box(f"stub{i}", (10, BOXB + 0.08, BOXH + 0.06), loc=(xk, 0, PTOP + BOXH / 2 + 0.01), m=BETON)
            for d in (-1, 1):
                a_ = arm(f"arm{i}{d}", xk, d); a_.scale = (48, 1, 1); traveller(f"vw{i}{d}", xk + d * 48, d)
        cam((-160, -120, 205), (-40, 0, 175), 26)
    else:            # Aufsicht: schmaler Kasten trägt die breite Fahrbahn auf Krücken
        sky(6, 240, 0.45, 3.0); world(trees=True); road(); bridge(); traffic(30, lights=True, seed=5)
        cam((-160, -42, 172), (-60, 0, 182), 22)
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
