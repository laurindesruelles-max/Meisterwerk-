"""Meisterwerk 010 – Drei-Schluchten-Damm: alle 3D-Szenen. Aufruf: python3 scenes.py <szene> <variante> <outdir> <frames> [still] [testframe]
Maßstab: 1 Blender-Einheit = 1 m, z = Meter über dem Meer. Fluss fließt in +X, Mauerachse entlang Y bei x = 0 … 115.
Sohle 4 m, Krone 185 m, Stauziel 175 m, Unterwasser 64 m (Schema nach recherche.md)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
import lib3d as L
SCN, VAR, OUT, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
STILL = len(sys.argv) > 5 and sys.argv[5] == "still"
sc = L.reset()
pi = math.pi
random.seed(10)
RFPS = 6.0
DUR = max(N - 2, 1) / RFPS
ALT = VAR.endswith("2"); BASEVAR = VAR[:-1] if ALT else VAR

# ---------- Materialien ----------
ORANGE = (1.0, 0.16, 0.01)
def M(name, col, metal=0.0, rough=0.5, **kw): return L.mat(name, col, metal, rough, **kw)
def tex_mat(name, col, var=0.25, rough=0.85, scale=0.15, bump=0.25, metal=0.0):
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
BETON = tex_mat("beton", (0.40, 0.395, 0.375), 0.16, 0.8, 0.02, 0.08)
BETON_D = tex_mat("beton_d", (0.25, 0.25, 0.24), 0.15, 0.85, 0.05, 0.1)
FELS = tex_mat("fels", (0.20, 0.19, 0.18), 0.35, 0.9, 0.05, 0.6)
ERDE = tex_mat("erde", (0.17, 0.12, 0.08), 0.35, 0.95, 0.03, 0.5)
SCHLAMM = tex_mat("schlamm", (0.12, 0.10, 0.07), 0.3, 0.6, 0.02, 0.4)
STAHL = M("stahl", (0.55, 0.56, 0.6), 1.0, 0.3)
STAHL_D = M("stahl_d", (0.14, 0.14, 0.15), 0.9, 0.4)
GELB = M("gelb", (0.95, 0.62, 0.04), 0.2, 0.4)
ROT = M("rot", (0.55, 0.06, 0.04), 0.1, 0.45)
WEISS = M("weiss", (0.85, 0.86, 0.87), 0, 0.45)
DUNKEL = M("dunkel", (0.015, 0.015, 0.017), 0, 0.7)
FIGUR = M("figur", (0.55, 0.55, 0.57), 0, 0.6)
GLOW = M("glow", (1, 0.4, 0.1), 0, 0.4, emit=ORANGE, estr=6.0)
GLOW_B = M("glow_b", (0.3, 0.6, 1), 0, 0.4, emit=(0.3, 0.6, 1.0), estr=4.0)
LAMPE = M("lampe", (1, 1, 1), 0, 0.3, emit=(1.0, 0.75, 0.45), estr=40.0)
FENSTER = M("fenster", (0.3, 0.25, 0.2), 0, 0.4, emit=(1.0, 0.72, 0.4), estr=3.0)
SCHAUM = M("schaum", (0.85, 0.88, 0.9), 0, 0.6, emit=(0.8, 0.85, 0.9), estr=0.35)
def ghostmat(name, col=(1.0, 0.45, 0.15), a=0.22, e=0.7): return M(name, col, 0, 0.3, emit=col, estr=e, alpha=a)
def alpha(m): return m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
def estr(m): return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def ecol(m): return m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
def bcol(m): return m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]

def water_mat(name="wasser", col=(0.03, 0.045, 0.035), ripple=0.35, flow=0.0, scale=1.0, foam=0.0):
    """Jangtse-Wasser: trüb grün-braun, spiegelnd, Kräuselung in Weltkoordinaten; flow = Meter, um die das Muster über den Shot in +X wandert."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.08; b.inputs["IOR"].default_value = 1.33
    b.inputs["Specular IOR Level"].default_value = 0.6
    geo = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (0.6, 1.0, 1.0)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.02 * scale; n1.inputs["Detail"].default_value = 4
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 0.25 * scale; n2.inputs["Detail"].default_value = 3
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], n2.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(n1.outputs["Fac"], ad.inputs[0])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 0.35; nt.links.new(n2.outputs["Fac"], mu.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = ripple; bp.inputs["Distance"].default_value = 1.5
    nt.links.new(ad.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if foam:
        n3 = nt.nodes.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = 0.06; n3.inputs["Detail"].default_value = 6
        nt.links.new(mp.outputs["Vector"], n3.inputs["Vector"])
        n3.inputs["Scale"].default_value = 0.35
        rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.68 - 0.06 * foam; rr.inputs["From Max"].default_value = 0.78 - 0.06 * foam
        nt.links.new(n3.outputs["Fac"], rr.inputs["Value"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (*col, 1); mx.inputs["B"].default_value = (0.32, 0.30, 0.26, 1)
        nt.links.new(rr.outputs["Result"], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
        rg = nt.nodes.new("ShaderNodeMapRange"); rg.inputs["To Min"].default_value = 0.08; rg.inputs["To Max"].default_value = 0.7
        nt.links.new(rr.outputs["Result"], rg.inputs["Value"]); nt.links.new(rg.outputs["Result"], b.inputs["Roughness"])
    if flow:
        sock = mp.inputs["Location"]
        def fn(f, u): sock.default_value = (-flow * u, 0, 0); sock.keyframe_insert("default_value", frame=f)
        frames(fn)
    return m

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
    c, tg = L.camera(loc, tgt, lens); c.data.clip_end = 80000; c.data.clip_start = 0.5
    if dof: c.data.dof.use_dof = True; c.data.dof.focus_object = tg; c.data.dof.aperture_fstop = dof
    return c, tg
def path(c, tg, P, T=None, mirror_y=False):
    """Kamera über Stützpunkte P (und Ziele T), weich interpoliert. Variante *2: an der X-Achse gespiegelt (y -> -y)."""
    if ALT or mirror_y:
        P = [(p[0], -p[1], p[2]) for p in P]; T = [(p[0], -p[1], p[2]) for p in T] if T else T
    def at(pts, u):
        n = len(pts) - 1
        if n == 1: return lerpv(pts[0], pts[1], ease(u))
        x = min(u * n, n - 1e-6); i = int(x); return lerpv(pts[i], pts[i + 1], ease(x - i) if n < 3 else (x - i))
    def fn(f, u):
        K(c, f, loc=at(P, u))
        if T: K(tg, f, loc=at(T, u))
    frames(fn)
def figur(loc, h=1.75, m=FIGUR):
    s = h / 1.75; x, y, z = loc; obs = []
    obs.append(L.cyl("bein1", 0.07 * s, 0.85 * s, loc=(x - 0.1 * s, y, z + 0.425 * s), m=m, verts=10))
    obs.append(L.cyl("bein2", 0.07 * s, 0.85 * s, loc=(x + 0.1 * s, y, z + 0.425 * s), m=m, verts=10))
    obs.append(L.cyl("rumpf", 0.18 * s, 0.65 * s, loc=(x, y, z + 1.17 * s), m=m, verts=14))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12 * s, location=(x, y, z + 1.62 * s), segments=14, ring_count=7); o = bpy.context.active_object; L.setmat(o, m); obs.append(o)
    return obs
def arrow(name, loc, d, length=8.0, r=0.6, m=GLOW):
    root = L.empty(name, loc); dv = Vector(d).normalized()
    sh = L.cyl(name + "_s", r * 0.45, length * 0.7, loc=(0, 0, length * 0.35), m=m, verts=12); sh.parent = root
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0, depth=length * 0.3, location=(0, 0, length * 0.85), vertices=16)
    co = bpy.context.active_object; L.setmat(co, m); co.parent = root
    root.rotation_mode = "QUATERNION"; root.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dv)
    return root
def prism(name, prof, y0, y1, m=None):
    """Profil [(x, z), …] (geschlossen, gegen den Uhrzeigersinn) entlang Y von y0 bis y1 extrudiert."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in prof]; b = [bm.verts.new((x, y1, z)) for x, z in prof]
    bm.faces.new(list(reversed(a))); bm.faces.new(b)
    n = len(prof)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = L.link(bpy.data.objects.new(name, me))
    if m: L.setmat(ob, m)
    return ob

# ---------- Himmel ----------
SKY = {}
def sky(elev=4.0, rot=230.0, strength=0.35, sun=3.0):
    w = sc.world; nt = w.node_tree; bg = nt.nodes["Background"]
    sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = "MULTIPLE_SCATTERING"
    sk.sun_elevation = math.radians(elev); sk.sun_rotation = math.radians(rot); sk.sun_disc = True
    try: sk.altitude = 200.0
    except Exception: pass
    nt.links.new(sk.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = sun; ld.angle = math.radians(0.8)
    if elev < 12: ld.color = (1.0, 0.55 + 0.03 * max(elev, 0), 0.3 + 0.04 * max(elev, 0))
    so = L.link(bpy.data.objects.new("sun", ld)); so.rotation_euler = (pi / 2 - math.radians(max(elev, 1)), 0, math.radians(rot) + pi / 2)
    SKY.update(node=sk, bg=bg, sun=so, ld=ld)
    sc.view_settings.exposure = -2.4 if elev > 15 else -1.8 if elev > 6 else -0.8 if elev > 2 else 0.0
    return sk
def mist(dist=2500, col=(0.55, 0.6, 0.68), dens=0.0):
    """Dunst über Volumen-Würfel wäre teuer: nur Mist-Pass-artiger Farbverlauf per Welt-Volumen ist aus. Platzhalter."""
    return None
def studio_sun(energy=2.2, rot=(0.95, 0.0, -0.7), col=(1.0, 0.95, 0.88)):
    ld = bpy.data.lights.new("ssun", "SUN"); ld.energy = energy; ld.color = col; ld.angle = math.radians(3)
    o = L.link(bpy.data.objects.new("ssun", ld)); o.rotation_euler = rot; return o
def studio(dark=True, floor=True, col=(0.03, 0.03, 0.035)):
    w = sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (*col, 1); w.inputs[1].default_value = 1.0
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); fl = bpy.context.active_object; fl.scale = (4000, 4000, 1)
        L.setmat(fl, tex_mat("studioboden", (0.06, 0.06, 0.065), 0.15, 0.45, 0.05, 0.05))
    sc.view_settings.exposure = 0.0

# ---------- Gelände ----------
LOCK_Y = 1500.0; LIFT_Y = 1300.0
def centre(x): return 120.0 * np.sin(x / 2200.0) * np.clip((np.abs(x) - 2000) / 2000, 0, 1)
def terrain_z(x, y, kind="tal", cuts=True):
    x = np.asarray(x, float); y = np.asarray(y, float)
    d = np.abs(y - centre(x))
    n1 = np.sin(x / 310 + y / 170) * np.sin(y / 260 - x / 900) + 0.5 * np.sin(x / 97 + 1.3) * np.sin(y / 83)
    if kind == "schlucht":
        w = 170.0
        z = np.where(d < w, 4 + 70 * (d / w) ** 3, 74 + 2.2 * (d - w) - 0.0009 * (d - w) ** 2)
        z = np.where(d > w, z + 25 * n1 * np.clip((d - w) / 60, 0, 1), z)
        return np.minimum(z, 900 + 60 * n1)
    w = 680.0
    z = np.where(d < w, 4 + 70 * (d / w) ** 3, 0)
    e = d - w
    up = np.where(e < 500, 74 + 0.22 * e, 184 + 0.55 * (e - 500))
    z = np.where(d >= w, up + 22 * n1 * np.clip(e / 200, 0, 1) + 60 * np.clip((e - 900) / 1500, 0, 1) * n1, z)
    z = np.minimum(z, 750 + 80 * n1)
    # Insel Zhongbaodao im Strom (südlicher Teil)
    isl = np.clip(1 - ((x / 1050) ** 2 + ((y + 340) / 85) ** 2), 0, 1)
    z = np.maximum(z, np.where(isl > 0, 40 + 42 * np.sqrt(isl), z))
    if not cuts: return z
    # Schleusentrasse und Hebewerk (links = Nordufer, y > 0)
    cut = (np.abs(y - LOCK_Y) < 95) & (np.abs(x) < 1150)
    z = np.where(cut, np.minimum(z, 40.0), z)
    wall = (np.abs(y - LOCK_Y) >= 95) & (np.abs(y - LOCK_Y) < 140) & (np.abs(x) < 1150)
    z = np.where(wall, np.minimum(z, 40 + (np.abs(y - LOCK_Y) - 95) * 4.0), z)
    cut2 = (np.abs(y - LIFT_Y) < 70) & (x > -400) & (x < 500)
    z = np.where(cut2, np.minimum(z, 40.0), z)
    return z

def terrain_mat():
    m = bpy.data.materials.new("gelaende"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.01; nz.inputs["Detail"].default_value = 6
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 0.08; nz2.inputs["Detail"].default_value = 8
    nt.links.new(geo.outputs["Position"], nz2.inputs["Vector"])
    # Steilheit: Normal.z
    spn = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], spn.inputs[0])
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
    wald = mix(nz2.outputs["Fac"], (0.020, 0.040, 0.018), (0.045, 0.07, 0.03))
    fels = mix(nz.outputs["Fac"], (0.11, 0.10, 0.09), (0.19, 0.17, 0.15))
    ufer = mix(nz2.outputs["Fac"], (0.16, 0.13, 0.09), (0.22, 0.19, 0.14))
    c1 = mix(mr(spn.outputs["Z"], 0.62, 0.8), fels, wald)            # steil = Fels
    c2 = mix(mr(sp.outputs["Z"], 70.0, 90.0), ufer, c1)              # unten = Ufer/Schlamm
    nt.links.new(c2, b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; nt.links.new(nz2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def terrain(kind="tal", x0=-9000, x1=9000, y0=-6500, y1=6500, res=25.0, cuts=True):
    nx = int((x1 - x0) / res); ny = int((y1 - y0) / res)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx, y_subdivisions=ny, size=1, location=(0, 0, 0)); g = bpy.context.active_object; g.name = "gelaende"
    me = g.data; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    co[:, 0] = x0 + (co[:, 0] + 0.5) * (x1 - x0); co[:, 1] = y0 + (co[:, 1] + 0.5) * (y1 - y0)
    co[:, 2] = terrain_z(co[:, 0], co[:, 1], kind, cuts)
    me.vertices.foreach_set("co", co.ravel()); me.update()
    for p in me.polygons: p.use_smooth = True
    L.setmat(g, terrain_mat()); return g

def wplane(name, x0, x1, y0, y1, z, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, z)); o = bpy.context.active_object; o.name = name
    o.scale = (x1 - x0, y1 - y0, 1); L.setmat(o, m); return o

# ---------- Damm ----------
CREST = 185.0; RES = 175.0; TAIL = 64.0
def dam_base(y): return float(terrain_z(np.array([60.0]), np.array([y]), "tal", False)[0])
def dam_profile(h_top=CREST, base=4.0):
    return [(0, base), (115, base), (30, 160 if h_top >= 160 else h_top), (30, h_top), (0, h_top)]
DAM_COLS = []
def dam(grow=None, colw=40.0, spill=True, lights=False, power=True, outlets="none"):
    """Mauer aus Säulenblöcken (Fugen dazwischen). grow(i, y) -> Funktion u -> Anteil 0..1 (Zeitraffer)."""
    DAM_COLS.clear()
    ys = np.arange(-1180, 1180, colw)
    for i, y in enumerate(ys):
        yc = y + colw / 2
        zb = min(dam_base(y), dam_base(y + colw)) - 2
        if zb > CREST - 2: continue
        prof = [(px, pz - zb) for px, pz in dam_profile(CREST, zb)]
        ob = prism(f"col{i}", prof, y + 0.4, y + colw - 0.4, BETON); ob.location = (0, 0, zb)
        DAM_COLS.append((ob, yc, zb))
    if spill:
        # Pfeiler und Tore der Hochwasserentlastung auf der Krone (|y| < 240)
        for k, y in enumerate(np.arange(-240, 241, 21)):
            L.box(f"pf{k}", (34, 5, 14), loc=(16, y, CREST + 7), m=BETON)
        L.box("brucke", (8, 500, 3), loc=(10, 0, CREST + 14.5), m=BETON_D)
        for k, y in enumerate(np.arange(-230, 231, 21)):
            L.box(f"ga{k}", (2.2, 14, 9), loc=(62, y, 118), rot=(0, -math.atan(85 / 156), 0), m=DUNKEL)
            L.box(f"gb{k}", (2.2, 8, 7), loc=(88, y + 8, 70), rot=(0, -math.atan(85 / 156), 0), m=DUNKEL)
    if power:
        for side, (ya, yb, n) in (("l", (290, 990, 14)), ("r", (-990, -330, 12))):
            L.box(f"kw_{side}", (75, yb - ya, 70), loc=(155, (ya + yb) / 2, 4 + 35), m=BETON_D)
            L.box(f"kwd_{side}", (78, yb - ya + 4, 4), loc=(155, (ya + yb) / 2, 76), m=M("kwdach", (0.06, 0.18, 0.22), 0.3, 0.5))
            for k in range(n):
                y = ya + (k + 0.5) * (yb - ya) / n
                L.cyl(f"ps{side}{k}", 6.2, 100, loc=(72, y, 105), rot=(0, math.atan(85 / 156) + 0.02, 0), m=BETON_D, verts=20)
    if lights:
        for k, y in enumerate(np.arange(-1150, 1150, 46)):
            if dam_base(y) > CREST: continue
            o = L.cyl(f"lp{k}", 0.9, 0.6, loc=(28, y, CREST + 6), m=LAMPE, verts=8)
        for k in range(14):
            L.point(f"lpl{k}", (60, -1000 + k * 155, CREST + 20), 1.6e6, (1.0, 0.7, 0.4), 5)
    return DAM_COLS

def grow_cols(fn_u):
    """fn_u(i, yc) -> Funktion(u) -> Anteil; Säulen wachsen über scale.z."""
    for i, (ob, yc, zb) in enumerate(DAM_COLS):
        g = fn_u(i, yc)
        def f_(f, u, ob=ob, g=g): K(ob, f, s=(1, 1, max(0.002, g(u))))
        frames(f_)

def ship_lock(levels=True):
    """Doppelte fünfstufige Schleuse am Nordufer (Schema): x −700 … 700, Spuren bei y = 1465/1535."""
    lv = [RES - k * (RES - TAIL) / 5 for k in range(6)]
    wm = water_mat("schleusenwasser", ripple=0.15)
    for lane in (LOCK_Y - 35, LOCK_Y + 35):
        for k in range(5):
            x0 = -700 + k * 280; z = lv[k + 1] if k < 5 else TAIL
            wl = (lv[k] + lv[k + 1]) / 2 if False else lv[k + 1] + 4
            L.box(f"kf{lane}{k}", (280, 34, 3), loc=(x0 + 140, lane, wl - 12), m=BETON_D)
            wplane(f"kw{lane}{k}", x0 + 2, x0 + 278, lane - 17, lane + 17, wl, wm)
            L.box(f"tor{lane}{k}", (6, 36, 44), loc=(x0, lane, wl + 4), m=STAHL_D)
    for s in (-1, 0, 1):
        y = LOCK_Y + s * 70 if s else LOCK_Y
        for k in range(6):
            x0 = -760 + k * 280 if k < 5 else 640
            L.box(f"sw{s}{k}", (300, 6 if s == 0 else 12, CREST - 30), loc=(x0 + 140 if k < 5 else 760, y, 30 + (CREST - 30) / 2 - 20), m=BETON)
    L.box("trassenboden", (2300, 190, 4), loc=(0, LOCK_Y, 40), m=FELS)
    L.box("hebeboden", (900, 140, 4), loc=(50, LIFT_Y, 40), m=FELS)
    wplane("vorhafen_o", -1100, -700, LOCK_Y - 90, LOCK_Y + 90, RES, water_mat("vo", ripple=0.2))
    wplane("vorhafen_u", 700, 1150, LOCK_Y - 90, LOCK_Y + 90, TAIL, water_mat("vu", ripple=0.2))

def ship(name, loc, L_=90.0, Bw=12.0, col=(0.45, 0.07, 0.05)):
    root = L.empty(name, loc)
    hull = L.box(name + "_h", (L_, Bw, 4.5), loc=(0, 0, 1.0), m=M(name + "hm", col, 0.2, 0.5)); hull.parent = root
    bow = L.cyl(name + "_b", Bw / 2, 4.5, loc=(L_ / 2, 0, 1.0), m=M(name + "hm2", col, 0.2, 0.5), verts=16); bow.parent = root
    deck = L.box(name + "_d", (L_ * 0.7, Bw * 0.8, 1.2), loc=(-L_ * 0.05, 0, 3.6), m=STAHL_D); deck.parent = root
    for k in range(4):
        c = L.box(name + f"_c{k}", (L_ * 0.13, Bw * 0.75, 2.6), loc=(-L_ * 0.3 + k * L_ * 0.15, 0, 5.4), m=M(name + f"cm{k}", [(0.1, 0.25, 0.45), (0.5, 0.3, 0.1), (0.15, 0.35, 0.18), (0.6, 0.6, 0.62)][k], 0.2, 0.5)); c.parent = root
    br = L.box(name + "_br", (8, Bw * 0.85, 9), loc=(-L_ / 2 + 6, 0, 7.5), m=WEISS); br.parent = root
    fw = L.box(name + "_fw", (8.2, Bw * 0.87, 1.0), loc=(-L_ / 2 + 6, 0, 10.5), m=FENSTER); fw.parent = root
    return root

def ship_lift(trough_z=TAIL, ghost=False):
    """Schiffshebewerk (Schema): zwei Türme, Trog 120 × 18 m dazwischen, x −60 … 60 bei y = LIFT_Y."""
    tm = ghostmat("turmghost", (0.7, 0.75, 0.8), 0.18, 0.15) if ghost else BETON
    for s in (-1, 1):
        L.box(f"turm{s}", (130, 16, 217), loc=(0, LIFT_Y + s * 21, 40 + 217 / 2 - 40), m=tm)
        for k in range(4):
            L.box(f"tdach{s}{k}", (30, 17, 8), loc=(-45 + k * 30, LIFT_Y + s * 21, 217 + 4), m=BETON_D)
    root = L.empty("trog", (0, LIFT_Y, trough_z))
    t = L.box("trog_b", (120, 18, 4), loc=(0, 0, -6), m=STAHL_D); t.parent = root
    for s in (-1, 1):
        w = L.box(f"trog_w{s}", (120, 1.5, 8), loc=(0, s * 9.5, -2), m=STAHL); w.parent = root
    tw = wplane("trog_wasser", -59, 59, -8.8, 8.8, 0, water_mat("trogwasser", ripple=0.1)); tw.location = (0, 0, -0.5); tw.parent = root
    L.box("aquaedukt", (300, 20, 8), loc=(-210, LIFT_Y, RES - 6), m=BETON)
    wplane("aq_w", -360, -62, LIFT_Y - 9, LIFT_Y + 9, RES - 1.5, water_mat("aqw", ripple=0.1))
    return root

def tower_crane(name, loc, h=60.0, jib=45.0, rot0=0.0, belt=False):
    root = L.empty(name, loc)
    mast = L.box(name + "_m", (3.0, 3.0, h), loc=(0, 0, h / 2), m=GELB); mast.parent = root
    turn = L.empty(name + "_dreh", (0, 0, h)); turn.parent = root; turn.rotation_euler = (0, 0, rot0)
    if belt:
        b = L.box(name + "_band", (jib, 2.4, 1.6), loc=(jib / 2, 0, 1.0), m=STAHL_D); b.parent = turn
        g = L.box(name + "_bandg", (jib, 1.6, 0.4), loc=(jib / 2, 0, 1.9), m=M(name + "bm", (0.25, 0.25, 0.25), 0, 0.6)); g.parent = turn
        s = L.cyl(name + "_strom", 0.9, 14, loc=(jib, 0, -6), m=tex_mat(name + "frisch", (0.35, 0.34, 0.32), 0.3, 0.4, 0.5, 0.4), verts=10); s.parent = turn
    else:
        for nm, sz, lc, m_ in (("_j", (jib, 1.6, 1.8), (jib / 2 - 6, 0, 1.5), GELB), ("_g", (10, 2, 1.4), (-10, 0, 1.5), GELB)):
            o = L.box(name + nm, sz, loc=lc, m=m_); o.parent = turn
    ca = L.box(name + "_ca", (4, 3, 3), loc=(-3, 0, -0.5), m=WEISS); ca.parent = turn
    return root, turn

def houses(n=140, zmin=70, zmax=160, seed=3, region=(-6500, -800), lit=False):
    rng = random.Random(seed); obs = []
    fm = FENSTER if lit else M("hausfen", (0.05, 0.05, 0.06), 0, 0.3)
    roofm = M("dachziegel", (0.18, 0.08, 0.05), 0, 0.7); wandm = M("hauswand", (0.62, 0.58, 0.5), 0, 0.8)
    tries = 0
    while len(obs) < n and tries < 20000:
        tries += 1
        x = rng.uniform(*region); y = rng.choice([-1, 1]) * rng.uniform(700, 1100)
        z = float(terrain_z(np.array([x]), np.array([y]))[0])
        if not (zmin < z < zmax): continue
        w, d_, h = rng.uniform(8, 16), rng.uniform(8, 12), rng.uniform(6, 12)
        hs = L.box(f"h{len(obs)}", (w, d_, h), loc=(x, y, z + h / 2 - 1), m=wandm, rot=(0, 0, rng.uniform(-0.3, 0.3)))
        rf = L.box(f"r{len(obs)}", (w + 1, d_ + 1, 1.6), loc=(x, y, z + h), m=roofm, rot=hs.rotation_euler)
        fe = L.box(f"f{len(obs)}", (w + 0.2, d_ * 0.5, 1.2), loc=(x, y, z + h * 0.55), m=fm, rot=hs.rotation_euler)
        obs.append((hs, rf, fe, z))
    return obs

def river_water(level=66.0, flow=0.0, cut=None, foam=0.0):
    m = water_mat("fluss", flow=flow, foam=foam, col=(0.07, 0.06, 0.04) if foam else (0.03, 0.045, 0.035))
    return wplane("fluss", -9000, 9000, -1400, 1400, level, m)

def reservoir(level=RES, tail=TAIL, flow_tail=0.0):
    mr = water_mat("see", ripple=0.25)
    a = wplane("see_a", -9000, 0.5, -6500, 1228, level, mr)
    b = wplane("see_b", -9000, -720, 1228, 6500, level, mr)
    mt = water_mat("unterwasser", flow=flow_tail)
    c = wplane("uw_a", 114, 9000, -6500, 1350, tail, mt)
    d = wplane("uw_b", 720, 9000, 1350, 6500, tail, mt)
    return a, b, c, d

def jets(n=22, z0=118, strength=1.0, mat=None):
    """Weiße Wasserstrahlen aus der Hochwasserentlastung (gebogene Röhren + Gischt)."""
    m = mat or M("strahl", (0.9, 0.92, 0.95), 0, 0.5, emit=(0.85, 0.9, 0.95), estr=0.5)
    obs = []
    for k in range(n):
        y = -220 + k * 440 / max(n - 1, 1)
        pts = [(65 + 160 * t * strength, y, z0 - 9.8 * (t * 7) ** 2 * 0.95) for t in np.linspace(0, 1, 14)]
        cu = bpy.data.curves.new(f"jc{k}", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
        cu.bevel_depth = 4.5; cu.bevel_resolution = 2
        o = L.link(bpy.data.objects.new(f"jet{k}", cu)); o.data.materials.append(m); obs.append(o)
    for k in range(10):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=60, subdivisions=2, location=(240 + k * 25, -200 + k * 45, 85)); g = bpy.context.active_object
        g.scale = (1.6, 1.2, 0.5); L.setmat(g, M(f"gischt{k}", (0.9, 0.9, 0.92), 0, 0.8, emit=(0.8, 0.82, 0.85), estr=0.15, alpha=0.08))
    return obs

def world_tal(elev=25, rot=200, dam_on=True, res_level=RES, tail=TAIL, lights=False, kind="tal", river=None, flow=0.0, power=True, lock=True, lift=True, spill=True, foam=0.0):
    sky(elev, rot, 0.35 if elev > 6 else 0.45, 3.2 if elev > 6 else 2.6)
    terrain(kind, cuts=dam_on and lock)
    if dam_on:
        dam(lights=lights, power=power, spill=spill)
        reservoir(res_level, tail, flow)
        if lock: ship_lock()
        if lift: ship_lift()
    elif river is not None:
        river_water(river, flow, foam=foam)

# =====================================================================================
def s_tal():
    v = BASEVAR
    if v == "hook":      # Dämmerung, Flug flussaufwärts auf die Mauer zu, Strahlen
        world_tal(2.0, 300, lights=True, flow=60); jets(18, 118, 1.0)
        c, tg = cam((2600, -500, 120), (0, 0, 120), 30); path(c, tg, [(2600, -500, 120), (1500, -260, 150)], [(0, 100, 110), (0, 0, 120)])
    elif v == "see":
        world_tal(6.0, 300)
        c, tg = cam((350, 200, 240), (0, 0, 190), 26); path(c, tg, [(350, 200, 240), (-150, 120, 260), (-900, 40, 330)], [(0, 0, 190), (-1500, -100, 175), (-6000, -400, 300)])
    elif v == "hookflut":
        world_tal(7.0, 260, dam_on=False, kind="tal", river=88.0, flow=1400, foam=1.6)
        c, tg = cam((-600, 420, 104), (2500, -200, 80), 22); path(c, tg, [(-600, 420, 104), (900, 300, 98)], [(2500, -200, 80), (4000, -300, 80)])
    elif v == "zeitraffer":
        world_tal(12.0, 220, res_level=66, lock=False, lift=False)
        sea = bpy.data.objects["see_a"]
        grow_cols(lambda i, yc: (lambda u, o=random.random() * 0.25: ease(seg(u, 0.05 + o, 0.65 + o))))
        def fs(f, u): K(sea, f, loc=(sea.location.x, sea.location.y, lerp(66, RES, ease(seg(u, 0.6, 1.0)))))
        frames(fs)
        for k, y in enumerate((-700, -250, 250, 700)):
            r, t = tower_crane(f"kr{k}", (-12, y, 4), 200, 70, k)
            def fk(f, u, t=t, k=k): K(t, f, rot=(0, 0, k + u * 6))
            frames(fk)
        c, tg = cam((1800, -1700, 600), (0, 0, 80), 30); path(c, tg, [(1800, -1700, 600), (1500, -1300, 520)], [(0, 0, 80), (0, 100, 100)])
    elif v == "schlucht":
        world_tal(8.0, 250, dam_on=False, kind="schlucht", river=66.0, flow=200)
        c, tg = cam((1500, 40, 180), (-1500, 0, 120), 26); path(c, tg, [(1500, 40, 180), (300, -20, 160)], [(-1500, 0, 120), (-2600, -40, 110)])
    elif v in ("insel", "phasen", "fluss"):
        world_tal(22.0, 210, dam_on=False, river=66.0, flow=250 if v == "fluss" else 120)
        if v == "insel":
            c, tg = cam((2500, -2600, 1300), (0, -200, 60), 30); path(c, tg, [(2500, -2600, 1300), (1700, -2200, 1050)], [(0, -200, 60), (-300, -250, 60)])
        elif v == "phasen":
            cols = [(1.0, 0.45, 0.1), (0.3, 0.7, 1.0), (1.0, 0.85, 0.2)]
            boxes = [(-1100, 1100, -680, -420), (-500, 500, -260, 680), (-450, 450, -680, -260)]
            mats = []
            for k, ((x0, x1, y0, y1), col) in enumerate(zip(boxes, cols)):
                m = ghostmat(f"ph{k}", col, 0.0, 2.0); mats.append(m)
                for (a, b_, c_, d_) in ((x0, x1, y0, y0 + 8), (x0, x1, y1 - 8, y1), (x0, x0 + 8, y0, y1), (x1 - 8, x1, y0, y1)):
                    L.box(f"pr{k}{a}{c_}", (b_ - a, d_ - c_, 3), loc=((a + b_) / 2, (c_ + d_) / 2, 68), m=m)
                L.box(f"pf{k}", (x1 - x0, y1 - y0, 0.5), loc=((x0 + x1) / 2, (y0 + y1) / 2, 67), m=ghostmat(f"pff{k}", col, 0.0, 0.6))
            def fn(f, u):
                for k in range(3):
                    a_ = ease(seg(u, 0.08 + k * 0.28, 0.2 + k * 0.28))
                    m = mats[k]; KV(alpha(m), f, 0.85 * a_); KV(estr(m), f, 2.0 * a_)
                    m2 = bpy.data.materials[f"pff{k}"]; KV(alpha(m2), f, 0.22 * a_)
            frames(fn)
            c, tg = cam((150, -500, 3200), (0, -60, 60), 32); path(c, tg, [(150, -500, 3200), (100, -400, 3000)], [(0, -60, 60), (0, -40, 60)])
        else:
            c, tg = cam((900, 200, 80), (-600, 150, 66), 22); path(c, tg, [(900, 200, 80), (450, 180, 76)], [(-600, 150, 66), (-1000, 140, 66)])
    elif v in ("phase1", "sperre_weit", "sperre_nah", "fang", "trocken"):
        sky(38.0, 170, 0.35, 3.2); terrain(cuts=False)
        fm = water_mat("fluss", flow=150 if v != "sperre_nah" else 500, foam=0.6 if v.startswith("sperre") else 0.0, col=(0.06, 0.055, 0.04)); fs = water_mat("kanalw", flow=300)
        main_up = wplane("m_up", -9000, -500, -260, 1400, 66, fm); main_pit = wplane("m_pit", -500, 500, -260, 1400, 66, fm)
        main_dn = wplane("m_dn", 500, 9000, -260, 1400, 66, fm)
        small = wplane("small", -9000, 9000, -1400, -420, 66, fs if v != "phase1" else fm)
        lw = L.box("laengsdamm", (1200, 24, 96), loc=(0, -272, 48), m=BETON)
        dike_m = tex_mat("schuettung", (0.24, 0.22, 0.19), 0.4, 0.95, 0.3, 1.0)
        if v == "phase1":
            dry = wplane("small_dry", -1100, 1100, -680, -420, 66.2, water_mat("kanal_neu", flow=0))
            def fn(f, u):
                K(lw, f, s=(1, 1, max(0.01, ease(seg(u, 0.35, 0.95)))), loc=(0, -272, 48 * max(0.01, ease(seg(u, 0.35, 0.95)))))
                K(dry, f, loc=(0, -550, lerp(66.2, 20, ease(seg(u, 0.05, 0.4)))))
            frames(fn)
            L.box("kanalboden", (2200, 260, 2), loc=(0, -550, 18), m=SCHLAMM)
            for k, x in enumerate((-1100, 1100)):
                L.box(f"kfd{k}", (40, 270, 70), loc=(x, -550, 35), m=dike_m)
            c, tg = cam((1100, -1900, 1500), (0, -450, 40), 30); path(c, tg, [(1100, -1900, 1500), (800, -1700, 1350)], [(0, -450, 40), (-200, -450, 40)])
        elif v in ("sperre_weit", "sperre_nah"):
            # Absperrdamm quer zum Hauptarm bei x = −500, Lücke schließt sich bei y ≈ 200
            g0 = 460.0 if v == "sperre_weit" else 160.0; g1 = 120.0 if v == "sperre_weit" else 0.0
            a = prism("dike_a", [(-560, 0), (-440, 0), (-490, 72), (-510, 72)], 0, 1, dike_m)
            b = prism("dike_b", [(-560, 0), (-440, 0), (-490, 72), (-510, 72)], 0, 1, dike_m)
            trucks = []
            for k in range(14):
                t = L.box(f"lkw{k}", (9, 3.4, 3.6), loc=(-500, 680 - k * 25, 74), m=GELB); trucks.append(t)
                L.box(f"lkwk{k}", (3, 3.4, 3.8), loc=(4.5, 0, 0.2), m=WEISS).parent = t
            rocks = []
            for k in range(30):
                bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(1.2, 2.6), subdivisions=1, location=(0, 0, 0)); r = bpy.context.active_object; L.setmat(r, FELS); rocks.append(r)
            def fn(f, u):
                g = lerp(g0, g1, ease(u)); ya = 200 + g / 2; yb = 200 - g / 2
                K(a, f, loc=(0, ya, 0), s=(1, 690 - ya, 1)); K(b, f, loc=(0, -265, 0), s=(1, yb + 265, 1))
                for k, t in enumerate(trucks):
                    q = (u * 2.2 + k / len(trucks)) % 1.0
                    K(t, f, loc=(-500, lerp(690, ya + 8, q), 74))
                for k, r in enumerate(rocks):
                    q = (u * 3 + k / len(rocks)) % 1.0
                    K(r, f, loc=(-500 + random.Random(k).uniform(-14, 14), ya + 2 + 10 * q, 76 - 60 * q * q))
            frames(fn)
            mf = bpy.data.materials["fluss"]
            if v == "sperre_weit":
                c, tg = cam((-1500, 1500, 520), (-480, 230, 66), 30); path(c, tg, [(-1500, 1500, 520), (-1300, 1250, 430)], [(-480, 230, 66), (-480, 210, 66)])
            else:
                c, tg = cam((-380, 360, 95), (-500, 200, 70), 24); path(c, tg, [(-380, 360, 95), (-400, 300, 88)], [(-500, 200, 70), (-500, 195, 70)])
        else:  # fang / trocken
            fd = L.box("fang_o", (110, 945, 74), loc=(-500, 210, 37), m=dike_m); fd2 = L.box("fang_u", (110, 945, 74), loc=(520, 210, 37), m=dike_m)
            L.box("pitboden", (900, 930, 2), loc=(0, 210, 3), m=SCHLAMM)
            if v == "fang":
                def fn(f, u):
                    K(fd, f, s=(1, 1, max(0.05, ease(seg(u, 0.0, 0.5)))), loc=(-500, 210, 37 * max(0.05, ease(seg(u, 0.0, 0.5)))))
                    K(fd2, f, s=(1, 1, max(0.05, ease(seg(u, 0.35, 0.9)))), loc=(520, 210, 37 * max(0.05, ease(seg(u, 0.35, 0.9)))))
                frames(fn)
                c, tg = cam((2200, 2200, 1100), (0, 100, 40), 30); path(c, tg, [(2200, 2200, 1100), (1800, 1900, 950)], [(0, 100, 40), (-100, 0, 40)])
            else:
                def fn(f, u): K(main_pit, f, loc=(0, 570, lerp(66, 3.5, ease(seg(u, 0.05, 0.8)))))
                frames(fn)
                for k in range(6): L.box(f"pumpe{k}", (8, 5, 5), loc=(-420, -100 + k * 120, 70), m=GELB)
                c, tg = cam((900, 1400, 420), (0, 200, 10), 30); path(c, tg, [(900, 1400, 420), (650, 1200, 330)], [(0, 200, 10), (-50, 150, 5)])
    elif v in ("krone", "kanal"):
        world_tal(14.0, 200, res_level=66 if v == "krone" else 66, lock=(v == "kanal"), lift=False)
        if v == "krone":
            grow_cols(lambda i, yc: (lambda u, o=random.random() * 0.3: 0.9 + 0.1 * ease(seg(u, 0.05 + o * 0.4, 0.55 + o * 0.4))))
            for k, y in enumerate((-500, 0, 500)):
                r, t = tower_crane(f"kr{k}", (-12, y, CREST - 30), 70, 55, k)
                def fk(f, u, t=t, k=k): K(t, f, rot=(0, 0, k + u * 2.5))
                frames(fk)
            c, tg = cam((420, -260, 205), (0, 0, 180), 26); path(c, tg, [(420, -260, 205), (900, -700, 420)], [(0, 0, 180), (0, 0, 150)])
        else:
            sea = bpy.data.objects["see_a"]; sb = bpy.data.objects["see_b"]
            js = jets(20, 50, 0.45)
            def fs(f, u):
                lv = lerp(66, 135, ease(seg(u, 0.3, 1.0)))
                K(sea, f, loc=(sea.location.x, sea.location.y, lv)); K(sb, f, loc=(sb.location.x, sb.location.y, lv))
            frames(fs)
            c, tg = cam((-1800, -900, 420), (0, 0, 90), 28); path(c, tg, [(-1800, -900, 420), (-1500, -1150, 380)], [(0, 0, 90), (0, 0, 100)])
    elif v in ("flut", "dorf"):
        world_tal(4.0 if v == "dorf" else 16.0, 230, res_level=66, lift=False)
        hs = houses(160, 68, 172, lit=(v == "dorf"))
        sea = bpy.data.objects["see_a"]; sb = bpy.data.objects["see_b"]
        if v == "flut":
            def fs(f, u):
                lv = lerp(66, RES, ease(u)); K(sea, f, loc=(sea.location.x, sea.location.y, lv)); K(sb, f, loc=(sb.location.x, sb.location.y, lv))
            frames(fs)
            c, tg = cam((-1700, -250, 380), (-3400, -900, 110), 28); path(c, tg, [(-1700, -250, 380), (-1900, -300, 340)], [(-3400, -900, 110), (-3500, -900, 130)])
        else:
            for k in range(6): L.point(f"dl{k}", (-3000 - k * 300, -900 + (k % 2) * 1800, 200), 4e5, (1, .7, .4), 8)
            c, tg = cam((-2600, -150, 100), (-3300, -900, 110), 30); path(c, tg, [(-2600, -150, 100), (-2750, -200, 96)], [(-3300, -900, 110), (-3400, -900, 110)])
    elif v == "rutsch":
        world_tal(14.0, 230, lift=False)
        # Rutschmasse am Hang über einem Nebenfluss (Schema)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=4, location=(-4200, 1080, 260)); sl = bpy.context.active_object
        sl.scale = (380, 160, 45); L.setmat(sl, ERDE)
        spl = []
        for k in range(40):
            bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(10, 26), subdivisions=2, location=(-4200, 900, RES)); s_ = bpy.context.active_object; L.setmat(s_, SCHAUM); spl.append(s_)
        def fn(f, u):
            q = ease(seg(u, 0.15, 0.7))
            K(sl, f, loc=(-4200, lerp(1080, 780, q), lerp(250, 150, q)), rot=(lerp(0, 0.25, q), 0, 0))
            for k, s_ in enumerate(spl):
                r = random.Random(k); t = seg(u, 0.5 + r.uniform(0, 0.1), 1.0)
                K(s_, f, loc=(-4200 + r.uniform(-300, 300), 760 - 220 * t * r.uniform(0.3, 1), RES + 90 * math.sin(pi * t) * r.uniform(0.4, 1.0)), s=max(0.01, math.sin(pi * min(t, 1)) if t > 0 else 0.01))
        frames(fn)
        c, tg = cam((-3600, 0, 330), (-4200, 900, 200), 30); path(c, tg, [(-3600, 0, 330), (-3700, 100, 310)], [(-4200, 900, 200), (-4200, 850, 190)])
    elif v == "schiff":
        world_tal(18.0, 200, lift=False)
        s_ = ship("frachter", (2500, 120, TAIL))
        def fn(f, u): K(s_, f, loc=(lerp(2100, 1700, u), 120, TAIL), rot=(0, 0, pi))
        frames(fn)
        c, tg = cam((2350, 30, 92), (1700, 120, 78), 30); path(c, tg, [(2350, 30, 92), (1950, 30, 90)], [(1850, 120, 78), (900, 120, 110)])
    elif v == "hoehe":
        world_tal(16.0, 200, lift=False)
        c, tg = cam((-350, -1000, 280), (250, 150, 90), 28); path(c, tg, [(-350, -1000, 280), (-300, -950, 300)], [(250, 150, 90), (250, 200, 95)])
    elif v == "schleuse":
        world_tal(18.0, 200)
        for k in range(3): ship(f"ls{k}", (-560 + k * 560, LOCK_Y - 35, RES - k * 44), 70, 11)
        c, tg = cam((1700, 700, 900), (200, LOCK_Y, 100), 30); path(c, tg, [(1700, 700, 900), (900, 600, 800), (-300, 700, 760)], [(400, LOCK_Y, 100), (0, LOCK_Y, 110), (-500, LOCK_Y, 140)])
    elif v == "komplett":
        world_tal(10.0, 260, lights=False)
        def orbit(f, u):
            a = lerp(-0.6, 1.4, ease(u)); r = 3000
            K(c, f, loc=(r * math.cos(a), -r * math.sin(a) + 300, 900))
        c, tg = cam((3000, 0, 900), (0, 300, 120), 28); frames(orbit)
    elif v in ("voll", "flut2020"):
        world_tal(16.0 if v == "voll" else 9.0, 220, tail=TAIL if v == "voll" else 75.0, lift=False, flow=0 if v == "voll" else 400)
        if v == "voll":
            pegel = []
            for k in range(20):
                z = 100 + k * 5
                L.box(f"peg{k}", (0.6, 6, 2.5), loc=(-0.4, -290, z), m=WEISS if k % 2 else ROT)
            c, tg = cam((-260, -420, 190), (0, -290, 168), 28); path(c, tg, [(-260, -420, 190), (-230, -380, 182)], [(0, -290, 168), (0, -290, 172)])
        else:
            jets(22, 118, 1.15)
            bpy.data.materials["unterwasser"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.09, 0.07, 0.04, 1)
            c, tg = cam((1500, 700, 200), (60, -50, 110), 28); path(c, tg, [(1500, 700, 200), (1100, 520, 170)], [(60, -50, 110), (60, -30, 110)])
    elif v == "unterlauf":
        world_tal(20.0, 200, lift=False)
        wave = L.cyl("welle", 1, 1, loc=(800, 0, TAIL), m=ghostmat("wellem", ORANGE, 0.45, 2.5), verts=48); wave.rotation_euler = (pi / 2, 0, 0)
        def fn(f, u): K(wave, f, loc=(lerp(600, 5200, u), centre(lerp(600, 5200, u)), TAIL), s=(lerp(260, 170, ease(u)), lerp(52, 34, ease(u)), 1100))
        frames(fn)
        c, tg = cam((-600, -2600, 2400), (2800, 0, 60), 30); path(c, tg, [(-600, -2600, 2400), (200, -2700, 2300)], [(2800, 0, 60), (3400, 0, 60)])
    elif v == "ende":
        world_tal(1.0, 300, lights=True)
        c, tg = cam((1300, -380, 160), (0, 0, 140), 28); path(c, tg, [(1300, -380, 160), (3200, -1400, 650)], [(0, 0, 140), (-1200, 200, 120)])

# ---------- Studio: Mauerblock ----------
def s_block():
    v = BASEVAR
    studio(); studio_sun(2.0)
    rim = bpy.data.lights.new("rim", "SUN"); rim.energy = 0.6; rim.color = (0.6, 0.75, 1.0); ro = L.link(bpy.data.objects.new("rim", rim)); ro.rotation_euler = (1.2, 0, 2.4)
    if v in ("druck", "dom"):
        seg_ = prism("segment", dam_profile(CREST - 4, 0), -30, 30, BETON)
        if v == "druck":
            wm = M("wasserblock", (0.1, 0.35, 0.45), 0, 0.1, alpha=0.45, emit=(0.1, 0.3, 0.45), estr=0.3)
            L.box("wasser", (160, 60, 175), loc=(-81, 0, 87.5), m=wm)
            arrs = []
            for k in range(7):
                z = 165 - k * 25; ln = 10 + (175 - z) * 0.55
                a = arrow(f"dp{k}", (-ln - 6, -31, z), (1, 0, 0), ln, 3.0); arrs.append((a, k))
            wg = arrow("gew", (55, -31, 175), (0, 0, -1), 120, 7, GLOW_B)
            def fn(f, u):
                for a, k in arrs: K(a, f, s=max(0.01, ease(seg(u, 0.05 + 0.07 * k, 0.2 + 0.07 * k))))
                K(wg, f, s=max(0.01, ease(seg(u, 0.6, 0.85))))
            frames(fn)
            c, tg = cam((-120, -420, 150), (10, 0, 90), 30); path(c, tg, [(-120, -420, 150), (-40, -400, 130)], [(10, 0, 90), (20, 0, 90)])
        else:
            # Kathedrale (generische Silhouette, zwei Türme, 157 m) neben der 181 m hohen Mauer
            dm = M("dom", (0.12, 0.11, 0.1), 0, 0.8)
            cat = L.empty("dom", (220, 0, 0))
            for s in (-1, 1):
                t = L.box(f"turm{s}", (24, 24, 120), loc=(0, s * 24, 60), m=dm); t.parent = cat
                bpy.ops.mesh.primitive_cone_add(radius1=13, radius2=0, depth=37.2, vertices=8, location=(0, s * 24, 138.6)); sp = bpy.context.active_object; L.setmat(sp, dm); sp.parent = cat
            sh = L.box("schiff_dom", (120, 40, 60), loc=(80, 0, 30), m=dm); sh.parent = cat
            figur((150, -40, 0), 1.75 * 6)
            def fn(f, u): K(cat, f, s=(1, 1, max(0.01, ease(seg(u, 0.15, 0.6)))))
            frames(fn)
            c, tg = cam((120, -620, 90), (120, 0, 95), 30); path(c, tg, [(120, -620, 90), (150, -560, 100)], [(120, 0, 95), (130, 0, 95)])
    elif v in ("heiss", "riss", "rohre"):
        bm_ = tex_mat("blockbeton", (0.55, 0.54, 0.51), 0.12, 0.8, 0.3, 0.2)
        blk = L.box("block", (20, 20, 12), loc=(0, 0, 6), m=bm_)
        b = bm_.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (1.0, 0.25, 0.03, 1)
        figur((14, -12, 0), 1.75)
        if v == "heiss":
            def fn(f, u): KV(b.inputs["Emission Strength"], f, 0.0 + 1.2 * ease(seg(u, 0.2, 0.9)))
            frames(fn)
            c, tg = cam((40, -46, 16), (0, 0, 6), 30); path(c, tg, [(40, -46, 16), (32, -40, 13)], [(0, 0, 6), (0, 0, 6)])
        elif v == "riss":
            KV(b.inputs["Emission Strength"], 1, 1.2)
            ice = L.box("blau_aussen", (20.3, 20.3, 12.3), loc=(0, 0, 6), m=ghostmat("kalt", (0.3, 0.6, 1.0), 0.0, 1.0))
            crack = []
            pts = [(-10.16, -6 + k * 1.2, 11 - k * 1.1 + (0.6 if k % 2 else -0.4)) for k in range(10)]
            for k in range(len(pts) - 1):
                a, bb = Vector(pts[k]), Vector(pts[k + 1]); mid = (a + bb) / 2; ln = (bb - a).length
                o = L.box(f"riss{k}", (0.3, 0.35, ln), loc=mid, m=GLOW)
                o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(bb - a); crack.append(o)
            def fn(f, u):
                KV(alpha(bpy.data.materials["kalt"]), f, 0.35 * ease(seg(u, 0.05, 0.35)))
                for k, o in enumerate(crack): K(o, f, s=(1, 1, max(0.01, ease(seg(u, 0.35 + k * 0.05, 0.42 + k * 0.05)))))
            frames(fn)
            c, tg = cam((-40, -30, 12), (-10, -1, 6), 32); path(c, tg, [(-40, -30, 12), (-34, -24, 10)], [(-10, -1, 6), (-10, 0, 6)])
        else:
            bm_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0
            pipes = []
            for k in range(5):
                z = 1.5 + k * 2.3
                pts = [(-9 + 18 * (j / 30), 7.5 * math.sin(j / 30 * pi * 3), z) for j in range(31)]
                cu = bpy.data.curves.new(f"pc{k}", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
                for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
                cu.bevel_depth = 0.25; o = L.link(bpy.data.objects.new(f"rohr{k}", cu)); o.data.materials.append(GLOW_B); pipes.append(o)
            def fn(f, u):
                KV(alpha(bm_), f, lerp(1.0, 0.25, ease(seg(u, 0.05, 0.35))))
                KV(b.inputs["Emission Strength"], f, lerp(1.0, 0.0, ease(seg(u, 0.35, 0.95))))
                KV(estr(GLOW_B), f, lerp(0.5, 6.0, ease(seg(u, 0.2, 0.5))))
            frames(fn)
            bm_.surface_render_method = "BLENDED" if hasattr(bm_, "surface_render_method") else None
            c, tg = cam((34, -36, 22), (0, 0, 6), 30); path(c, tg, [(34, -36, 22), (26, -34, 18)], [(0, 0, 6), (0, 0, 6)])
    elif v == "eis":
        silo = L.cyl("silo", 6, 22, loc=(-14, 0, 22), m=STAHL, verts=40)
        L.cyl("silotrichter", 6, 6, loc=(-14, 0, 9), m=STAHL, verts=40)
        drum = L.cyl("trommel", 5.5, 12, loc=(10, 0, 7), rot=(0, pi / 2 - 0.25, 0), m=M("trommel", (0.75, 0.42, 0.1), 0.6, 0.35), verts=40)
        L.box("band", (20, 2.5, 0.6), loc=(-3, 0, 10.5), rot=(0, -0.25, 0), m=STAHL_D)
        kies = []; flakes = []
        for k in range(60):
            bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.18, 0.35), subdivisions=1); o = bpy.context.active_object; L.setmat(o, FELS); kies.append(o)
        im = M("eisplatte", (0.85, 0.95, 1.0), 0, 0.05, emit=(0.6, 0.85, 1.0), estr=0.6, alpha=0.8)
        for k in range(70):
            o = L.box(f"eis{k}", (0.6, 0.6, 0.06), loc=(0, 0, 0), m=im); flakes.append(o)
        air = []
        am = ghostmat("kaltluft", (0.4, 0.75, 1.0), 0.25, 1.5)
        for k in range(8):
            o = L.cyl(f"luft{k}", 0.35, 4, loc=(-14, 0, 0), m=am, verts=8); air.append(o)
        def fn(f, u):
            for k, o in enumerate(kies):
                q = (u * 2 + k / len(kies)) % 1.0
                K(o, f, loc=(lerp(-13, 6, q), random.Random(k).uniform(-0.8, 0.8), lerp(13.5, 9.0, q) + 0.4))
            for k, o in enumerate(flakes):
                r = random.Random(100 + k); q = (u * 1.6 + k / len(flakes)) % 1.0
                K(o, f, loc=(8 + r.uniform(-2, 2), r.uniform(-2, 2), lerp(26, 9, q)), rot=(q * 9 * r.random(), q * 7, q * 5))
            for k, o in enumerate(air):
                q = (u * 2.5 + k / 8) % 1.0
                K(o, f, loc=(-14 + 3 * math.cos(k), 3 * math.sin(k), lerp(10, 32, q)), s=(1, 1, 1 - q))
            K(drum, f, rot=(u * 8, pi / 2 - 0.25, 0))
        frames(fn)
        L.point("blaulicht", (-14, -10, 25), 4e4, (0.5, 0.8, 1.0), 3)
        c, tg = cam((10, -46, 22), (-2, 0, 14), 30); path(c, tg, [(10, -46, 22), (4, -40, 20)], [(-2, 0, 14), (0, 0, 14)])
    elif v == "pyramiden":
        pm = tex_mat("pyrstein", (0.55, 0.47, 0.33), 0.2, 0.9, 0.3, 0.4)
        pyr = []
        for k in range(11):
            bpy.ops.mesh.primitive_cone_add(radius1=115 * 1.414, radius2=0, depth=139, vertices=4, location=(0, 0, 69.5)); p = bpy.context.active_object
            p.rotation_euler = (0, 0, pi / 4); L.setmat(p, pm); pyr.append(p)
        wall = prism("mauer", dam_profile(CREST, 0), -900, 900, BETON)
        def fn(f, u):
            for k, p in enumerate(pyr):
                a = ease(seg(u, 0.03 + k * 0.04, 0.12 + k * 0.04)); x = -1100 + k * 220
                gone = ease(seg(u, 0.68, 0.85))
                K(p, f, loc=(x, lerp(-1600, 0, a), 0), s=max(0.01, 1 - gone))
            K(wall, f, s=(1, max(0.01, ease(seg(u, 0.72, 0.95))), 1))
        frames(fn)
        c, tg = cam((0, -1750, 380), (0, 0, 60), 32); path(c, tg, [(0, -1750, 380), (150, -1600, 340)], [(0, 0, 60), (0, 0, 60)])

def s_kran():
    v = BASEVAR
    if v == "nacht":
        sky(-4.0, 240, 0.3, 0.0); sc.view_settings.exposure = -0.6
    else:
        sky(30.0, 200, 0.35, 3.2)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 40)); g = bpy.context.active_object; g.scale = (4000, 4000, 1); L.setmat(g, ERDE)
    blocks = []
    for i in range(7):
        for j in range(3):
            h = 30 + ((i * 7 + j * 3) % 5) * 9
            o = L.box(f"blk{i}{j}", (19.6, 23.6, h), loc=(j * 20 - 20, i * 24 - 72, 40 + h / 2), m=BETON); blocks.append((o, h))
    for k in range(4): L.box(f"form{k}", (20, 24, 1.5), loc=(0, -72 + k * 48, 40 + 75), m=M(f"schal{k}", (0.42, 0.26, 0.12), 0, 0.6))
    cranes = []
    for k, (x, y) in enumerate(((-60, -40), (60, 40), (-60, 80))):
        r, t = tower_crane(f"tb{k}", (x, y, 40), 110, 95, k * 1.7, belt=True); cranes.append(t)
    if v == "nacht":
        for k, (x, y) in enumerate(((-120, -140), (120, 140), (150, -120))):
            L.point(f"flut{k}", (x, y, 170), 1.2e6, (1, .85, .65), 2)
        def fn(f, u):
            for k, t in enumerate(cranes): K(t, f, rot=(0, 0, k * 1.7 + 0.35 * math.sin(u * pi * 1.2 + k)))
        frames(fn)
        c, tg = cam((180, -200, 140), (0, 0, 100), 28); path(c, tg, [(180, -200, 140), (160, -170, 130)], [(0, 0, 100), (0, 10, 100)])
    else:
        def fn(f, u):
            for k, t in enumerate(cranes): K(t, f, rot=(0, 0, k * 1.7 + u * 2.5))
            for i, (o, h) in enumerate(blocks):
                g_ = lerp(0.4, 1.3, ease(seg(u, (i % 5) * 0.08, 0.6 + (i % 5) * 0.08)))
                K(o, f, s=(1, 1, g_), loc=(o.location.x, o.location.y, 40 + h * g_ / 2))
        frames(fn)
        c, tg = cam((260, -260, 220), (0, 0, 90), 30); path(c, tg, [(260, -260, 220), (230, -240, 205)], [(0, 0, 90), (0, 0, 95)])

# ---------- Turbine / Kraftwerk ----------
def runner(name, R=5.0, m=None):
    """Francis-Laufrad (Schema): Nabe, Kranz, 15 gekrümmte Schaufeln."""
    m = m or M("laufrad", (0.62, 0.6, 0.55), 1.0, 0.25)
    root = L.empty(name, (0, 0, 0))
    hub = L.lathe(name + "_krone", [(0, 2.6), (R * 0.96, 2.6), (R * 0.96, 2.1), (R * 0.55, 1.2), (R * 0.25, 0.2), (0.6, -1.6), (0, -1.9)], 64, m); hub.parent = root
    band = L.lathe(name + "_band", [(R * 0.95, -0.6), (R * 0.99, -0.6), (R * 0.78, -3.0), (R * 0.74, -3.0), (R * 0.95, -0.6)], 64, m); band.parent = root
    for k in range(15):
        a = 2 * pi * k / 15
        for j in range(3):
            rr = R * (0.88 - 0.16 * j); zz = 1.5 - 1.3 * j; aa = a + 0.25 * j
            bl = L.box(name + f"_s{k}{j}", (R * 0.32, 0.14, 1.5), loc=(rr * math.cos(aa), rr * math.sin(aa), zz), m=m)
            bl.rotation_euler = (0.7, 0.2, aa + 1.2); bl.parent = root
    return root

def s_turbine():
    v = BASEVAR
    if v == "laufrad":
        studio(); studio_sun(2.2)
        r = runner("rad"); r.location = (0, 0, 4)
        figur((7.5, -3, 0))
        dim = L.box("mass", (10, 0.12, 0.12), loc=(0, -6.5, 0.2), m=GLOW)
        def fn(f, u): K(r, f, rot=(0, 0, u * 2.2)); K(dim, f, s=(max(0.01, ease(seg(u, 0.2, 0.6))), 1, 1))
        frames(fn)
        c, tg = cam((9, -19, 3.5), (0, 0, 3.2), 32); path(c, tg, [(9, -19, 3.5), (5, -17, 5)], [(0, 0, 3.2), (0, 0, 3.0)])
    elif v == "rohr":
        studio(col=(0.02, 0.025, 0.03))
        studio_sun(1.8)
        seg_ = prism("mauerseg", dam_profile(CREST, 0), -24, 24, ghostmat("mauerghost", (0.7, 0.72, 0.75), 0.12, 0.1))
        pm = ghostmat("rohrglas", (0.5, 0.6, 0.7), 0.25, 0.2)
        pts = [(-5, 0, 150), (20, 0, 140), (60, 0, 80), (95, 0, 30), (150, 0, 20)]
        cu = bpy.data.curves.new("pen", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
        sp.use_endpoint_u = True; sp.order_u = 3; cu.bevel_depth = 6.2; cu.bevel_resolution = 4
        o = L.link(bpy.data.objects.new("druckrohr", cu)); o.data.materials.append(pm)
        drops = []
        for k in range(36):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=2.4, segments=12, ring_count=6); d_ = bpy.context.active_object; L.setmat(d_, GLOW_B); drops.append(d_)
        sp_pts = [Vector(p) for p in pts]
        def bez(t):
            n = len(sp_pts) - 1; x = t * n; i = min(int(x), n - 1); return sp_pts[i].lerp(sp_pts[i + 1], x - i)
        r_ = runner("rad2", 6.0); r_.location = (150, 0, 14)
        L.box("generatorhaus", (40, 40, 6), loc=(150, 0, 30), m=BETON_D)
        def fn(f, u):
            for k, d_ in enumerate(drops):
                q = (u * 3 + k / len(drops)) % 1.0; K(d_, f, loc=tuple(bez(q)))
            K(r_, f, rot=(0, 0, u * 14))
        frames(fn)
        c, tg = cam((70, -260, 90), (70, 0, 70), 30); path(c, tg, [(70, -260, 90), (90, -230, 80)], [(70, 0, 70), (90, 0, 60)])
    else:  # Maschinenhalle
        studio(col=(0.02, 0.02, 0.025), floor=False)
        fl = L.box("hallenboden", (700, 40, 1), loc=(300, 0, -0.5), m=tex_mat("hallboden", (0.22, 0.22, 0.21), 0.1, 0.35, 0.05, 0.05))
        for s in (-1, 1):
            L.box(f"hwand{s}", (700, 1, 40), loc=(300, s * 20, 20), m=tex_mat(f"hw{s}", (0.28, 0.28, 0.27), 0.1, 0.7, 0.05, 0.05))
            hf = M(f"hf{s}", (1, 1, 1), 0, 0.3, emit=(0.85, 0.92, 1.0), estr=1.2)
            for k in range(40):
                L.box(f"fen{s}{k}", (10, 0.4, 6), loc=(k * 18, s * 19.6, 24), m=hf)
        L.box("hdach", (700, 42, 1), loc=(300, 0, 40), m=STAHL_D)
        for k in range(30):
            L.box(f"kb{k}", (1, 40, 1.4), loc=(k * 24, 0, 37), m=STAHL_D)
        L.box("hkran", (6, 40, 3), loc=(150, 0, 33), m=GELB)
        caps = []
        cm_on = M("deckel_on", (0.45, 0.08, 0.05), 0.3, 0.35); cm_off = M("deckel_off", (0.4, 0.4, 0.42), 0.3, 0.35)
        for k in range(26):
            x = k * 26
            L.cyl(f"gen{k}", 9.5, 1.2, loc=(x, 0, 0.6), m=STAHL_D, verts=48)
            cp = L.cyl(f"cap{k}", 7.5, 2.5, loc=(x, 0, 1.6), m=cm_on if (v == "halle" or k % 3) else cm_off, verts=48); caps.append(cp)
            L.cyl(f"rand{k}", 7.8, 0.3, loc=(x, 0, 2.9), m=WEISS, verts=48)
        for k in range(8): L.area(f"hl{k}", (k * 80, 0, 36), 30, 6e3, (1, .96, .9), rot=(0, 0, 0))
        figur((14, -12, 0))
        if v == "halle":
            def fn(f, u):
                for k, cp in enumerate(caps): K(cp, f, s=(1, 1, max(0.01, ease(seg(u, k * 0.025, 0.1 + k * 0.025)))))
            frames(fn)
            c, tg = cam((-30, -14, 14), (120, 0, 2), 24); path(c, tg, [(-30, -14, 14), (40, -13, 12)], [(120, 0, 2), (200, 0, 2)])
        else:
            c, tg = cam((560, 12, 18), (400, 0, 2), 24); path(c, tg, [(560, 12, 18), (500, 13, 15)], [(400, 0, 2), (330, 0, 2)])

# ---------- Tempel ----------
def s_tempel():
    sky(18.0, 210, 0.35, 3.2)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); g = bpy.context.active_object; g.scale = (3000, 3000, 1)
    g.rotation_euler = (0.22, 0, 0); L.setmat(g, tex_mat("wiese", (0.05, 0.08, 0.03), 0.4, 0.95, 0.05, 0.4))
    wm = water_mat("tw", ripple=0.25); wplane("tw", -3000, 3000, -3000, -40, -8, wm)
    stone = tex_mat("tempelstein", (0.42, 0.38, 0.33), 0.2, 0.85, 0.5, 0.5); roofm = M("tdach", (0.12, 0.25, 0.18), 0.1, 0.5); redm = M("tsaeule", (0.5, 0.08, 0.05), 0, 0.5)
    parts = []
    def addp(o, z0): parts.append((o, Vector(o.location), z0))
    for i in range(4):
        for j in range(3):
            o = L.box(f"sock{i}{j}", (5.8, 5.8, 1.4), loc=(-9 + i * 6, -6 + j * 6, 0.7), m=stone); addp(o, 0)
    for i in range(4):
        for j in (0, 2):
            o = L.cyl(f"saeule{i}{j}", 0.5, 7, loc=(-9 + i * 6, -6 + j * 6, 4.9), m=redm, verts=16); addp(o, 0)
    for i in range(2):
        o = L.box(f"dach{i}", (26 - i * 6, 16 - i * 4, 1.2), loc=(0, 0, 9.0 + i * 2.6), m=roofm); addp(o, 0)
    o = L.box("first", (10, 4, 1.6), loc=(0, 0, 13.6), m=roofm); addp(o, 0)
    lift = Vector((0, 70, 15.8))
    rng = random.Random(4)
    offs = [Vector((rng.uniform(-14, 14), rng.uniform(-8, 8), rng.uniform(6, 22))) for _ in parts]
    def fn(f, u):
        for k, (o, p, z0) in enumerate(parts):
            a = ease(seg(u, 0.05 + k * 0.006, 0.35 + k * 0.006)); b = ease(seg(u, 0.4 + k * 0.006, 0.85 + k * 0.006))
            pos = p.lerp(p + offs[k], a); pos = pos.lerp(p + lift, b)
            K(o, f, loc=tuple(pos), rot=(0.6 * a * (1 - b), 0.4 * a * (1 - b), 0))
    frames(fn)
    c, tg = cam((60, -40, 30), (0, 25, 10), 30); path(c, tg, [(60, -40, 30), (55, -20, 40)], [(0, 25, 10), (0, 50, 20)])

# ---------- Unterwassermuseum ----------
def s_museum():
    studio(col=(0.003, 0.02, 0.025), floor=False)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); g = bpy.context.active_object; g.scale = (400, 400, 1); L.setmat(g, SCHLAMM)
    rock = L.box("felsruecken", (160, 14, 6), loc=(0, 0, 3), m=FELS, rot=(0, 0, 0.0))
    rock.modifiers.new("b", "BEVEL").width = 1.5
    inscr = M("inschrift", (0.3, 0.3, 0.28), 0, 0.8, emit=(0.6, 0.75, 0.7), estr=0.0)
    fish = []
    for k in range(10):
        o = L.box(f"zeichen{k}", (3, 0.1, 2), loc=(-60 + k * 13, -7.05, 4), m=inscr); fish.append(o)
    for k in range(4):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8, location=(-45 + k * 30, -7.1, 2.6)); o = bpy.context.active_object; o.scale = (2.6, 0.12, 1.0); L.setmat(o, inscr)
    tube = L.cyl("roehre", 3.5, 180, loc=(0, -16, 4), rot=(0, pi / 2, 0), m=ghostmat("roehrenglas", (0.6, 0.8, 0.9), 0.05, 0.05), verts=40)
    for k in range(18): L.point(f"rl{k}", (-85 + k * 10, -16, 6.5), 150, (1, .9, .7), 0.5)
    L.area("oben", (0, -10, 60), 120, 1.5e4, (0.3, 0.65, 0.7), target=(0, 0, 0))
    def fn(f, u): KV(estr(inscr), f, 1.6 * ease(seg(u, 0.25, 0.7)))
    frames(fn)
    c, tg = cam((-70, -24, 7), (-30, 0, 3.5), 26); path(c, tg, [(-70, -24, 7), (10, -24, 6)], [(-30, 0, 3.5), (50, 0, 3.5)])
    sc.view_settings.exposure = 0.0

# ---------- Schleuse (Nah) ----------
def s_schleuse():
    sky(20.0, 200, 0.35, 3.2)
    for s_ in (-1, 1): L.box(f"fels{s_}", (2000, 1000, 2), loc=(0, s_ * 537, 139), m=FELS)
    for s in (-1, 1):
        L.box(f"kammerwand{s}", (600, 20, 140), loc=(0, s * 27, 70.2), m=BETON)
    L.box("kammerboden", (600, 34, 4), loc=(0, 0, 40), m=BETON_D)
    L.box("stufe", (8, 34, 40), loc=(30, 0, 62), m=BETON_D)
    wm = water_mat("kammerw", ripple=0.15)
    up = wplane("w_oben", -300, 30, -17, 17, 130, wm); dn = wplane("w_unten", 30, 300, -17, 17, 108, wm)
    gates = []
    for s in (-1, 1):
        piv = L.empty(f"gpiv{s}", (30, s * 17, 0))
        gt = L.box(f"tor{s}", (3, 18.5, 50), loc=(0, -s * 9.25, 105), m=STAHL_D); gt.parent = piv; gates.append((piv, s))
        for k in range(6):
            L.box(f"rippe{s}{k}", (3.4, 18.5, 0.8), loc=(0, -s * 9.25, 85 + k * 8), m=STAHL).parent = piv
    sh = ship("frachter", (-60, 0, 130), 70, 11)
    def fn(f, u):
        lv = lerp(130, 108, ease(seg(u, 0.0, 0.45)))
        K(up, f, loc=(-135, 0, lv))
        for piv, s in gates: K(piv, f, rot=(0, 0, s * 1.3 * ease(seg(u, 0.45, 0.7))))
        K(sh, f, loc=(lerp(-60, 110, ease(seg(u, 0.65, 1.0))), 0, lv if u < 0.5 else 108))
    frames(fn)
    c, tg = cam((140, -32, 185), (-10, 0, 110), 24); path(c, tg, [(140, -32, 185), (150, -26, 178)], [(-10, 0, 110), (10, 0, 108)])

# ---------- Schiffshebewerk ----------
def s_hebewerk():
    v = BASEVAR
    if v == "zahn":
        studio(); studio_sun(2.2)
        L.area("zk", (-4, -7, 3), 6, 900, (1, .95, .9), target=(0.5, 0, 0)); L.area("zr", (5, -3, 5), 4, 500, (0.7, 0.8, 1.0), target=(0.5, 0, 0))
        rack = L.box("zahnstange", (1.2, 1.0, 30), loc=(1.6, 0, 0), m=STAHL)
        for k in range(60): L.box(f"z{k}", (0.6, 1.0, 0.25), loc=(0.85, 0, -15 + k * 0.5), m=STAHL)
        gr = L.empty("ritzel", (0, 0, 0))
        disc = L.cyl("rz", 1.3, 0.9, rot=(pi / 2, 0, 0), m=M("ritzelm", (0.4, 0.38, 0.35), 1.0, 0.3), verts=48); disc.parent = gr
        for k in range(16):
            a = 2 * pi * k / 16
            t = L.box(f"rt{k}", (0.32, 0.9, 0.42), loc=(1.45 * math.cos(a), 0, 1.45 * math.sin(a)), m=STAHL); t.rotation_euler = (0, -a, 0); t.parent = gr
        def fn(f, u): K(gr, f, loc=(0, 0, lerp(-4, 4, u)), rot=(0, -lerp(-4, 4, u) / 1.45, 0))
        frames(fn)
        c, tg = cam((-3, -6.5, 1.5), (0.5, 0, 0), 40);
        def fc(f, u): K(c, f, loc=(-3, -6.5, lerp(-2.5, 4.5, u))); K(tg, f, loc=(0.5, 0, lerp(-3.5, 3.5, u)))
        frames(fc)
        return
    if v == "waage":
        studio(); studio_sun(2.0)
        beam = L.box("balken", (120, 4, 4), loc=(0, 0, 100), m=STAHL_D)
        L.cyl("rolle", 8, 6, loc=(0, 0, 100), rot=(pi / 2, 0, 0), m=STAHL, verts=32)
        tr = L.box("trog_s", (50, 14, 14), loc=(-50, 0, 40), m=ghostmat("trogg", (0.4, 0.7, 1.0), 0.5, 0.6))
        cw = L.box("gegengewicht", (24, 14, 30), loc=(50, 0, 40), m=GLOW)
        for s, o in ((-1, tr), (1, cw)): L.box(f"seil{s}", (0.6, 0.6, 50), loc=(s * 50, 0, 75), m=STAHL)
        def fn(f, u):
            tilt = 0.18 * math.exp(-4 * u) * math.cos(u * 14)
            K(beam, f, rot=(0, tilt, 0)); K(tr, f, loc=(-50, 0, 40 + 50 * math.sin(tilt))); K(cw, f, loc=(50, 0, 40 - 50 * math.sin(tilt)))
        frames(fn)
        c, tg = cam((0, -260, 80), (0, 0, 70), 30); path(c, tg, [(0, -260, 80), (20, -240, 85)], [(0, 0, 70), (0, 0, 70)])
        return
    sky(16.0, 210, 0.35, 3.2)
    # lokale Kulisse: Felsgrund, Unterwasser-Kanal (x > 60), Aquädukt zum Stausee (x < -60), Bergflanken
    g0 = L.box("grund", (6000, 6000, 2), loc=(0, LIFT_Y, 39), m=FELS)
    L.box("berg", (2400, 600, 300), loc=(0, LIFT_Y + 1300, 110), m=tex_mat("bergwald", (0.04, 0.06, 0.03), 0.4, 0.95, 0.01, 0.4))
    for s_ in (-1, 1):
        L.box(f"kanalwand{s_}", (1400, 8, 40), loc=(760, LIFT_Y + s_ * 34, 60), m=BETON)
    wplane("unterkanal", 60, 1460, LIFT_Y - 30, LIFT_Y + 30, TAIL, water_mat("ukw", ripple=0.2))
    wplane("stausee_l", -3000, -360, LIFT_Y - 120, LIFT_Y + 120, RES, water_mat("slw", ripple=0.25))
    L.box("staudamm_l", (40, 240, 150), loc=(-340, LIFT_Y, 115), m=BETON)
    ghost = v == "gewichte"
    trog = ship_lift(TAIL, ghost=ghost)
    sh = ship("lift_schiff", (0, 0, 0), 70, 11); sh.parent = trog; sh.location = (200, 0, -2)
    if v == "turm":
        sh.location = (0, 0, -2); K(trog, 1, loc=(0, LIFT_Y, TAIL)); figur((110, LIFT_Y - 40, 41), 1.75 * 8)
        c, tg = cam((330, LIFT_Y - 300, 150), (0, LIFT_Y, 110), 24); path(c, tg, [(330, LIFT_Y - 300, 150), (300, LIFT_Y - 280, 140)], [(0, LIFT_Y, 120), (0, LIFT_Y, 130)])
    elif v == "einfahrt":
        def fn(f, u): K(sh, f, loc=(lerp(170, 0, ease(u)), 0, -2))
        frames(fn); K(trog, 1, loc=(0, LIFT_Y, TAIL))
        c, tg = cam((270, LIFT_Y - 28, 92), (0, LIFT_Y, 70), 28); path(c, tg, [(270, LIFT_Y - 28, 92), (220, LIFT_Y - 24, 88)], [(20, LIFT_Y, 70), (0, LIFT_Y, 70)])
    elif v in ("hub", "gewichte"):
        sh.location = (0, 0, -2)
        cws = []
        if ghost:
            for s_ in (-1, 1):
                for k in range(8):
                    o = L.box(f"cw{s_}{k}", (10, 6, 22), loc=(-52 + k * 15, LIFT_Y + s_ * 21, 0), m=GLOW); cws.append(o)
                    L.box(f"cs{s_}{k}", (0.8, 0.8, 120), loc=(-52 + k * 15, LIFT_Y + s_ * 21, 190), m=STAHL)
                    L.cyl(f"cr{s_}{k}", 3, 2, loc=(-52 + k * 15, LIFT_Y + s_ * 21, 214), rot=(pi / 2, 0, 0), m=STAHL, verts=20)
        def fn(f, u):
            z = lerp(TAIL, RES + 1, ease(u)); K(trog, f, loc=(0, LIFT_Y, z))
            for o in cws: K(o, f, loc=(o.location.x, o.location.y, lerp(RES + 25, TAIL + 25, ease(u))))
        frames(fn)
        if ghost:
            c, tg = cam((300, LIFT_Y - 230, 170), (0, LIFT_Y, 130), 28); path(c, tg, [(300, LIFT_Y - 230, 170), (260, LIFT_Y - 215, 160)], [(0, LIFT_Y, 130), (0, LIFT_Y, 130)])
        else:
            c, tg = cam((430, LIFT_Y - 45, 100), (0, LIFT_Y, 90), 28); path(c, tg, [(430, LIFT_Y - 45, 100), (400, LIFT_Y - 40, 150)], [(0, LIFT_Y, 90), (0, LIFT_Y, 170)])

# ---------- Erde ----------
def earth(R=10.0):
    m = bpy.data.materials.new("erde"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.7; nz.inputs["Detail"].default_value = 5; nz.inputs["Distortion"].default_value = 0.6
    nt.links.new(geo.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    e[0].position = 0.5; e[0].color = (0.004, 0.015, 0.05, 1); e[1].position = 0.53; e[1].color = (0.05, 0.08, 0.025, 1)
    el = ramp.color_ramp.elements.new(0.62); el.color = (0.13, 0.10, 0.06, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.5; rr.inputs["From Max"].default_value = 0.53
    rr.inputs["To Min"].default_value = 0.12; rr.inputs["To Max"].default_value = 0.85
    nt.links.new(nz.outputs["Fac"], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=96, ring_count=48); o = bpy.context.active_object; o.name = "erde"
    for p in o.data.polygons: p.use_smooth = True
    L.setmat(o, m)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R * 1.025, segments=64, ring_count=32); at = bpy.context.active_object; at.name = "atmo"
    for p in at.data.polygons: p.use_smooth = True
    L.setmat(at, ghostmat("atmo", (0.35, 0.6, 1.0), 0.05, 0.25))
    return o

def s_erde():
    v = BASEVAR
    if v == "laeuferin":
        studio(); studio_sun(2.0)
        disc = L.cyl("scheibe", 2.5, 0.2, loc=(0, 0, 0.1), m=STAHL, verts=64)
        fig = L.empty("fig", (0, 0, 0.2))
        for o in figur((0, 0, 0.2)): o.parent = fig
        arms = []
        for s in (-1, 1):
            piv = L.empty(f"arm{s}", (s * 0.18, 0, 1.6)); piv.parent = fig
            a = L.cyl(f"armc{s}", 0.05, 0.7, loc=(0, 0, -0.35), m=FIGUR, verts=8); a.parent = piv; arms.append((piv, s))
        wts = []
        for s in (-1, 1):
            o = L.cyl(f"mark{s}", 0.08, 0.02, loc=(s * 2.2, 0, 0.22), m=GLOW, verts=12); o.parent = disc
        def fn(f, u):
            out = ease(seg(u, 0.3, 0.5)); w = lerp(9.0, 3.0, out)
            ang = 0.0
            # Winkel integrieren
            ang = 9.0 * min(u, 0.3) + sum(0 for _ in [])
            if u > 0.3: ang = 9.0 * 0.3 + (u - 0.3) * (9.0 + 3.0) / 2 * (min(u, 0.5) - 0.3) / max(u - 0.3, 1e-6) + max(0, u - 0.5) * 3.0
            K(fig, f, rot=(0, 0, ang * 6)); K(disc, f, rot=(0, 0, ang * 6))
            for piv, s in arms: K(piv, f, rot=(0, s * lerp(0.15, 1.5, out), 0))
        frames(fn)
        c, tg = cam((0, -6.5, 2.2), (0, 0, 1.1), 35); path(c, tg, [(0, -6.5, 2.2), (0.6, -6.0, 2.0)], [(0, 0, 1.1), (0, 0, 1.1)])
        return
    studio(col=(0.0, 0.0, 0.002), floor=False)
    stm = M("stern", (1, 1, 1), 0, 0.5, emit=(1, 1, 1), estr=8.0)
    bm = bmesh.new()
    for k in range(400):
        rng = random.Random(k); d_ = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized() * 600
        bmesh.ops.create_cube(bm, size=0.6, matrix=__import__("mathutils").Matrix.Translation(d_))
    me = bpy.data.meshes.new("sterne"); bm.to_mesh(me); bm.free(); so_ = L.link(bpy.data.objects.new("sterne", me)); L.setmat(so_, stm)
    sunl = bpy.data.lights.new("sonne", "SUN"); sunl.energy = 1.6; so = L.link(bpy.data.objects.new("sonne", sunl)); so.rotation_euler = (0.9, 0.2, 0.9)
    e = earth(10.0)
    axis = L.cyl("achse", 0.05, 26, loc=(0, 0, 0), m=M("achsglow", (1, 1, 1), 0, 0.3, emit=(0.8, 0.9, 1.0), estr=1.5), verts=12)
    tilt = math.radians(23.4); root = L.empty("erdroot", (0, 0, 0)); e.parent = root; root.rotation_euler = (tilt, 0, 0); axis.parent = root
    bpy.data.objects["atmo"].parent = root if "atmo" in bpy.data.objects else None
    # Jangtse-Punkt (≈ 30,8° N, 111° O) auf der Kugel
    lat, lon = math.radians(30.8), math.radians(111)
    p = Vector((10.02 * math.cos(lat) * math.cos(lon), 10.02 * math.cos(lat) * math.sin(lon), 10.02 * math.sin(lat)))
    dot = L.cyl("punkt", 0.22, 0.05, loc=tuple(p), m=GLOW, verts=16); dot.parent = e
    dot.rotation_mode = "QUATERNION"; dot.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(p)
    if v in ("hook", "masse"):
        if v == "masse":
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=24, ring_count=12, location=tuple(p)); hump = bpy.context.active_object; L.setmat(hump, ghostmat("wasserberg", (0.3, 0.6, 1.0), 0.55, 2.0)); hump.parent = e
            hump.rotation_mode = "QUATERNION"; hump.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(p)
            def fh(f, u): K(hump, f, s=(0.9, 0.9, max(0.01, 0.6 * ease(seg(u, 0.25, 0.7)))))
            frames(fh)
        def fn(f, u): K(e, f, rot=(0, 0, math.radians(20) + u * 0.9))
        frames(fn)
        c, tg = cam((0, -42, 8), (0, 0, 0), 50 if v == "hook" else 60); path(c, tg, [(0, -42, 8), (0, -38, 7)], [(0, 0, 0), (0, 0, 0)])
    else:  # pol
        mk = L.cyl("polmarke", 0.12, 0.08, loc=(0, 0, 10.05), m=GLOW, verts=24); mk.parent = root
        def fn(f, u):
            K(e, f, rot=(0, 0, u * 0.6)); K(mk, f, loc=(lerp(0, 0.35, ease(seg(u, 0.3, 0.8))), 0, 10.05))
        frames(fn)
        top = Vector((0, -math.sin(tilt) * 10, math.cos(tilt) * 10))
        c, tg = cam(tuple(top + Vector((0.3, -5, 3.5))), tuple(top), 40); path(c, tg, [tuple(top + Vector((0.3, -5, 3.5))), tuple(top + Vector((0.1, -3.2, 2.2)))], [tuple(top), tuple(top)])
        sc.view_settings.exposure = 0.4

# ---------- Hintergrund / Thumbnails ----------
def s_bg():
    if VAR == "dunkel": sky(0.5, 300, 0.45, 2.4); sc.view_settings.exposure = 0.2
    else: sky(14, 200, 0.35, 3.2)
    terrain(); dam(); reservoir()
    cam((2600, -900, 300), (0, 0, 120), 30)

def s_thumb():
    if VAR == "a":   # Dämmerung, Mauer mit Strahlen von unten
        world_tal(1.5, 300, lights=True); jets(22, 118, 1.1)
        cam((900, -520, 75), (0, 40, 130), 22)
    elif VAR == "b":  # Luftbild: Mauer, See, Schleuse
        world_tal(6.0, 300, lights=True)
        cam((2300, -2300, 1250), (-200, 200, 120), 30)
    else:            # Erde mit Wasserberg
        s_erde_thumb()
def s_erde_thumb():
    studio(col=(0.0, 0.0, 0.002), floor=False)
    sunl = bpy.data.lights.new("sonne", "SUN"); sunl.energy = 4.0; so = L.link(bpy.data.objects.new("sonne", sunl)); so.rotation_euler = (0.9, 0.2, 0.9)
    e = earth(10.0); e.rotation_euler = (0.4, 0, math.radians(-110))
    cam((0, -34, 4), (0, 0, 0), 50)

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
