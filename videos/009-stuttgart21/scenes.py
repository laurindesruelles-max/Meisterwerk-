"""Meisterwerk 009 – Stuttgart 21: alle 3D-Szenen. Aufruf: python3 scenes.py <szene> <variante> <outdir> <frames> [still] [testframe]
Maßstab: 1 Blender-Einheit = 1 m. Halle entlang X (−228 … +228), Kelche in 4 Reihen (je 7), Boden fällt 15 ‰ Richtung +X."""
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
point = L.point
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

def tower_crane(name, loc, h=60.0, jib=45.0, rot0=0.0):
    root = L.empty(name, loc)
    mast = L.box(name + "_m", (2.2, 2.2, h), loc=(0, 0, h / 2), m=GELB); mast.parent = root
    turn = L.empty(name + "_dreh", (0, 0, h)); turn.parent = root; turn.rotation_euler = (0, 0, rot0)
    for nm, sz, lc, m_ in (("_j", (jib, 1.6, 1.8), (jib / 2 - 6, 0, 1.5), GELB), ("_g", (10, 2, 1.4), (-10, 0, 1.5), GELB),
                           ("_ca", (3, 2.5, 2.5), (-14, 0, -0.5), STAHL_D), ("_k", (2.5, 2.5, 3), (0, 0, 0.5), WEISS)):
        o = L.box(name + nm, sz, loc=lc, m=m_); o.parent = turn
    hook = L.cyl(name + "_seil", 0.05, 20, loc=(jib * 0.7, 0, -9), m=STAHL_D, verts=6); hook.parent = turn
    return root, turn


# =====================================================================================
# 009 Stuttgart 21
# =====================================================================================
import numpy as np
RFPS = 6.0
DUR = max(N - 2, 1) / RFPS
ALT = VAR.endswith("2"); BASEVAR = VAR[:-1] if ALT else VAR
WEISSBETON = tex_mat("weissbeton", (0.80, 0.79, 0.76), 0.05, 0.55, 0.05, 0.05)
BETON = tex_mat("beton09", (0.30, 0.295, 0.285), 0.16, 0.85, 0.06, 0.12)
ASPH = tex_mat("asphalt", (0.05, 0.05, 0.055), 0.25, 0.8, 0.3, 0.1)
SCHOTTER = tex_mat("schotter", (0.16, 0.14, 0.12), 0.35, 0.95, 2.0, 0.6)
SCHIENE = M("schiene", (0.5, 0.5, 0.52), 1.0, 0.3)
HOLZS = tex_mat("holzschalung", (0.42, 0.26, 0.12), 0.25, 0.6, 0.8, 0.1)
ROTZ = M("zugrot", (0.55, 0.03, 0.03), 0.3, 0.35); WEISSZ = M("zugweiss", (0.85, 0.86, 0.87), 0.2, 0.35)
GLAS = M("glasdach", (0.25, 0.32, 0.38), 0.6, 0.06, emit=(0.8, 0.9, 1.0), estr=0.15, alpha=0.35)
BLAU = M("blaurohr", (0.02, 0.12, 0.55), 0.3, 0.35)
GRAS = tex_mat("rasen", (0.08, 0.14, 0.05), 0.35, 0.95, 0.02, 0.3)
FENSTER = M("fenster_l", (0.3, 0.25, 0.2), 0, 0.4, emit=(1.0, 0.72, 0.4), estr=1.1)
HEAD = M("scheinw", (1, 1, 1), 0, 0.3, emit=(1, 0.92, 0.8), estr=25.0)
def glowmat(name, col=ORANGE, a=0.35, e=3.0): return M(name, (1, .5, .2), 0, 0.4, emit=col, estr=e, alpha=a)
def smoothstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def path(c, tg, P, T=None):
    """Kamera über Stützpunkte P (und Ziele T), weich interpoliert. Variante *2: an der Y-Achse gespiegelt."""
    if ALT:
        P = [(-p[0], p[1], p[2]) for p in P]; T = [(-p[0], p[1], p[2]) for p in T] if T else T
    def at(pts, u):
        n = len(pts) - 1
        if n == 1: return lerpv(pts[0], pts[1], ease(u))
        x = min(u * n, n - 1e-6); i = int(x); return lerpv(pts[i], pts[i + 1], ease(x - i))
    def fn(f, u):
        K(c, f, loc=at(P, u))
        if T: K(tg, f, loc=at(T, u))
    frames(fn)

def zmask_mat(name, base_col, level_sock_holder, rough=0.6, emit=None, estr=0.0):
    """Material, das nur unterhalb einer animierbaren Höhe sichtbar ist (Beton steigt)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base_col, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    out = nt.nodes["Material Output"]; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
    cmp_ = nt.nodes.new("ShaderNodeMath"); cmp_.operation = "GREATER_THAN"; nt.links.new(sp.outputs["Z"], cmp_.inputs[0])
    nt.links.new(cmp_.outputs[0], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    level_sock_holder.append(cmp_.inputs[1])
    return m

# ---------- Kelch ----------
def kelch_profile(H, r0=1.1, r1=9.6, rtop=9.6, k=2.2, n=40):
    """Außenkontur (r, z) vom Fuß (z=0) bis zur Oberkante H, dann Deckel nach innen bis rtop (Lichtauge außen)."""
    pts = [(r0 + (r1 - r0) * (i / n) ** k, H * (i / n) ** 0.85) for i in range(n + 1)]
    return pts
def kelch(name, loc, H=11.0, m=None, eye=True, scale_top=1.0):
    """Kelchstütze: trompetenförmig von schmalem Fuß bis Ø 32 m. Lichtauge = Ring um die Oberseite (Schema)."""
    prof = kelch_profile(H)
    full = [(0.0, -0.05), (prof[0][0], -0.05)] + prof + [(prof[-1][0], H + 0.35), (0.0, H + 0.35)]
    # nur die Trompete bis zum Lichtauge: Teil außerhalb rtop bildet die Schale
    ob = L.lathe(name, full, 72, m or WEISSBETON); ob.location = loc
    for p in ob.data.polygons: p.use_smooth = True
    return ob
def roof_slab(xs_ys, H_of_x, x0=-228, x1=228, y0=-42, y1=42, hole=12.5, thick=0.6, res=0.5, m=None, z_off=0.0):
    """Schalendach (Unterseite) als Gitter, Löcher (Lichtaugen) um jeden Kelch – Ringe rtop..hole bleiben offen."""
    nx = int((x1 - x0) / res); ny = int((y1 - y0) / res)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx, y_subdivisions=ny, size=1, location=(0, 0, 0)); g = bpy.context.active_object; g.name = "dach"
    me = g.data; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    co[:, 0] = x0 + (co[:, 0] + 0.5) * (x1 - x0); co[:, 1] = y0 + (co[:, 1] + 0.5) * (y1 - y0)
    d = np.full(len(co), 1e9)
    for (cx, cy) in xs_ys: d = np.minimum(d, np.hypot(co[:, 0] - cx, co[:, 1] - cy))
    co[:, 2] = np.array([H_of_x(x) for x in co[:, 0]]) + z_off + 0.4 + 1.6 * np.clip((d - hole) / 14.0, 0, 1) ** 0.6
    me.vertices.foreach_set("co", co.ravel()); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        if min(math.hypot(c.x - cx, c.y - cy) for cx, cy in xs_ys) < hole: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    for vv in bm.verts:                       # Lochrand exakt auf den Kreis ziehen (kein Sägezahn)
        if not vv.is_boundary: continue
        cx, cy = min(xs_ys, key=lambda c: math.hypot(vv.co.x - c[0], vv.co.y - c[1]))
        dd = math.hypot(vv.co.x - cx, vv.co.y - cy)
        if dd < hole + 1.2 and dd > 1e-3:
            vv.co.x = cx + (vv.co.x - cx) * hole / dd; vv.co.y = cy + (vv.co.y - cy) * hole / dd
    bm.to_mesh(me); bm.free()
    md = g.modifiers.new("s", "SOLIDIFY"); md.thickness = thick; md.offset = 1.0
    for p in me.polygons: p.use_smooth = True
    L.setmat(g, m or WEISSBETON); return g

# ---------- Halle (lokal: Gleise entlang X, Boden fällt 15 ‰ Richtung +X) ----------
HX0, HX1 = -228.0, 228.0
def floor_z(x): return -0.015 * (x - HX0)                 # 0 … −6,8
def roof_z(x): return 11.0 - 0.0075 * (x - HX0)           # 11 … 7,6 → lichte Höhe ≈ 11 … 14,4 (Schema)
KROWS = [-28.5, -9.5, 9.5, 28.5]
def kelch_xy():
    out = []
    for k, y in enumerate(KROWS):
        for i in range(7):
            x = -192 + 64 * i + (32 if k % 2 else 0)
            out.append((x, y))
    return out
TRACKS_Y = [-35.25, -21.75, -16.25, -2.75, 2.75, 16.25, 21.75, 35.25]
def train(name, n=7, lights=True, ghost=None):
    root = L.empty(name, (0, 0, 0)); Lc = 26.5
    for i in range(n):
        m_ = ghost or (WEISSZ if i % 2 else WEISSZ)
        c = L.box(f"{name}_c{i}", (Lc - 0.8, 2.9, 3.6), loc=(-i * Lc - Lc / 2, 0, 2.3), m=m_); c.parent = root
        if not ghost:
            s = L.box(f"{name}_s{i}", (Lc - 0.8, 2.92, 0.45), loc=(-i * Lc - Lc / 2, 0, 1.4), m=ROTZ); s.parent = root
            w_ = L.box(f"{name}_w{i}", (Lc - 3, 2.94, 0.8), loc=(-i * Lc - Lc / 2, 0, 3.0), m=M("zugfen", (0.02, 0.02, 0.03), 0.5, 0.1, emit=(1, .85, .6), estr=1.5)); w_.parent = root
    nose = L.box(name + "_n", (2.5, 2.7, 3.0), loc=(1.2, 0, 2.0), m=ghost or ROTZ); nose.parent = root
    if lights and not ghost:
        for sy in (-0.9, 0.9):
            h = L.box(name + f"_h{sy}", (0.1, 0.4, 0.3), loc=(2.5, sy, 1.6), m=HEAD); h.parent = root
    return root

def hall(roof=True, kelche=True, grow=None, train_on=None, eyes_light=True, walls=True, platforms=True, park=False, H_scale=1.0):
    xy = kelch_xy(); obs = {}
    # Boden / Gleise / Bahnsteige
    bpy.ops.mesh.primitive_plane_add(size=1); fl = bpy.context.active_object; fl.name = "hallenboden"
    fl.scale = (HX1 - HX0 + 40, 84, 1); fl.location = (0, 0, 0); fl.rotation_euler = (0, math.atan(0.015), 0)
    fl.location = (0, 0, floor_z(0) - 0.05); L.setmat(fl, SCHOTTER)
    if platforms:
        for k, y in enumerate(KROWS):
            p = L.box(f"bst{k}", (HX1 - HX0 - 30, 10.0, 0.9), loc=(0, y, floor_z(0) + 0.45), m=M("bahnsteig", (0.42, 0.42, 0.41), 0, 0.7)); p.rotation_euler = (0, math.atan(0.015), 0)
            for s in (-1, 1):
                kante = L.box(f"bk{k}{s}", (HX1 - HX0 - 30, 0.4, 0.02), loc=(0, y + s * 4.7, floor_z(0) + 0.91), m=M("kante", (0.9, 0.9, 0.85), 0, 0.5)); kante.rotation_euler = p.rotation_euler
        for t in TRACKS_Y:
            for s in (-0.72, 0.72):
                r = L.box(f"sch{t}{s}", (HX1 - HX0 + 40, 0.12, 0.16), loc=(0, t + s, floor_z(0) + 0.1), m=SCHIENE); r.rotation_euler = (0, math.atan(0.015), 0)
    if walls:
        for s in (-1, 1):
            w = L.box(f"wand{s}", (HX1 - HX0 + 10, 1.0, 22), loc=(0, s * 42.5, 2), m=BETON)
    obs["kelche"] = []
    if kelche:
        for i, (x, y) in enumerate(xy):
            H = (roof_z(x) - floor_z(x)) * H_scale
            k = kelch(f"kelch{i}", (x, y, floor_z(x)), H=H)
            obs["kelche"].append(k)
    if roof:
        obs["dach"] = roof_slab(xy, roof_z)
        # Lichtaugen: Glas über dem Ring + Licht von oben
        for i, (x, y) in enumerate(xy):
            z = roof_z(x) + 0.4
            bpy.ops.mesh.primitive_uv_sphere_add(radius=12.7, location=(x, y, z + 0.3), segments=40, ring_count=12); d = bpy.context.active_object
            d.scale = (1, 1, 0.38); L.setmat(d, GLAS); d.name = f"auge{i}"
            for v in d.data.vertices:
                if v.co.z < 0: v.co.z = 0
            if eyes_light:
                ld = bpy.data.lights.new(f"al{i}", "AREA"); ld.shape = "DISK"; ld.size = 24; ld.energy = 90000; ld.color = (1.0, 0.93, 0.82)
                lo = L.link(bpy.data.objects.new(f"al{i}", ld)); lo.location = (x, y, z + 5)
    if park:
        g = L.box("park", (HX1 - HX0 + 120, 160, 2.0), loc=(0, 0, roof_z(0) + 1.4), m=GRAS)
    return obs

def shafts(xy, alpha_=0.06):
    """falsche Lichtstrahlen: halbtransparente, leuchtende Ringröhren unter den Lichtaugen"""
    m = M("strahl", (1, .95, .85), 0, 0.5, emit=(1, .93, .8), estr=0.35, alpha=alpha_)
    for i, (x, y) in enumerate(xy):
        z1 = roof_z(x); z0 = floor_z(x)
        prof = [(9.8, z1), (12.3, z1), (13.5, z0 + 0.5), (10.5, z0 + 0.5), (9.8, z1)]
        o = L.lathe(f"shaft{i}", prof, 40, m); o.location = (x, y, 0)
    return m

def hall_lights():
    """Grundlicht in der Halle (Bahnsteigbeleuchtung)"""
    for k, y in enumerate(KROWS):
        ld = bpy.data.lights.new(f"bl{k}", "AREA"); ld.shape = "RECTANGLE"; ld.size = 420; ld.size_y = 3; ld.energy = 30000; ld.color = (1.0, 0.9, 0.78)
        o = L.link(bpy.data.objects.new(f"bl{k}", ld)); o.location = (0, y, 5.5); o.rotation_euler = (0, 0, 0)

def s_halle():
    v = BASEVAR
    w = sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (0.35, 0.45, 0.6, 1); w.inputs[1].default_value = 0.6
    xy = kelch_xy()
    if v in ("oben", "fertig", "dach"):          # Außen: Park über der Halle mit Lichtaugen
        sky(2.5 if v != "oben" else 9, 235, 0.45, 2.6)
        hall(roof=True, kelche=False, eyes_light=False, walls=False, platforms=False)
        g = L.box("park", (HX1 - HX0 + 600, 600, 1.0), loc=(0, 0, 13.5), m=GRAS)
        for i, (x, y) in enumerate(xy):   # Lichtaugen leuchten von innen (Dämmerung)
            if v == "fertig":
                bpy.data.objects[f"auge{i}"].data.materials[0] = M(f"augeg{i}", (0.3, .3, .3), 0.5, 0.08, emit=(1, .82, .55), estr=0.8, alpha=0.75)
            bpy.data.objects[f"auge{i}"].location.z = 13.9
        # Bäume am Rand
        rng = random.Random(4)
        for i in range(70):
            x = rng.uniform(-380, 380); y = rng.choice([-1, 1]) * rng.uniform(70, 260)
            bpy.ops.mesh.primitive_ico_sphere_add(radius=rng.uniform(5, 8), subdivisions=2, location=(x, y, 20)); t = bpy.context.active_object; L.setmat(t, M("baumk", (0.006, 0.018, 0.008), 0, 0.9)); t.scale = (1, 1, 1.2)
            L.cyl(f"st{i}", 0.5, 7, loc=(x, y, 15.5), m=HOLZ, verts=6)
        if v == "dach":
            for j in range(14):
                r = L.empty(f"p{j}", (0, 0, 14.0)); figur((0, 0, 0), m=M(f"fig{j}", (0.2 + 0.05 * (j % 4), 0.2, 0.25), 0, 0.7), root=r)
                y0 = -40 + 6 * j; x0 = -120 + 17 * j
                def fn(f, u, r=r, x0=x0, y0=y0, j=j): K(r, f, loc=(x0 + (1 if j % 2 else -1) * 1.3 * u * DUR, y0, 14.0))
                frames(fn)
            c, tg = cam((-150, -110, 34), (-40, 0, 14), 32)
            path(c, tg, [(-150, -110, 34), (-90, -100, 29)], [(-40, 0, 14), (0, 0, 14)])
        elif v == "oben":
            c, tg = cam((-260, -260, 190), (0, 0, 10), 30)
            path(c, tg, [(-260, -260, 190), (-120, -300, 170)], [(0, 0, 10), (30, 0, 10)])
        else:
            c, tg = cam((260, -230, 70), (0, 0, 10), 28)
            path(c, tg, [(260, -230, 70), (120, -260, 60)], [(0, 0, 10), (-40, 0, 10)])
        return
    if v in ("gefaelle", "rollen"):               # Seitenschnitt, Höhe 6-fach überhöht (Schema)
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.025, 1)
        hall(roof=False, kelche=False, eyes_light=False, walls=False, platforms=True)
        bpy.data.objects["hallenboden"].hide_render = True
        L.box("erde", (470, 90, 8), loc=(0, 0, -6), m=tex_mat("erdeg", (0.18, 0.15, 0.12), 0.3, 0.9, 0.05, 0.3))
        for vv in bpy.data.objects["erde"].data.vertices:
            if vv.co.z > 0: vv.co.z += floor_z(vv.co.x) + 2
        gl = L.box("horiz", (440, 0.6, 0.35), loc=(0, -46, floor_z(HX0 + 10) + 0.95), m=GLOW_W)
        for vv in gl.data.vertices: vv.co.x += 220
        gl.location.x = HX0 + 8
        hm = glowmat("haus_g", (1, .6, .25), 0.75, 2.0)
        hs = L.box("haus_s", (9, 7, 4.4), loc=(205, -46, floor_z(205) + 0.95), m=hm)
        for vv in hs.data.vertices: vv.co.z += 2.2
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-4.8, -3.8, 0), (4.8, -3.8, 0), (4.8, 3.8, 0), (-4.8, 3.8, 0), (-4.8, 0, 2.0), (4.8, 0, 2.0))]
        for f_ in ((0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)): bm.faces.new([vs[i] for i in f_])
        me = bpy.data.meshes.new("hd"); bm.to_mesh(me); bm.free(); hd = L.link(bpy.data.objects.new("hd", me)); L.setmat(hd, hm); hd.location = (205, -46, floor_z(205) + 0.95 + 4.4)
        def fn(f, u):
            K(gl, f, s=(max(0.001, ease(seg(u, 0.05, 0.4))), 1, 1)); K(hs, f, s=(1, 1, max(0.001, ease(seg(u, 0.45, 0.7)))))
            K(hd, f, s=(1, 1, max(0.001, ease(seg(u, 0.6, 0.8)))), loc=(205, -46, floor_z(205) + 0.95 + 4.4 * ease(seg(u, 0.45, 0.7))))
        frames(fn)
        if v == "rollen":
            gm = glowmat("wagen_g", (0.5, 0.75, 1.0), 0.6, 2.5); tr = train("geist", 1, ghost=gm)
            tr.rotation_euler = (0, math.atan(0.015), 0)
            def fr(f, u): x = -120 + 230 * ease(u) ** 1.6; K(tr, f, loc=(x, -35.25, floor_z(x) + 0.1))
            frames(fr)
        root = L.empty("ueberhoehung", (0, 0, 0))
        for o in list(bpy.data.objects):
            if o.type in ("MESH", "EMPTY") and o.parent is None and o is not root: o.parent = root
        root.scale = (1, 1, 10.0)
        for k in range(3):
            ld = bpy.data.lights.new(f"sl{k}", "AREA"); ld.size = 200; ld.energy = 400000; o = L.link(bpy.data.objects.new(f"sl{k}", ld)); o.location = (-200 + 200 * k, -300, 80); o.rotation_euler = (math.radians(70), 0, 0)
        c, tg = cam((0, -700, -40), (0, 0, -40), 50)
        c.data.type = "ORTHO"; c.data.ortho_scale = 490 if v == "gefaelle" else 320
        if v == "rollen": path(c, tg, [(-40, -700, -28), (60, -700, -48)], [(-40, 0, -28), (60, 0, -48)])
        else: path(c, tg, [(0, -700, -40), (0, -700, -42)], [(0, 0, -40), (0, 0, -42)])
        return
    if v in ("bau", "drei", "kelche"):           # Bau der Kelche (offene Baugrube)
        sky(5, 230, 0.45, 2.8)
        obs = hall(roof=(v == "kelche"), kelche=True, eyes_light=False, walls=(v == "kelche"), platforms=False)
        em = tex_mat("erdrand", (0.22, 0.19, 0.15), 0.3, 0.9, 0.05, 0.4)
        for nm, sz, lc in (("rn", (1400, 600, 24), (0, 343, -1)), ("rs", (1400, 600, 24), (0, -343, -1)), ("ro", (500, 90, 24), (480, 0, -1)), ("rw", (500, 90, 24), (-480, 0, -1))):
            L.box(nm, sz, loc=lc, m=em)
        for i in range(6): tower_crane(f"k{i}", (-200 + 80 * i, -60 if i % 2 else 60, 11), 50, 40, i)
        order = [k for k in obs["kelche"]]
        if v == "bau": sel = [obs["kelche"][i] for i in (0, 1, 2, 3, 4, 5, 6)]
        elif v == "drei": sel = [obs["kelche"][i] for i in (1, 2, 3)]
        else: sel = obs["kelche"]
        for k in obs["kelche"]:
            if k not in sel: k.hide_render = (v != "kelche")
        n = len(sel)
        for j, k in enumerate(sel):
            if v == "drei": a, b = 0.05, 0.9
            elif v == "bau": a, b = 0.05 + 0.1 * j, 0.35 + 0.1 * j
            else: a, b = 0.02 + 0.5 * (j / n), 0.12 + 0.5 * (j / n)
            def fn(f, u, k=k, a=a, b=b): K(k, f, s=(1, 1, max(0.002, ease(seg(u, a, b)))))
            frames(fn)
        if v == "kelche":
            dm = obs["dach"]; am = M("dachal", (0.8, 0.79, 0.76), 0, 0.55, alpha=1.0); dm.data.materials[0] = am
            def fd(f, u): KV(alpha(am), f, ease(seg(u, 0.7, 0.95)))
            frames(fd)
            for o in bpy.data.objects:
                if o.name.startswith("auge"): o.hide_render = True
            sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.4
            c, tg = cam((-260, -150, 60), (-20, 0, 0), 26)
            path(c, tg, [(-260, -150, 60), (-200, -170, 50)], [(-20, 0, 0), (20, 0, 0)])
        else:
            crane = tower_crane("kran", (-60, 52, -6), 60, 50, 0.4)
            def fc(f, u): K(crane[1], f, rot=(0, 0, 0.4 + 1.2 * u))
            frames(fc)
            if v == "drei": c, tg = cam((-64, 32, 7), (-64, -28.5, 6), 15); path(c, tg, [(-70, 34, 8), (-58, 30, 6)], [(-66, -28.5, 6), (-62, -28.5, 6)])
            else: c, tg = cam((-280, -5, 34), (-40, -28.5, 0), 26); path(c, tg, [(-290, -5, 34), (-262, -12, 30)], [(-50, -28.5, 0), (-20, -28.5, 0)])
        return
    # Innenansichten
    obs = hall(roof=True, kelche=True, eyes_light=True, walls=True)
    hall_lights()
    if v in ("licht",): shafts(xy, 0.03)
    sc.view_settings.exposure = -0.25
    if v in ("hook",):
        c, tg = cam((-215, -9.5, 3.0), (-120, 6, 8), 20)
        path(c, tg, [(-215, -9.5, 3.0), (-150, -4.0, 4.5)], [(-120, 6, 8), (-60, 8, 7)])
    elif v == "leer":
        c, tg = cam((-200, -28.5, 2.6), (-60, -20, 2.5), 24)
        path(c, tg, [(-200, -28.5, 2.6), (-150, -28.5, 2.4)], [(-60, -20, 2.5), (-10, -20, 1.8)])
    elif v == "licht":
        x, y = xy[9]
        c, tg = cam((x - 18, y - 16, floor_z(x) + 2.0), (x, y, roof_z(x) + 2), 16)
        path(c, tg, [(x - 18, y - 16, floor_z(x) + 2.0), (x - 14, y - 22, floor_z(x) + 2.2)], [(x, y, roof_z(x) + 2), (x + 2, y, roof_z(x) + 2)])
    elif v == "gleise":
        c, tg = cam((-215, -2.75, floor_z(-215) + 1.0), (200, -2.75, floor_z(200) + 0.6), 30)
        path(c, tg, [(-215, -2.75, floor_z(-215) + 1.0), (-170, -2.75, floor_z(-170) + 0.8)], [(200, -2.75, floor_z(200) + 0.6), (220, -2.75, floor_z(220) + 0.5)])
    elif v == "luft":
        m_ = glowmat("luftg", (1, .45, .12), 0.55, 3.0); ars = []
        for j in range(16):
            a_ = arrow(f"luft{j}", (230, 0, 0), (-1, 0, 0), length=9, r=0.9, m=m_); ars.append(a_)
        rng = random.Random(2)
        for j, a_ in enumerate(ars):
            yy = rng.uniform(-36, 36); zz = rng.uniform(1, 7); ph = rng.random()
            def fn(f, u, a_=a_, yy=yy, zz=zz, ph=ph):
                q = (u * 1.4 + ph) % 1.0; x = 240 - 200 * q; K(a_, f, loc=(x, yy, floor_z(x) + zz))
            frames(fn)
        c, tg = cam((60, -30, floor_z(60) + 6), (220, 0, floor_z(220) + 4), 26)
        path(c, tg, [(60, -30, floor_z(60) + 6), (90, -26, floor_z(90) + 5)], [(220, 0, floor_z(220) + 4), (230, 0, floor_z(230) + 4)])
    elif v == "zug":
        tr = train("zug", 7); tr.rotation_euler = (0, -math.atan(0.015), pi)
        def fn(f, u):
            x = 420 - 330 * (1 - (1 - u) ** 1.8); K(tr, f, loc=(x - 0, 2.75, floor_z(x) + 0.12))
        frames(fn)
        c, tg = cam((60, -14, floor_z(60) + 3.0), (140, 2.75, floor_z(140) + 2.5), 24)
        path(c, tg, [(60, -14, floor_z(60) + 3.0), (-60, -30, floor_z(-60) + 9.0)], [(140, 2.75, floor_z(140) + 2.5), (60, 0, floor_z(60) + 4)])
    else:
        c, tg = cam((0, -36, 3), (100, -20, 3), 24)
        path(c, tg, [(0, -36, 3), (40, -36, 2.6)], [(100, -20, 3), (140, -20, 2)])

# ---------- Kessel (Stadt) ----------
HALL_Y = 160.0
def kessel_ground(alpha_=None, pit=False):
    S_ = 5200; res = 260
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res, y_subdivisions=res, size=S_, location=(0, 0, 0)); t = bpy.context.active_object; t.name = "gelaende"
    me = t.data; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    x, y = co[:, 0], co[:, 1]; r = np.hypot(x, y - 200); ang = np.arctan2(y - 200, x)
    z = 230 * smoothstep(750, 1700, r)
    z *= 1 - 0.85 * np.exp(-((ang - math.radians(70)) / 0.35) ** 2) * smoothstep(600, 900, r)   # Neckartal nach Norden offen
    z += (np.sin(x / 140) * 14 + np.sin(y / 97 + 1) * 10) * smoothstep(800, 1300, r)
    if pit:
        inside = (np.abs(x) < 240) & (np.abs(y - HALL_Y) < 50); z[inside] = -16
    co[:, 2] = z; me.vertices.foreach_set("co", co.ravel()); me.update()
    for p in me.polygons: p.use_smooth = True
    m = terrain_mat()
    if alpha_ is not None:
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha_
    L.setmat(t, m)
    vg = t.vertex_groups.new(name="wald"); vg.add([i for i in range(len(z)) if 60 < z[i] < 228 and r[i] > 1000], 1.0, "REPLACE")
    vg2 = t.vertex_groups.new(name="haeuser"); vg2.add([i for i in range(len(z)) if 15 < z[i] < 200 and 850 < r[i] < 1500], 1.0, "REPLACE")
    bpy.ops.mesh.primitive_cone_add(radius1=5, radius2=0, depth=16, vertices=7, location=(0, 0, -800)); tr = bpy.context.active_object; L.setmat(tr, M("nadel", (0.02, 0.045, 0.02), 0, 0.9))
    bpy.ops.mesh.primitive_ico_sphere_add(radius=6.0, subdivisions=1, location=(0, 0, -820)); lb = bpy.context.active_object; L.setmat(lb, M("laub", (0.05, 0.075, 0.025), 0, 0.9))
    col = bpy.data.collections.new("baeume"); sc.collection.children.link(col)
    for o in (tr, lb): sc.collection.objects.unlink(o); col.objects.link(o); o.location = (0, 0, 0)
    hs = L.box("hausi", (12, 9, 7), loc=(0, 0, -900), m=M("hausw", (0.30, 0.25, 0.22), 0, 0.85)); col2 = bpy.data.collections.new("haeuserc"); sc.collection.children.link(col2)
    sc.collection.objects.unlink(hs); col2.objects.link(hs); hs.location = (0, 0, 3)
    for nm, cl, cnt, vgn in (("ps", col, int(os.environ.get("MW_TREES", "16000")), "wald"), ("ph", col2, 1400, "haeuser")):
        ps = t.modifiers.new(nm, "PARTICLE_SYSTEM"); pset = ps.particle_system.settings
        pset.type = "HAIR"; pset.use_advanced_hair = True; pset.count = cnt; pset.hair_length = 1.0
        pset.render_type = "COLLECTION"; pset.instance_collection = cl; pset.use_collection_pick_random = True
        pset.particle_size = 1.0; pset.size_random = 0.4; pset.use_rotations = True; pset.rotation_mode = "OB_Z"; pset.phase_factor_random = 2.0
        pset.distribution = "RAND"; pset.use_even_distribution = True; ps.particle_system.vertex_group_density = vgn
    tr.hide_viewport = lb.hide_viewport = True
    return t

class MeshBatch:
    """viele Quader in EINEM Mesh (schnell statt tausender bpy.ops-Aufrufe)"""
    def __init__(s, name, m): s.bm = bmesh.new(); s.name = name; s.m = m
    def add(s, size, loc):
        from mathutils import Matrix
        mat_ = Matrix.Translation(loc) @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
        bmesh.ops.create_cube(s.bm, size=1.0, matrix=mat_)
    def done(s):
        me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
        ob = L.link(bpy.data.objects.new(s.name, me)); L.setmat(ob, s.m); return ob

def city(seed=3, avoid=None, grow=None):
    """Häuserblocks im Talboden, Fenster leuchten in der Dämmerung."""
    rng = random.Random(seed)
    mats = [M(f"fass{i}", c, 0, 0.8) for i, c in enumerate(((0.30, 0.28, 0.26), (0.36, 0.34, 0.31), (0.24, 0.23, 0.22), (0.40, 0.35, 0.29)))]
    B = [MeshBatch(f"stadt{i}", m) for i, m in enumerate(mats)]; FW = MeshBatch("fenster", FENSTER)
    for gx in range(-14, 15):
        for gy in range(-12, 18):
            x = gx * 62 + rng.uniform(-6, 6); y = gy * 62 + rng.uniform(-6, 6)
            if math.hypot(x, y - 200) > 820 + rng.uniform(-80, 60): continue
            if -110 < x < 110 and -60 < y < 1900: continue          # Gleisfeld
            if -260 < x < 260 and HALL_Y - 70 < y < HALL_Y + 70: continue   # Halle
            if 120 < x < 420 and -40 < y < 760: continue           # Schlossgarten
            if avoid and avoid(x, y): continue
            h = rng.uniform(12, 28) if math.hypot(x, y) < 500 else rng.uniform(9, 18)
            sx, sy = rng.uniform(34, 48), rng.uniform(34, 48)
            rng.choice(B).add((sx, sy, h), (x, y, h / 2))
            for s_ in (-1, 1): FW.add((sx * 0.86, 0.3, h * 0.55), (x, y + s_ * (sy / 2 + 0.05), h * 0.5))
    L.cyl("stadtboden", 870, 0.2, loc=(0, 200, 0.06), m=tex_mat("stadtb", (0.09, 0.09, 0.085), 0.3, 0.85, 0.02, 0.1), verts=96)
    return [b.done() for b in B] + [FW.done()]

def old_station(tracks_alpha=None):
    """Kopfbahnhof: Bonatzbau mit Turm, 16 Gleise nach Norden, 5 Zulaufgleise"""
    BON = M("bonatz", (0.58, 0.55, 0.48), 0, 0.85, bump=0.3)
    L.box("bonatz", (300, 36, 20), loc=(0, -10, 10), m=BON); L.box("turm", (14, 14, 58), loc=(118, -18, 29), m=BON)
    L.box("halle_alt", (180, 60, 8), loc=(0, 40, 4), m=M("bahnsteigdach", (0.3, 0.3, 0.32), 0.4, 0.5))
    tm = SCHIENE if tracks_alpha is None else M("schiene_a", (0.5, 0.5, 0.52), 0.8, 0.3, alpha=1.0)
    bm_ = SCHOTTER if tracks_alpha is None else M("schotter_a", (0.16, 0.14, 0.12), 0, 0.95, alpha=1.0)
    L.box("gleisbett", (170, 1150, 0.4), loc=(0, 640, 0.2), m=bm_)
    if tracks_alpha is not None: tracks_alpha.extend([bm_, tm])
    rails = []
    for i in range(16):
        x = -75 + 10 * i
        for s in (-0.72, 0.72):
            r = L.box(f"g{i}{s}", (0.15, 1100, 0.3), loc=(x + s, 620, 0.55), m=tm); rails.append(r)
        L.box(f"pb{i}", (2.2, 0.8, 1.2), loc=(x, 72, 0.9), m=M("prellbock", (0.6, 0.05, 0.03), 0, 0.5))
    for i in range(5):    # Zulauf nach Norden
        x = -20 + 10 * i
        for s in (-0.72, 0.72): L.box(f"z{i}{s}", (0.15, 1600, 0.3), loc=(x + s, 2000, 0.55), m=tm)
    L.box("zulaufbett", (60, 1600, 0.4), loc=(0, 2000, 0.2), m=SCHOTTER)
    return rails

def ghost_hall(name="geist", col=(1.0, 0.45, 0.15), a=0.3, e=1.8):
    gm = glowmat(name + "_m", col, a, e)
    root = L.empty(name, (0, HALL_Y, 0))
    b = L.box(name + "_b", (450, 80, 12), loc=(0, 0, 6), m=gm); b.parent = root
    for i in range(8):
        l = L.box(name + f"_l{i}", (450, 0.6, 0.3), loc=(0, -35 + 10 * i, 0.3), m=GLOW_W); l.parent = root
    return root, gm

def tube(name, pts, r=4.0, m=None, grow=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    cu.bevel_depth = r; cu.bevel_resolution = 2; cu.use_fill_caps = True
    ob = L.link(bpy.data.objects.new(name, cu)); ob.data.materials.append(m or GLOW)
    if grow:
        a, b = grow
        for f in range(1, N + 1, 2):
            u = (f - 1) / max(N - 1, 1); cu.bevel_factor_end = max(0.001, ease(seg(u, a, b))); cu.keyframe_insert("bevel_factor_end", frame=f)
    return ob

def s_kessel():
    v = BASEVAR
    night = v in ("ueber", "zeitraffer", "rohre", "park", "baustelle")
    sky(1.5 if night else 6, 240, 0.5, 2.4)
    pit = v in ("grube", "zeitraffer", "baustelle", "rohre")
    trans = 0.28 if v in ("durch", "netz") else (0.7 if v == "dreh" else None)
    kessel_ground(trans, pit=pit)
    fade = [] if v == "frei" else None
    if v not in ("frei",) or True: old_station(fade)
    RR = [[(-230, HALL_Y), (-230, -60), (-480, -60), (-480, -300)], [(240, HALL_Y), (300, 300), (520, 300), (520, 620)], [(0, HALL_Y - 55), (0, -120), (-180, -120), (-180, -420)]]
    def near(x, y):
        for rt in RR:
            for (ax, ay), (bx, by) in zip(rt, rt[1:]):
                dx, dy = bx - ax, by - ay; t_ = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
                if math.hypot(x - ax - t_ * dx, y - ay - t_ * dy) < 34: return True
        return v in ("rohre",) and math.hypot(x + 400, y + 95) < 70
    city(avoid=near if v == "rohre" else None)
    if v in ("ueber", "ueber2"):
        c, tg = cam((-900, -1300, 520), (0, 300, 0), 30)
        path(c, tg, [(-900, -1300, 520), (-500, -1450, 470)], [(0, 300, 0), (80, 300, 0)])
    elif v == "kopf":
        tr = train("zug", 6); tr.rotation_euler = (0, 0, -pi / 2)
        def fn(f, u):
            if u < 0.45: y = 900 - 790 * ease(u / 0.45)
            elif u < 0.6: y = 110
            else: y = 110 + 600 * ease((u - 0.6) / 0.4) ** 1.5
            K(tr, f, loc=(-5, y, 0.7))
        frames(fn)
        c, tg = cam((70, 20, 38), (-5, 260, 0), 28)
        path(c, tg, [(70, 20, 38), (55, 0, 34)], [(-5, 260, 0), (-5, 230, 0)])
    elif v == "dreh":
        g, gm = ghost_hall()
        g.rotation_euler = (0, 0, pi / 2); g.location = (0, 520, 0)
        def fn(f, u):
            K(g, f, rot=(0, 0, pi / 2 * (1 - ease(seg(u, 0.08, 0.5)))), loc=(0, lerp(520, HALL_Y, ease(seg(u, 0.08, 0.5))), -14 * ease(seg(u, 0.55, 0.9))))
        frames(fn)
        c, tg = cam((-700, -650, 380), (0, 250, 0), 30)
        path(c, tg, [(-700, -650, 380), (-560, -720, 340)], [(0, 250, 0), (0, 230, -5)])
    elif v in ("durch", "netz"):
        g, gm = ghost_hall("halle", (0.6, 0.8, 1.0), 0.35, 1.5); g.location = (0, HALL_Y, -16)
        tm = glowmat("tunnelg", ORANGE, 0.85, 4.0)
        routes = [[(225, HALL_Y, -10), (500, 400, -25), (700, 900, -30), (650, 1500, -20)],          # Feuerbach / Norden
                  [(225, HALL_Y, -10), (650, 120, -30), (1300, 150, -20), (1900, 400, 40)],           # Bad Cannstatt / Ost
                  [(-225, HALL_Y, -10), (-500, -100, -10), (-700, -800, 60), (-650, -1700, 230)],     # Fildertunnel nach Süden
                  [(-225, HALL_Y, -10), (-650, 260, -20), (-1300, 300, 30), (-1900, 150, 200)]]
        for i, rt in enumerate(routes):
            tube(f"tun{i}", rt, 6.0, tm, grow=(0.05 + 0.08 * i, 0.55 + 0.08 * i) if v == "netz" else None)
        if v == "durch":
            for j, (rt, d) in enumerate(((routes[1], 1), (routes[2], -1))):
                tr = train(f"z{j}", 5, lights=True); m_ = glowmat(f"zg{j}", (1, 1, 1), 0.9, 4.0)
                for ch in tr.children: ch.data.materials.clear(); ch.data.materials.append(m_)
                def fn(f, u, tr=tr, d=d, j=j):
                    x = d * (-120 + 700 * u); K(tr, f, loc=(x, HALL_Y - 20 + 40 * j, -15 if abs(x) < 240 else -15 - 0.02 * (abs(x) - 240)), rot=(0, 0, 0 if d > 0 else pi))
                frames(fn)
        c, tg = cam((-900, -900, 520), (0, 200, -20), 30)
        path(c, tg, [(-900, -900, 520), (-700, -1050, 480)], [(0, 200, -20), (60, 200, -20)])
    elif v == "frei":
        for m_ in fade:
            def fn(f, u, m_=m_): KV(alpha(m_), f, 1 - ease(seg(u, 0.05, 0.4)))
            frames(fn)
        rng = random.Random(9); nb = []
        mats = [M(f"neu{i}", c, 0, 0.7) for i, c in enumerate(((0.7, 0.68, 0.64), (0.5, 0.52, 0.55), (0.62, 0.58, 0.52)))]
        for gx in range(-1, 2):
            for gy in range(4, 18):
                x = gx * 55; y = gy * 70
                h = rng.uniform(12, 30); b = L.box(f"nb{gx}{gy}", (40, 50, h), loc=(x, y, 0), m=rng.choice(mats))
                for vv in b.data.vertices: vv.co.z += h / 2
                a = 0.35 + 0.5 * rng.random()
                def fn(f, u, b=b, a=a): K(b, f, s=(1, 1, max(0.002, ease(seg(u, a, min(1, a + 0.25))))))
                frames(fn)
        c, tg = cam((420, -300, 330), (0, 650, 0), 30)
        path(c, tg, [(420, -300, 330), (520, -200, 300)], [(0, 650, 0), (0, 700, 0)])
    elif v == "zulauf":
        gm5 = glowmat("z5", ORANGE, 0.9, 5.0); gm8 = glowmat("z8", (0.4, 0.75, 1.0), 0.9, 5.0)
        ls5 = [L.box(f"l5_{i}", (2.0, 900, 1.2), loc=(-20 + 10 * i, 1250, 1.4), m=gm5) for i in range(5)]
        ls8 = [L.box(f"l8_{i}", (2.0, 900, 1.2), loc=(-35 + 10 * i, 1250, 3.2), m=gm8) for i in range(8)]
        def fn(f, u):
            KV(alpha(gm5), f, 0.9 * (ease(seg(u, 0.05, 0.25)) - ease(seg(u, 0.5, 0.65))))
            KV(alpha(gm8), f, 0.9 * ease(seg(u, 0.55, 0.8)))
        frames(fn)
        c, tg = cam((-320, 400, 230), (0, 1300, 0), 32)
        path(c, tg, [(-320, 400, 230), (-280, 500, 210)], [(0, 1300, 0), (0, 1350, 0)])
    elif v in ("grube", "zeitraffer", "baustelle", "rohre"):
        wm = water_mat("grubenwasser", (0.02, 0.05, 0.06), 0.3); L.box("wasser", (470, 96, 0.2), loc=(0, HALL_Y, -15.2), m=wm)
        for s in (-1, 1):
            L.box(f"spund{s}", (480, 1.2, 18), loc=(0, HALL_Y + s * 50, -7), m=STAHL_D); L.box(f"spundq{s}", (1.2, 100, 18), loc=(s * 240, HALL_Y, -7), m=STAHL_D)
        cranes = [tower_crane(f"kran{i}", (-180 + 120 * i, HALL_Y + (60 if i % 2 else -60), 0), 55, 50, i * 1.1) for i in range(4)]
        def fc(f, u):
            for i, (_, tn) in enumerate(cranes): K(tn, f, rot=(0, 0, i * 1.1 + (0.8 if i % 2 else -0.6) * u))
        frames(fc)
        if v in ("zeitraffer", "baustelle"):
            xy = kelch_xy(); ks = []
            for i, (x, y) in enumerate(xy):
                k = kelch(f"k{i}", (x, HALL_Y + y * 0.98, -15), H=12.5, eye=True); ks.append(k)
                a = 0.02 + 0.75 * (i / len(xy)) if v == "zeitraffer" else 0
                if v == "zeitraffer":
                    def fn(f, u, k=k, a=a): K(k, f, s=(1, 1, max(0.002, ease(seg(u, a, a + 0.18)))))
                    frames(fn)
                elif i > 18: k.hide_render = True
            for i in range(4):
                p = point(f"fl{i}", (-180 + 120 * i, HALL_Y - 40, 25), 400000, (1, .85, .65), 2)
        if v == "rohre":
            rng = random.Random(5); pipes = []
            routes = [[(-230, HALL_Y, 4.5), (-230, -60, 4.5), (-480, -60, 4.5), (-480, -300, 4.5)],
                      [(240, HALL_Y, 4.5), (300, 300, 4.5), (520, 300, 4.5), (520, 620, 4.5)],
                      [(0, HALL_Y - 55, 4.5), (0, -120, 4.5), (-180, -120, 4.5), (-180, -420, 4.5)]]
            for j, rt in enumerate(routes):
                for k_, off in enumerate((-1.0, 0.0, 1.0)):
                    pts = [(p[0] + off, p[1] + off, p[2] + 0.2 * k_) for p in rt]
                    tube(f"rohr{j}{k_}", pts, 0.32, BLAU)
                for a_, b_ in zip(rt, rt[1:]):
                    dist = math.dist(a_, b_); n_ = int(dist / 18)
                    for q in range(n_ + 1):
                        t_ = q / max(n_, 1); x = lerp(a_[0], b_[0], t_); y = lerp(a_[1], b_[1], t_)
                        L.box(f"st{j}{q}{x:.0f}", (0.3, 0.3, 4.5), loc=(x, y, 2.25), m=BLAU)
            if ALT:
                c, tg = cam((-560, -380, 60), (-300, 0, 0), 28); path(c, tg, [(-560, -380, 60), (-600, -320, 220)], [(-300, 0, 0), (-200, 400, 60)])
            else:
                c, tg = cam((-400, -95, 14), (-300, -60, 4), 26); path(c, tg, [(-400, -95, 14), (-360, -98, 12)], [(-300, -60, 4), (-250, -60, 4)])
            return
        if v == "grube": c, tg = cam((-380, -260, 160), (0, HALL_Y, -15), 30); path(c, tg, [(-380, -260, 160), (-300, -300, 140)], [(0, HALL_Y, -15), (40, HALL_Y, -15)])
        elif v == "zeitraffer": c, tg = cam((-260, 330, 150), (0, HALL_Y, -12), 30); path(c, tg, [(-280, 360, 150), (-120, 420, 140)], [(0, HALL_Y, -12), (20, HALL_Y, -12)])
        else: c, tg = cam((-900, -900, 480), (0, 200, 0), 32); path(c, tg, [(-900, -900, 480), (-760, -1000, 440)], [(0, 200, 0), (40, 200, 0)])
    elif v == "park":
        rng = random.Random(12)
        for i in range(160):
            x = rng.uniform(140, 410); y = rng.uniform(-20, 740)
            bpy.ops.mesh.primitive_ico_sphere_add(radius=rng.uniform(6, 10), subdivisions=2, location=(x, y, 15)); t = bpy.context.active_object; L.setmat(t, M("pk", (0.04, 0.07, 0.025), 0, 0.9)); t.scale = (1, 1, 1.25)
            L.cyl(f"pst{i}", 0.7, 9, loc=(x, y, 4.5), m=HOLZ, verts=6)
        for i in range(10): point(f"lat{i}", (rng.uniform(150, 400), rng.uniform(0, 700), 5), 3000, (1, .8, .5), 0.3)
        c, tg = cam((300, -30, 30), (290, 350, 6), 26)
        path(c, tg, [(300, -30, 30), (310, 10, 28)], [(290, 350, 6), (300, 380, 6)])

# ---------- Untergrund (Schnitt-Diorama) ----------
LAY = [("Mutterboden / Stadt", 0, -4, (0.25, 0.2, 0.14)), ("Lockergestein", -4, -18, (0.36, 0.29, 0.2)), ("Grundwasser", -18, -34, (0.22, 0.27, 0.3)),
       ("Gipskeuper", -34, -70, (0.42, 0.4, 0.36)), ("Trennschicht", -70, -84, (0.18, 0.17, 0.16)), ("Muschelkalk (Mineralwasser)", -84, -130, (0.12, 0.2, 0.3))]
def diorama(w=420, d=120, layers=LAY, water_glow=True):
    """Erdblock mit Schichten, Vorderseite offen zur Kamera (−Y)."""
    obs = {}
    for nm, z0, z1, col in layers:
        m = tex_mat("lay_" + nm[:6], col, 0.3, 0.9, 0.05, 0.4)
        o = L.box("lay_" + nm[:6], (w, d, z0 - z1), loc=(0, 0, (z0 + z1) / 2), m=m); obs[nm] = o
    if water_glow:
        gm = M("mineralg", (0.02, 0.12, 0.35), 0, 0.3, emit=(0.1, 0.4, 1.0), estr=0.6)
        nt = gm.node_tree; b = nt.nodes["Principled BSDF"]; geo = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        nz = nt.nodes.new("ShaderNodeTexWave"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Distortion"].default_value = 6
        nt.links.new(geo.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.03; mr.inputs["To Max"].default_value = 0.35
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Emission Strength"])
        o = L.box("mineral_front", (w, 0.5, 40), loc=(0, -d / 2 - 0.3, -107), m=gm); obs["mg"] = (gm, mp)
        def fn(f, u): mp.inputs["Location"].default_value = (u * 8, 0, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=f)
        frames(fn)
    L.box("strasse", (w, d, 0.3), loc=(0, 0, 0.15), m=ASPH)
    rng = random.Random(1)
    for i in range(9):
        x = -w / 2 + 25 + i * (w - 50) / 8
        if abs(x) < 70: continue
        h = rng.uniform(10, 24); L.box(f"hb{i}", (30, 36, h), loc=(x, 15, h / 2), m=M(f"hbm{i}", (0.55, 0.52, 0.48), 0, 0.8))
    return obs

def studio_dark():
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.012, 0.014, 1)
    L.box("studioboden", (3000, 3000, 1), loc=(0, 0, -150), m=M("sb", (0.03, 0.03, 0.033), 0, 0.6))
    for i, (loc, e, col) in enumerate((((-300, -500, 260), 2.6e6, (1, .92, .82)), ((420, -300, 120), 1.2e6, (0.7, 0.8, 1.0)), ((0, 400, 300), 1.6e6, (1, .6, .3)))):
        ld = bpy.data.lights.new(f"k{i}", "AREA"); ld.size = 200; ld.energy = e; ld.color = col
        o = L.link(bpy.data.objects.new(f"k{i}", ld)); o.location = loc
        c_ = o.constraints.new("TRACK_TO"); c_.target = L.empty(f"kt{i}", (0, 0, -40)); c_.track_axis = "TRACK_NEGATIVE_Z"; c_.up_axis = "UP_Y"

def tunnel_ring(name, loc, R=5.4, t=0.6, L_=40, axis="Y", m=None, open_front=False):
    prof = [(R, -L_ / 2), (R + t, -L_ / 2), (R + t, L_ / 2), (R, L_ / 2), (R, -L_ / 2)]
    o = L.lathe(name, prof, 64, m or BETON); o.location = loc
    if axis == "Y": o.rotation_euler = (pi / 2, 0, 0)
    elif axis == "X": o.rotation_euler = (0, pi / 2, 0)
    return o

def s_unter():
    v = BASEVAR
    studio_dark()
    if v in ("mineral", "quellen", "druck", "infil"):
        obs = diorama()
        # Baugrube oben in der Mitte
        L.box("grube_cut", (140, 121, 16.2), loc=(0, -0.6, -7.9), m=M("grubeb", (0.05, 0.045, 0.04), 0, 0.9))
        gw = M("grundw", (0.1, 0.35, 0.8), 0, 0.2, emit=(0.15, 0.4, 1.0), estr=0.8, alpha=0.55)
        if v == "quellen":
            gm = glowmat("quellg", (0.3, 0.7, 1.0), 0.9, 6.0)
            for i, x in enumerate((-160, -90, 120, 170)):
                pts = [(x + 6 * math.sin(k * 0.8 + i), -61, -110 + 9 * k) for k in range(13)]
                tube(f"q{i}", pts, 1.3, gm, grow=(0.05 + 0.1 * i, 0.6 + 0.1 * i))
        if v == "druck":
            wl = L.box("gwspiegel", (140, 2, 1.0), loc=(0, -61, -20), m=gw)
            def fn(f, u): K(wl, f, loc=(0, -61, -20 - 14 * ease(seg(u, 0.05, 0.45))))
            frames(fn)
            m_ = glowmat("drpf", ORANGE, 0.9, 4.0)
            for i, x in enumerate((-40, -15, 10, 35)):
                a_ = arrow(f"dp{i}", (x, -64, -100), (0, 0, 1), length=24, r=3, m=m_)
                def fa(f, u, a_=a_, x=x): K(a_, f, loc=(x, -64, -100 + 30 * ease(seg(u, 0.4, 0.95))), s=max(0.001, ease(seg(u, 0.4, 0.55))))
                frames(fa)
            pmp = L.box("pumpe", (8, 8, 30), loc=(0, -40, -5), m=GELB)
        if v == "infil":
            for s, x0 in ((-1, -20), (1, 20)):
                pass
            pts_out = [(0, -62, -10), (0, -62, 8), (-120, -62, 8), (-120, -62, -30)]
            tube("leitung", pts_out, 1.4, BLAU)
            L.box("reinigung", (18, 14, 12), loc=(-60, -55, 6), m=M("rein", (0.6, 0.6, 0.62), 0.3, 0.5))
            drops = []
            dm = M("tropfen", (0.2, 0.5, 1), 0, 0.2, emit=(0.2, 0.55, 1), estr=8)
            segs = pts_out
            for j in range(26):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=1.6, location=(0, -63.5, 0), segments=12, ring_count=6); d = bpy.context.active_object; L.setmat(d, dm)
                ph = j / 26
                def fn(f, u, d=d, ph=ph):
                    q = (u * 1.6 + ph) % 1.0; Ls = [math.dist(a, b) for a, b in zip(segs, segs[1:])]; tot = sum(Ls); s_ = q * tot
                    for (a, b), l_ in zip(zip(segs, segs[1:]), Ls):
                        if s_ <= l_: K(d, f, loc=lerpv(a, b, s_ / l_)); break
                        s_ -= l_
                frames(fn)
            L.box("gw_i", (140, 2, 14), loc=(0, -61, -26), m=gw)
        if v == "mineral":
            c, tg = cam((-160, -330, 40), (0, 0, -80), 28); path(c, tg, [(-160, -330, 40), (-60, -360, -20)], [(0, 0, -80), (0, 0, -100)])
        else:
            c, tg = cam((0, -400, -30), (0, 0, -55), 30); path(c, tg, [(-40, -400, -20), (40, -390, -40)], [(0, 0, -55), (0, 0, -55)])
        return
    if v == "anhydrit":                         # Makro: Gestein, Tropfen, wird weiß und quillt
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=200, y_subdivisions=200, size=8); g = bpy.context.active_object
        tx = bpy.data.textures.new("fels", "VORONOI"); tx.noise_scale = 0.4
        md = g.modifiers.new("d", "DISPLACE"); md.texture = tx; md.strength = 0.25
        m = bpy.data.materials.new("anh"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (0.10, 0.095, 0.09, 1); mx.inputs["B"].default_value = (0.92, 0.9, 0.86, 1)
        geo = nt.nodes.new("ShaderNodeNewGeometry"); vl = nt.nodes.new("ShaderNodeVectorMath"); vl.operation = "LENGTH"; nt.links.new(geo.outputs["Position"], vl.inputs[0])
        rad = nt.nodes.new("ShaderNodeMath"); rad.operation = "LESS_THAN"; nt.links.new(vl.outputs["Value"], rad.inputs[0])
        nt.links.new(rad.outputs[0], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
        L.setmat(g, m)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=(0, 0, 3)); d = bpy.context.active_object; L.setmat(d, M("tropfenw", (0.7, 0.85, 1), 0, 0.02, trans=1.0))
        def fn(f, u):
            K(d, f, loc=(0, 0, max(0.2, 3 - 6 * u / 0.25)) if u < 0.25 else (0, 0, -1), s=1 if u < 0.25 else 0.001)
            KV(rad.inputs[1], f, 4.5 * ease(seg(u, 0.25, 0.9))); KV(md.texture_coords and md.strength or md.strength, f, 0.25) if False else None
            md.strength = 0.25 + 0.35 * ease(seg(u, 0.35, 1.0)); md.keyframe_insert("strength", frame=f)
        frames(fn)
        ld = bpy.data.lights.new("rim", "AREA"); ld.size = 4; ld.energy = 160; o = L.link(bpy.data.objects.new("rim", ld)); o.location = (3, -2, 4)
        c, tg = cam((0, -5.5, 2.4), (0, 0, 0.1), 40, dof=2.0); path(c, tg, [(0, -5.5, 2.4), (0.3, -5.0, 2.0)], [(0, 0, 0.1), (0, 0, 0.1)])
        return
    if v in ("quell", "knautsch"):                # Querschnitt: Röhre im Fels, darunter Anhydrit-Schicht
        fels = L.box("fels", (160, 60, 120), loc=(0, 30, 0), m=tex_mat("felsm", (0.20, 0.18, 0.16), 0.3, 0.9, 0.08, 0.5))
        L.boolean(fels, L.cyl("loch", 6.25, 80, loc=(0, 30, 0), rot=(pi / 2, 0, 0)))
        tunnel_ring("roehre", (0, 30, 0), R=5.4, t=0.85, L_=60, axis="Y", m=tex_mat("tub", (0.5, 0.49, 0.47), 0.15, 0.8, 0.1, 0.2))
        sohle = L.box("sohle", (8.6, 2.0, 1.3), loc=(0, -0.2, -4.7), m=tex_mat("sohlem", (0.55, 0.54, 0.52), 0.15, 0.8, 0.1, 0.2))
        anh = L.box("anh", (160, 0.8, 12), loc=(0, -0.35, -15), m=tex_mat("anhm", (0.34, 0.32, 0.28), 0.25, 0.9, 0.15, 0.5))
        for vv in anh.data.vertices: vv.co.z += 6       # Ursprung an der Unterkante -> wächst nach oben
        anh.location.z = -21
        if v == "knautsch":
            kz = L.box("knautsch", (13, 0.9, 2.2), loc=(0, -0.4, -7.4), m=M("knm", (0.9, 0.62, 0.1), 0, 0.6))
            def fn(f, u):
                s_ = ease(seg(u, 0.15, 0.85)); K(anh, f, s=(1, 1, 1 + 0.12 * s_)); K(kz, f, s=(1, 1, max(0.3, 1 - 0.65 * s_)), loc=(0, -0.4, -7.4 - 0.7 * s_ + 0.0))
            frames(fn)
        else:
            cm = glowmat("riss", ORANGE, 0.95, 6.0)
            cracks = [L.box(f"riss{i}", (0.25, 2.2, 2.2), loc=(x, -0.3, -4.4), m=cm, rot=(0, r_, 0)) for i, (x, r_) in enumerate(((-2.5, 0.4), (1.5, -0.3), (3.3, 0.6)))]
            def fn(f, u):
                s_ = ease(seg(u, 0.1, 0.8)); K(anh, f, s=(1, 1, 1 + 0.6 * s_)); K(sohle, f, loc=(0, -0.2, -4.7 + 1.4 * s_), rot=(0, 0.05 * s_, 0))
                for c_ in cracks: K(c_, f, s=(1, 1, max(0.001, ease(seg(u, 0.55, 0.85)))))
            frames(fn)
            m_ = glowmat("pfq", ORANGE, 0.9, 4.0)
            for i, x in enumerate((-14, 0, 14)): arrow(f"pq{i}", (x, -1.2, -22), (0, 0, 1), length=7, r=1.1, m=m_)
        for i, (loc, e) in enumerate((((-40, -60, 30), 90000), ((40, -50, -10), 40000))):
            ld = bpy.data.lights.new(f"ql{i}", "AREA"); ld.size = 40; ld.energy = e; ld.color = (1, .9, .8)
            o = L.link(bpy.data.objects.new(f"ql{i}", ld)); o.location = loc; c_ = o.constraints.new("TRACK_TO"); c_.target = L.empty(f"qt{i}", (0, 0, -6)); c_.track_axis = "TRACK_NEGATIVE_Z"; c_.up_axis = "UP_Y"
        c, tg = cam((0, -62, -4), (0, 0, -7), 30); path(c, tg, [(-5, -62, -2), (5, -58, -5)], [(0, 0, -7), (0, 0, -8)])
        return
    if v == "damm":                                 # Längsschnitt als Schnittbild
        L.box("fels", (220, 1, 70), loc=(0, 0.6, 0), m=tex_mat("felsd", (0.20, 0.18, 0.16), 0.3, 0.9, 0.08, 0.5))
        L.box("anhs", (220, 0.9, 18), loc=(0, 0.3, -22), m=tex_mat("anhd", (0.32, 0.30, 0.27), 0.2, 0.9, 0.15, 0.5))
        L.box("innen", (180, 1.0, 10.8), loc=(0, 0.2, 0), m=M("innen", (0.015, 0.015, 0.018), 0, 0.9))
        lm = tex_mat("lining", (0.55, 0.54, 0.52), 0.15, 0.8, 0.1, 0.2)
        for z in (5.8, -5.8): L.box(f"lin{z}", (180, 1.1, 0.9), loc=(0, 0.1, z), m=lm)
        wm = glowmat("wasserg", (0.2, 0.55, 1.0), 0.9, 4.0)
        w1 = L.box("wasser1", (1, 1.2, 1.6), loc=(-90, -0.1, 7.2), m=wm); w2 = L.box("wasser2", (1, 1.2, 1.6), loc=(11.5, -0.1, 7.2), m=wm)
        for o in (w1, w2):
            for vv in o.data.vertices: vv.co.x += 0.5
        dm = L.box("dammring", (3.0, 1.3, 16), loc=(10, -0.05, 0), m=M("dammm", (0.8, 0.77, 0.72), 0, 0.7))
        L.box("innen2", (3.2, 1.2, 10.8), loc=(10, -0.2, 0), m=M("innen2", (0.015, 0.015, 0.018), 0, 0.9))
        def fn(f, u):
            K(w1, f, s=(max(0.01, 100 * ease(seg(u, 0.0, 0.4))), 1, 1)); K(w2, f, s=(max(0.01, 70 * (1 - ease(seg(u, 0.55, 0.95)))) if u > 0.4 else 0.01, 1, 1))
            K(dm, f, s=(1, 1, max(0.01, ease(seg(u, 0.3, 0.55)))))
        frames(fn)
        for i, (loc, e) in enumerate((((-40, -80, 30), 90000), ((60, -60, -10), 40000))):
            ld = bpy.data.lights.new(f"dl{i}", "AREA"); ld.size = 60; ld.energy = e
            o = L.link(bpy.data.objects.new(f"dl{i}", ld)); o.location = loc; c_ = o.constraints.new("TRACK_TO"); c_.target = L.empty(f"dt{i}", (0, 0, 0)); c_.track_axis = "TRACK_NEGATIVE_Z"; c_.up_axis = "UP_Y"
        c, tg = cam((0, -75, 2), (0, 0, 0), 35); path(c, tg, [(-6, -75, 2), (8, -70, 1)], [(4, 0, 0), (8, 0, 0)])
        return

def boolean(ob, cutter, op="DIFFERENCE"):
    return L.boolean(ob, cutter, op)

# ---------- Tunnelbohrmaschine ----------
def tbm(name, loc=(0, 0, 0), wheel_rot=True):
    root = L.empty(name, loc)
    sh = L.cyl(name + "_schild", 5.41, 12, loc=(-6, 0, 0), rot=(0, pi / 2, 0), m=M("schild", (0.55, 0.56, 0.58), 0.9, 0.35), verts=64); sh.parent = root
    wheel = L.empty(name + "_rad", (0.3, 0, 0)); wheel.parent = root
    wm = M("rad", (0.85, 0.55, 0.08), 0.6, 0.4)
    d_ = L.cyl(name + "_radd", 5.35, 0.8, loc=(0, 0, 0), rot=(0, pi / 2, 0), m=wm, verts=64); d_.parent = wheel
    for i in range(6):
        sp = L.box(name + f"_sp{i}", (0.8, 10.4, 1.0), loc=(0.6, 0, 0), m=STAHL_D, rot=(i * pi / 6, 0, 0)); sp.parent = wheel
    for i in range(40):
        a = i * 2.4; r = 0.8 + 4.4 * (i / 40)
        cu = L.cyl(name + f"_m{i}", 0.22, 0.5, loc=(1.15, r * math.cos(a), r * math.sin(a)), rot=(0, pi / 2, 0), m=STAHL, verts=10); cu.parent = wheel
    for j in range(6):
        g = L.box(name + f"_nl{j}", (15, 8.0, 7.0), loc=(-22 - 16 * j, 0, -0.5), m=M(f"nl{j}", (0.85, 0.55, 0.08) if j % 2 else (0.3, 0.3, 0.32), 0.4, 0.5)); g.parent = root
    return root, wheel

def s_tbm():
    v = BASEVAR
    if v == "profil":
        studio_dark()
        lay = [((0.4, 0.37, 0.32), 0, -60), ((0.3, 0.28, 0.25), -60, -120), ((0.52, 0.5, 0.45), -120, -200)]
        Lx = 950.0                               # Maßstab 1:10 in der Länge (9,5 km), Höhe 1:1 überhöht
        for i, (col, z0, z1) in enumerate(lay):
            o = L.box(f"sch{i}", (Lx, 60, z0 - z1), loc=(0, 0, (z0 + z1) / 2), m=tex_mat(f"schm{i}", col, 0.3, 0.9, 0.05, 0.3))
            for vv in o.data.vertices: vv.co.z += 160 * ((vv.co.x + Lx / 2) / Lx) * (1 if vv.co.z > 0 else 0)
        top = L.box("filder", (Lx * 0.45, 60, 6), loc=(Lx * 0.28, 0, 158), m=GRAS)
        pts = [(-Lx / 2 + 20, -31, -40 + 0.0), (-Lx / 4, -31, -10), (0, -31, 40), (Lx / 4, -31, 95), (Lx / 2 - 30, -31, 112)]
        tube("fildertunnel", pts, 4.5, GLOW, grow=(0.05, 0.85))
        c, tg = cam((0, -1300, 60), (0, 0, 40), 40); path(c, tg, [(-60, -1300, 60), (60, -1280, 70)], [(0, 0, 40), (20, 0, 45)])
        return
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.01, 0.012, 1)
    rock = tex_mat("felsw", (0.33, 0.31, 0.28), 0.3, 0.92, 0.1, 0.6)
    if v == "tbm":
        L.box("felsboden", (300, 300, 1), loc=(-60, 0, -6.0), m=rock)
        L.box("ortsbrust", (2, 40, 30), loc=(3.0, 0, 6), m=rock)
        root, wheel = tbm("suse", (0, 0, 0))
        def fn(f, u): K(wheel, f, rot=(u * DUR * 0.9, 0, 0))
        frames(fn)
        figur((4.5, -9, -5.5), h=1.8, m=M("figw", (0.9, 0.5, 0.1), 0, 0.6))
        for i, (loc, e) in enumerate((((30, -30, 12), 30000), ((-30, -25, 4), 15000), ((10, 25, 10), 12000))):
            ld = bpy.data.lights.new(f"tl{i}", "AREA"); ld.size = 14; ld.energy = e; ld.color = (1, .85, .65)
            o = L.link(bpy.data.objects.new(f"tl{i}", ld)); o.location = loc; c_ = o.constraints.new("TRACK_TO"); c_.target = root; c_.track_axis = "TRACK_NEGATIVE_Z"; c_.up_axis = "UP_Y"
        L.box("ortsbrust", (2, 40, 30), loc=(30, 0, 6), m=rock).hide_render = True
        bpy.data.objects["ortsbrust"].hide_render = True
        c, tg = cam((26, -24, 3), (-4, 0, 0), 28); path(c, tg, [(26, -24, 3), (20, -28, 1.5)], [(-4, 0, 0), (-8, 0, 0)])
    elif v == "wenden":
        L.box("boden", (200, 200, 1), loc=(0, 0, -6), m=rock)
        L.box("rueck", (200, 1, 60), loc=(0, 30, 20), m=rock)
        root, wheel = tbm("suse", (0, 0, 0)); parts = [o for o in root.children]
        for o in parts: o.matrix_parent_inverse.identity()
        def fn(f, u):
            sep = ease(seg(u, 0.05, 0.3)) - ease(seg(u, 0.7, 0.95)); rot = pi * ease(seg(u, 0.32, 0.68))
            K(root, f, rot=(0, 0, rot), loc=(-40, 0, 6 * sep))
        frames(fn)
        for i, o in enumerate(parts):
            b0 = o.location.copy()
            def fp(f, u, o=o, b0=b0, i=i):
                sep = ease(seg(u, 0.05, 0.3)) - ease(seg(u, 0.7, 0.95)); K(o, f, loc=(b0.x * (1 + 0.35 * sep), b0.y, b0.z + (i % 3 - 1) * 4 * sep))
            frames(fp)
        for i, (loc, e) in enumerate((((-40, -60, 30), 300000), ((40, -40, 20), 150000))):
            ld = bpy.data.lights.new(f"wl{i}", "AREA"); ld.size = 30; ld.energy = e * 0.08; ld.color = (1, .85, .65)
            o = L.link(bpy.data.objects.new(f"wl{i}", ld)); o.location = loc
            c_ = o.constraints.new("TRACK_TO"); c_.target = root; c_.track_axis = "TRACK_NEGATIVE_Z"; c_.up_axis = "UP_Y"
        c, tg = cam((-40, -48, 8), (-45, 0, 0), 28); path(c, tg, [(-55, -48, 8), (-25, -50, 7)], [(-45, 0, 0), (-40, 0, 0)])

# ---------- Kelch-Werkstatt ----------
def s_kelch():
    v = BASEVAR
    if v in ("letzter", "beton", "stahl", "schalung"):
        night = v == "letzter"
        if night: sky(-3, 240, 0.5, 0.0); sc.view_settings.exposure = -0.2
        else: studio_dark()
        H = 12.0
        L.box("grubenboden", (400, 400, 1), loc=(0, 0, -0.5), m=BETON)
        if night:
            for i, (x, y) in enumerate(((-64, 0), (64, 0), (-32, 38), (32, 38), (96, 38))):
                kelch(f"nb{i}", (x, y, 0), H=H)
            for i, (x, y) in enumerate(((-40, -60), (50, -55), (0, 70))):
                point(f"fl{i}", (x, y, 26), 90000, (1, .88, .7), 1.5)
        lv = []
        km = zmask_mat("frischbeton", (0.55, 0.54, 0.52), lv, 0.5)
        k = kelch("kelch", (0, 0, 0), H=H, m=km)
        # Schalung (Holz) außen um den Kelch: segmentierte Schale
        prof = kelch_profile(H)
        pieces = []
        for a in range(10):
            for zb in range(8):
                i0, i1 = zb * 5, zb * 5 + 5
                pp = [(r + 0.25, z) for r, z in prof[i0:i1 + 1]]
                bm = bmesh.new(); a0 = a * 2 * pi / 10; a1 = (a + 1) * 2 * pi / 10 - 0.02
                rows = []
                for (r, z) in pp:
                    rows.append([bm.verts.new((r * math.cos(a0 + (a1 - a0) * t / 6), r * math.sin(a0 + (a1 - a0) * t / 6), z)) for t in range(7)])
                for r0_, r1_ in zip(rows, rows[1:]):
                    for t in range(6): bm.faces.new((r0_[t], r0_[t + 1], r1_[t + 1], r1_[t]))
                me = bpy.data.meshes.new(f"sch{a}{zb}"); bm.to_mesh(me); bm.free()
                o = L.link(bpy.data.objects.new(f"sch{a}{zb}", me)); md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = 0.5; L.setmat(o, HOLZS)
                pieces.append((o, a0 + (a1 - a0) / 2, (pp[0][1] + pp[-1][1]) / 2))
        if v == "schalung":
            k.hide_render = True
            rng = random.Random(3)
            for i, (o, am, zm) in enumerate(pieces):
                d0 = Vector((math.cos(am), math.sin(am), 0.6)) * rng.uniform(18, 40); t0 = rng.uniform(0.05, 0.55)
                def fn(f, u, o=o, d0=d0, t0=t0):
                    s_ = 1 - ease(seg(u, t0, t0 + 0.35)); K(o, f, loc=tuple(d0 * s_), rot=(0, 0, 0.8 * s_))
                frames(fn)
        else:
            # vordere Schalungsteile weg (offen zur Kamera)
            for (o, am, zm) in pieces:
                if -2.3 < am - 2 * pi * (am > pi) < -0.8 or math.sin(am) < -0.2: o.hide_render = True
        if v == "stahl":
            k.hide_render = True
            gm = glowmat("bewehrung", (1.0, 0.42, 0.1), 0.95, 2.2)
            for i in range(48):
                a = i * 2 * pi / 48
                pts = [((r - 0.15) * math.cos(a), (r - 0.15) * math.sin(a), z) for r, z in prof[::3]]
                tube(f"mer{i}", pts, 0.09, gm, grow=(0.05 + 0.004 * i, 0.45 + 0.004 * i))
            for j in range(14):
                r, z = prof[min(40, 3 * j)]; pts = [((r - 0.1) * math.cos(t * 2 * pi / 48), (r - 0.1) * math.sin(t * 2 * pi / 48), z) for t in range(49)]
                tube(f"ring{j}", pts, 0.08, gm, grow=(0.45 + 0.03 * j, 0.6 + 0.03 * j))
            c, tg = cam((-34, -40, 6), (0, 0, 5), 26); path(c, tg, [(-34, -40, 6), (-20, -46, 10)], [(0, 0, 5), (0, 0, 6)])
        if v in ("beton", "letzter"):
            sock = lv[0]
            def fn(f, u):
                lvl = -0.2 + (H + 0.8) * (0.35 * ease(seg(u, 0.05, 0.3)) + 0.4 * ease(seg(u, 0.38, 0.68)) + 0.25 * ease(seg(u, 0.76, 0.98)))
                if v == "letzter": lvl = 3 + (H - 2.5) * ease(seg(u, 0.0, 1.0))
                KV(sock, f, lvl)
            frames(fn)
            # Betonpumpe: Lkw + Mast in Segmenten
            pr = L.empty("pumpe", (-30, -26, 0)); L.box("lkw", (14, 3, 3.5), loc=(0, 0, 1.75), m=WEISS).parent = pr
            arm0 = L.empty("m0", (3, 0, 3.6)); arm0.parent = pr
            seg1 = L.box("s1", (16, 0.9, 0.9), loc=(8, 0, 0), m=GELB); seg1.parent = arm0
            arm1 = L.empty("m1", (16, 0, 0)); arm1.parent = arm0
            seg2 = L.box("s2", (16, 0.8, 0.8), loc=(8, 0, 0), m=GELB); seg2.parent = arm1
            arm2 = L.empty("m2", (16, 0, 0)); arm2.parent = arm1
            seg3 = L.box("s3", (12, 0.7, 0.7), loc=(6, 0, 0), m=GELB); seg3.parent = arm2
            hose = L.cyl("schlauch", 0.3, 6, loc=(12, 0, -3), m=GUMMI, verts=8); hose.parent = arm2
            pr.rotation_euler = (0, 0, math.radians(40))
            def fp(f, u):
                K(arm0, f, rot=(0, -math.radians(52 + 3 * math.sin(u * 5)), 0)); K(arm1, f, rot=(0, math.radians(58), 0)); K(arm2, f, rot=(0, math.radians(70 + 4 * math.sin(u * 4)), 0))
            frames(fp)
            if v == "letzter":
                for i, x in enumerate((-55, -70)):
                    mr = L.empty(f"misch{i}", (x, -40 - 8 * i, 0)); L.box(f"mk{i}", (10, 2.8, 3.2), loc=(0, 0, 1.6), m=WEISS).parent = mr
                    dr = L.cyl(f"md{i}", 1.6, 6, loc=(-1, 0, 3.8), rot=(0, pi / 2 - 0.25, 0), m=M("trommel", (0.8, 0.35, 0.05), 0.3, 0.4)); dr.parent = mr
                c, tg = cam((-30, -42, 15), (2, 0, 6), 26); path(c, tg, [(-30, -42, 15), (-16, -48, 11)], [(2, 0, 6), (4, 0, 7)])
            else:
                c, tg = cam((-30, -48, 9), (0, 0, 6), 26); path(c, tg, [(-30, -48, 9), (-16, -52, 12)], [(0, 0, 6), (0, 0, 7)])
        if v == "schalung":
            c, tg = cam((-46, -58, 22), (0, 0, 6), 28); path(c, tg, [(-46, -58, 22), (-20, -66, 18)], [(0, 0, 6), (0, 0, 6)])
        if not night:
            sc.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
        return
    studio_dark()
    if v == "seife":
        ring = L.lathe("ring", [(9.8, 11.8), (10.2, 11.8), (10.2, 12.2), (9.8, 12.2), (9.8, 11.8)], 96, STAHL)
        L.cyl("stab", 0.5, 1.0, loc=(0, 0, 0.5), m=STAHL)
        fm = bpy.data.materials.new("seifenhaut"); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.02; b.inputs["Transmission Weight"].default_value = 0.95; b.inputs["Base Color"].default_value = (0.9, 0.95, 1, 1)
        try:
            b.inputs["Thin Film Thickness"].default_value = 450; b.inputs["Thin Film IOR"].default_value = 1.33
        except Exception: pass
        b.inputs["Alpha"].default_value = 0.6
        prof = [(0.5 + 9.5 * (i / 30) ** 2.4, 12 * (i / 30) ** 0.85) for i in range(31)]
        film = L.lathe("film", prof, 96, fm)
        for p in film.data.polygons: p.use_smooth = True
        def fn(f, u): K(film, f, s=(1, 1, max(0.002, ease(seg(u, 0.1, 0.6)))), rot=(0, 0, u * 0.6)); KV(b.inputs["Alpha"], f, 0.2 + 0.5 * ease(seg(u, 0.1, 0.5)))
        frames(fn)
        ld = bpy.data.lights.new("bunt", "AREA"); ld.size = 40; ld.energy = 120000; ld.color = (0.8, 0.85, 1); o = L.link(bpy.data.objects.new("bunt", ld)); o.location = (0, 40, 20); o.rotation_euler = (math.radians(-60), 0, 0)
        c, tg = cam((-22, -34, 12), (0, 0, 6), 32); path(c, tg, [(-22, -34, 12), (-8, -40, 9)], [(0, 0, 6), (0, 0, 6)])
    elif v == "form":
        k = kelch("kelch", (0, 0, 0), H=12)
        def fn(f, u): K(k, f, rot=(0, 0, u * 0.9))
        frames(fn)
        c, tg = cam((-30, -44, 4), (0, 0, 7), 30); path(c, tg, [(-30, -44, 4), (-22, -48, 7)], [(0, 0, 7), (0, 0, 7.5)])
    elif v == "schnitt":                           # Schnitt durch zwei Kelche + Schale, Figur
        for s in (-1, 1):
            k = kelch(f"k{s}", (s * 17.5, 0, 0), H=11.5)
            cut = L.box(f"kc{s}", (60, 40, 40), loc=(0, -20, 6)); L.boolean(k, cut)
        sl = L.box("schale", (24, 20, 0.4), loc=(0, 10, 11.7), m=WEISSBETON)
        m_ = glowmat("dickeg", ORANGE, 0.95, 5.0); mk = L.box("dicke", (2.0, 0.3, 0.4), loc=(0, -0.2, 11.7), m=m_)
        figur((2, -1, 0), h=1.8, m=M("figs", (0.9, 0.5, 0.1), 0, 0.6))
        L.box("boden", (80, 60, 0.4), loc=(0, 0, -0.2), m=BETON)
        def fn(f, u): K(mk, f, s=(max(0.01, ease(seg(u, 0.2, 0.5))), 1, 1))
        frames(fn)
        c, tg = cam((0, -40, 6), (0, 0, 7), 30); path(c, tg, [(-4, -42, 5), (4, -40, 7)], [(0, 0, 7), (0, 0, 8)])
    elif v == "fraese":
        blk = L.box("holzblock", (8, 4, 3), loc=(0, 0, 1.5), m=HOLZS)
        base = L.cyl("rb", 1.2, 1.0, loc=(0, -6, 0.5), m=GELB)
        a0 = L.empty("j0", (0, -6, 1.0)); a1 = L.empty("j1", (0, 0, 3.2)); a1.parent = a0; a2 = L.empty("j2", (0, 4.0, 0)); a2.parent = a1
        L.box("arm1", (0.9, 0.9, 3.2), loc=(0, 0, 1.6), m=GELB).parent = a0
        L.box("arm2", (0.8, 4.0, 0.8), loc=(0, 2.0, 0), m=GELB).parent = a1
        sp_ = L.cyl("spindel", 0.35, 1.6, loc=(0, 0, -0.8), m=STAHL); sp_.parent = a2
        def fn(f, u):
            K(a0, f, rot=(0, 0, 0.6 * math.sin(u * 6))); K(a1, f, rot=(-0.4 + 0.15 * math.sin(u * 9), 0, 0))
        frames(fn)
        chips = []
        for i in range(40):
            o = L.box(f"span{i}", (0.08, 0.08, 0.02), loc=(0, 0, 3), m=M("spanm", (0.8, 0.6, 0.35), 0, 0.7)); ph = random.random()
            def fc(f, u, o=o, ph=ph, i=i):
                q = (u * 6 + ph) % 1; K(o, f, loc=(math.cos(i) * 3 * q, -2 + math.sin(i) * 3 * q, 3.1 + 2 * q - 4 * q * q))
            frames(fc)
        ld = bpy.data.lights.new("wk", "AREA"); ld.size = 12; ld.energy = 30000; o = L.link(bpy.data.objects.new("wk", ld)); o.location = (-6, -12, 12); o.rotation_euler = (0.7, 0, -0.4)
        c, tg = cam((-12, -16, 7), (0, -2, 2.5), 30); path(c, tg, [(-12, -16, 7), (-8, -18, 6)], [(0, -2, 2.5), (0, -2, 2.5)])
    elif v == "boden":
        k = kelch("kelch", (0, 0, 0), H=12)
        cols = [(0.16, 0.12, 0.08), (0.22, 0.2, 0.17), (0.12, 0.11, 0.1)]
        mats = []
        for i, col in enumerate(cols):
            m_ = M(f"bl{i}", col, 0, 0.9, emit=(1, .4, .1), estr=0.0); mats.append(m_)
            L.box(f"bs{i}", (90, 60, 8), loc=(0, 0, -4 - 8 * i), m=m_)
        def fn(f, u):
            for i, m_ in enumerate(mats): KV(estr(m_), f, 0.25 * (0.5 + 0.5 * math.sin(u * 8 + i * 1.7)))
        frames(fn)
        c, tg = cam((-20, -85, 8), (0, 0, -4), 26); path(c, tg, [(-24, -85, 8), (-10, -88, 6)], [(0, 0, -4), (0, 0, -4)])

# ---------- Digitaler Knoten ----------
def s_digital():
    v = BASEVAR
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.01, 0.012, 1)
    tun = tunnel_ring("tunnel", (0, 0, 2.5), R=5.6, t=1.0, L_=600, axis="X", m=tex_mat("tunbet", (0.12, 0.115, 0.11), 0.25, 0.8, 0.1, 0.3))
    L.box("bett", (600, 6, 0.4), loc=(0, 0, -2.9), m=SCHOTTER)
    for s in (-0.72, 0.72): L.box(f"sr{s}", (600, 0.12, 0.16), loc=(0, s, -2.62), m=SCHIENE)
    for i in range(30):
        ld = bpy.data.lights.new(f"tl{i}", "POINT"); ld.energy = 500; ld.color = (1, .85, .65); o = L.link(bpy.data.objects.new(f"tl{i}", ld)); o.location = (-290 + 20 * i, 4.2, 4.5)
    tr = train("zug", 4); tr.location = (0, 0, -2.7)
    if v == "signale":
        reds = []
        for i in range(6):
            x = -25 + 22 * i; L.cyl(f"mast{i}", 0.15, 4, loc=(x, 3.4, -0.8), m=STAHL_D, verts=8)
            L.box(f"sk{i}", (0.5, 0.8, 1.8), loc=(x, 3.4, 1.6), m=STAHL_D)
            gm = M(f"sig{i}", (0.1, 1, 0.2) if i % 2 else (1, 0.1, 0.05), 0, 0.3, emit=(0.1, 1, 0.2) if i % 2 else (1, 0.1, 0.05), estr=30)
            L.cyl(f"lamp{i}", 0.25, 0.1, loc=(x - 0.27, 3.4, 1.9), rot=(0, pi / 2, 0), m=gm, verts=12); reds.append((gm, i))
        def fn(f, u):
            for gm, i in reds: KV(estr(gm), f, 30 * (1 - ease(seg(u, 0.15 + 0.1 * i, 0.22 + 0.1 * i))))
        frames(fn); tr.location = (-80, 0, -2.7)
        c, tg = cam((-50, -4.2, 0.5), (60, -2, 0.5), 22); path(c, tg, [(-50, -4.2, 0.5), (-30, -4.0, 0.8)], [(60, -2, 0.5), (90, -2, 0.5)])
    elif v in ("funk", "stopp"):
        bm_ = M("funk", (0.3, 0.6, 1), 0, 0.3, emit=(0.3, 0.65, 1.0), estr=6.0, alpha=0.6)
        rings = []
        for j in range(8):
            o = L.lathe(f"welle{j}", [(2.6, -0.12), (2.85, -0.12), (2.85, 0.12), (2.6, 0.12), (2.6, -0.12)], 48, bm_); o.rotation_euler = (0, pi / 2, 0); rings.append(o)
        def fn(f, u):
            xt = (40 * u) if v == "funk" else 30 * min(1, ease(u / 0.6))
            K(tr, f, loc=(xt, 0, -2.7))
            for j, o in enumerate(rings):
                q = ((u * 3 + j / 8) % 1.0)
                if v == "stopp" and u > 0.55: q = min(q, 0.2)
                K(o, f, loc=(xt + 42 - 40 * q, 0, 0.3), s=max(0.05, 1 - 0.6 * q))
            if v == "stopp": KV(alpha(bm_), f, 0.6 * (1 - ease(seg(u, 0.5, 0.75))))
        frames(fn)
        if v == "stopp":
            red = point("rot", (40, 0, 3), 0, (1, .05, .02), 2)
            def fr(f, u): red.data.energy = 30000 * ease(seg(u, 0.55, 0.75)) * (0.6 + 0.4 * math.sin(u * 30)); red.data.keyframe_insert("energy", frame=f)
            frames(fr)
            c, tg = cam((60, -4.5, 1.5), (20, 0, 0), 26); path(c, tg, [(60, -4.5, 1.5), (56, -4.8, 1.2)], [(20, 0, 0), (25, 0, 0)])
        else:
            c, tg = cam((75, -4.4, 2.2), (15, 0, 0.0), 24); path(c, tg, [(75, -4.4, 2.2), (72, -4.6, 1.8)], [(15, 0, 0.0), (30, 0, 0.0)])

def s_bg():
    if VAR == "dunkel": sky(0.5, 240, 0.45, 2.4); sc.view_settings.exposure = 0.2
    else: sky(14, 140, 0.35, 3.2)
    kessel_ground(); old_station(); city()
    cam((-900, -1000, 420), (0, 300, 0), 30)

def s_thumb():
    if VAR == "a":   # Innen: Kelche + Licht
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.45, 0.6, 1)
        hall(roof=True, kelche=True); hall_lights(); shafts(kelch_xy(), 0.07)
        x, y = kelch_xy()[9]; cam((x - 30, y - 22, floor_z(x) + 1.5), (x, y, roof_z(x) - 1), 18)
    elif VAR == "b":  # Nacht: letzter Kelch mit Pumpe
        sky(-3, 240, 0.5, 0.0); sc.view_settings.exposure = -0.2
        L.box("grubenboden", (400, 400, 1), loc=(0, 0, -0.5), m=BETON)
        for i, (x, y) in enumerate(((0, 0), (-64, 0), (64, 0), (-32, 38), (32, 38))): kelch(f"nb{i}", (x, y, 0), H=12)
        for i, (x, y) in enumerate(((-40, -60), (50, -55))): point(f"fl{i}", (x, y, 26), 70000, (1, .88, .7), 1.5)
        cam((-40, -48, 4), (0, 0, 9), 20)
    else:            # Park mit leuchtenden Lichtaugen in der Dämmerung
        sky(1.0, 235, 0.45, 2.6); hall(roof=True, kelche=False, eyes_light=False, walls=False, platforms=False)
        L.box("park", (900, 600, 1.0), loc=(0, 0, 10.6), m=GRAS)
        for i in range(28):
            o = bpy.data.objects[f"auge{i}"]; o.data.materials[0] = M(f"ag{i}", (1, .9, .7), 0, 0.1, emit=(1, .8, .5), estr=4.0, alpha=0.8); o.location.z = 10.9
        cam((-300, -170, 60), (-100, 0, 10), 26)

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
if not STILL: sc.cycles.samples = int(os.environ.get("MW_SAMPLES", "4"))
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
