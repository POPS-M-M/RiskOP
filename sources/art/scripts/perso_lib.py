"""RISK OP — bibliothèque de modélisation des personnages 3D (style chibi des planches OPTC fournies par chef).

Principe : corps en « squelette + modificateur Peau » (skin) lissé, vêtements en volumes séparés un peu plus larges,
détails (visage, cheveux, accessoires) posés à la surface par lancer de rayons. Rendu EEVEE en ombrage « cel »
(Shader → RGB → rampe constante) + contour noir par coque inversée, pour rester proche du trait des sprites.
Repère : Z vers le haut, le personnage regarde vers -Y ; sa gauche est +X."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

TAU = math.tau
STYLE = {}          # STYLE['dessin'] = True : ombre teintée + hachures (version « dessinée »)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    return sc


def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c


def link(o, c=None):
    (c or bpy.context.scene.collection).objects.link(o); return o


# ------------------------------------------------------------------ matières « cel »
def lin(c):
    """couleur sRGB (comme lue sur la planche) → linéaire (ce qu'attend Blender)"""
    return tuple(((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c)


def toon(name, rgb, ombre=.62, clair=1.0, seuil=.5, brillant=None, interieur=None):
    """aplat de couleur + une ombre franche (2 tons), éventuellement un reflet net (brillant=(seuil, force))
    et une couleur différente pour la face intérieure (interieur=rgb, ex. doublure du manteau)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial')
    dif = N.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = N.new('ShaderNodeShaderToRGB'); L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW'); L.new(s2r.outputs['Color'], bw.inputs[0])
    rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'
    e = rp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (ombre, ombre, ombre, 1)
    e[1].position = seuil; e[1].color = (clair, clair, clair, 1)
    if brillant:
        x = e.new(brillant[0]); x.color = (brillant[1],) * 3 + (1,)
    L.new(bw.outputs[0], rp.inputs[0])
    base = N.new('ShaderNodeRGB'); base.outputs[0].default_value = lin(rgb) + (1,)
    if STYLE.get('dessin'):
        # ombre teintée (chaude) + hachures diagonales à l'écran dans la zone d'ombre, comme un trait de dessinateur
        t = STYLE.get('teinte_ombre', (1.0, .80, .86))
        e[0].color = (ombre * t[0], ombre * t[1], ombre * t[2], 1)
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, .75, 1.0)
        L.new(tc.outputs['Window'], mp.inputs['Vector'])
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
        wv.inputs['Scale'].default_value = STYLE.get('hachures', 95.0); L.new(mp.outputs[0], wv.inputs['Vector'])
        hr = N.new('ShaderNodeValToRGB'); hr.color_ramp.interpolation = 'CONSTANT'
        hr.color_ramp.elements[0].position = 0.0; hr.color_ramp.elements[0].color = (1, 1, 1, 1)
        hr.color_ramp.elements[1].position = .82; hr.color_ramp.elements[1].color = (.72, .72, .74, 1)
        L.new(wv.outputs['Fac'], hr.inputs[0])
        lim = N.new('ShaderNodeMath'); lim.operation = 'LESS_THAN'; lim.inputs[1].default_value = seuil * .72
        L.new(bw.outputs[0], lim.inputs[0])
        hm = N.new('ShaderNodeMix'); hm.data_type = 'RGBA'; L.new(lim.outputs[0], hm.inputs[0])
        L.new(rp.outputs['Color'], hm.inputs[6])
        hmm = N.new('ShaderNodeMix'); hmm.data_type = 'RGBA'; hmm.blend_type = 'MULTIPLY'; hmm.inputs[0].default_value = 1.0
        L.new(rp.outputs['Color'], hmm.inputs[6]); L.new(hr.outputs['Color'], hmm.inputs[7]); L.new(hmm.outputs[2], hm.inputs[7])
        rp_out = hm.outputs[2]
    else:
        rp_out = rp.outputs['Color']
    col = base.outputs[0]
    if interieur:
        geo = N.new('ShaderNodeNewGeometry'); ib = N.new('ShaderNodeRGB'); ib.outputs[0].default_value = lin(interieur) + (1,)
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        L.new(geo.outputs['Backfacing'], mx.inputs[0]); L.new(base.outputs[0], mx.inputs[6]); L.new(ib.outputs[0], mx.inputs[7])
        col = mx.outputs[2]
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    L.new(col, mul.inputs[6]); L.new(rp_out, mul.inputs[7])
    em = N.new('ShaderNodeEmission'); L.new(mul.outputs[2], em.inputs['Color'])
    L.new(em.outputs[0], out.inputs['Surface'])
    m.diffuse_color = tuple(rgb) + (1,)
    return m


def mat_contour():
    m = bpy.data.materials.get('P_Contour')
    if m: return m
    m = bpy.data.materials.new('P_Contour'); m.use_nodes = True
    N = m.node_tree.nodes
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (.035, .025, .03, 1)
    # la coque ne doit pas projeter d'ombre sur le personnage : transparente pour les rayons d'ombre
    lp = N.new('ShaderNodeLightPath'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    Lk = m.node_tree.links
    Lk.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); Lk.new(em.outputs[0], mx.inputs[1]); Lk.new(tr.outputs[0], mx.inputs[2])
    Lk.new(mx.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    m.use_backface_culling = True
    m.diffuse_color = (0, 0, 0, 1)
    return m


def contour(o, ep=.012):
    """trait noir : coque inversée (Solidify vers l'extérieur, normales retournées, faces arrière masquées)"""
    if not o.data.materials: o.data.materials.append(mat_contour())
    o.data.materials.append(mat_contour())
    s = o.modifiers.new('contour', 'SOLIDIFY')
    s.thickness = ep; s.offset = 1.0; s.use_flip_normals = True; s.use_rim = False
    s.material_offset = len(o.data.materials) - 1; s.use_quality_normals = True
    return o


def set_mat(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o


def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


# ------------------------------------------------------------------ volumes
def skin_body(name, pts, edges, radii, subdiv=None, root=0):
    """pts : liste de Vector ; radii : (rx, ry) par point → maillage lissé appliqué (plus de modificateur)"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], edges, [])
    o = link(bpy.data.objects.new(name, me))
    sk = o.modifiers.new('peau', 'SKIN'); sk.branch_smoothing = .6; sk.use_smooth_shade = True
    for i, r in enumerate(radii):
        v = me.skin_vertices[0].data[i]; v.radius = r if isinstance(r, (tuple, list)) else (r, r)
        v.use_root = (i == root)
    subdiv = STYLE.get('subdiv', 2) if subdiv is None else subdiv
    sd = o.modifiers.new('lisse', 'SUBSURF'); sd.levels = subdiv; sd.render_levels = subdiv
    return bake(o)


def bake(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    old = o.data; o.modifiers.clear(); o.data = me; bpy.data.meshes.remove(old)
    return smooth(o)


def ellipsoid(name, c, r, seg=32, rings=16, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = c; o.scale = r; o.rotation_euler = rot
    return smooth(o)


def apply_tf(o):
    o.data.transform(o.matrix_basis.copy()); o.matrix_basis = Matrix.Identity(4); return o


def tube(name, path, r0, r1=0.0, seg=10, rfun=None, cap=True, plat=1.0, epais=None):
    """tube effilé le long d'un chemin (liste de Vector) ; rfun(t) facultatif pour le profil.
    plat < 1 : section aplatie (lame de cheveux) ; epais = direction de l'épaisseur (ex. normale du crâne)"""
    bm = bmesh.new(); rings = []
    n = len(path)
    for i, p in enumerate(path):
        t = i / (n - 1)
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        if epais is not None:
            b = (Vector(epais) - d * Vector(epais).dot(d)); b = b.normalized() if b.length > 1e-5 else d.orthogonal().normalized()
            a = d.cross(b).normalized(); b = b * plat
        else:
            a = d.orthogonal().normalized(); b = d.cross(a).normalized() * plat
        r = rfun(t) if rfun else r0 + (r1 - r0) * t
        rings.append([bm.verts.new(p + (a * math.cos(k / seg * TAU) + b * math.sin(k / seg * TAU)) * max(r, 1e-4)) for k in range(seg)])
    for i in range(n - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    if cap:
        bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return smooth(link(bpy.data.objects.new(name, me)))


def join(name, objs):
    objs = [o for o in objs if o]
    if len(objs) == 1: objs[0].name = name; return objs[0]
    bm = bmesh.new(); mats = []
    for o in objs:
        me = o.data.copy(); me.transform(o.matrix_basis.copy())
        # remap des matières
        remap = []
        for m in o.data.materials:
            if m not in mats: mats.append(m)
            remap.append(mats.index(m))
        for p in me.polygons:
            p.material_index = remap[p.material_index] if remap else 0
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for o in objs: bpy.data.objects.remove(o)
    return smooth(link(bpy.data.objects.new(name, me)))


# ------------------------------------------------------------------ surface (lancers de rayons)
class Surf:
    def __init__(self, o):
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        self.bvh = BVHTree.FromObject(o, dg); self.mw = o.matrix_world.copy(); self.mi = self.mw.inverted()

    def hit(self, origin, direction):
        o = self.mi @ Vector(origin); d = (self.mi.to_3x3() @ Vector(direction)).normalized()
        loc, nor, i, dist = self.bvh.ray_cast(o, d)
        if loc is None: return None, None
        return self.mw @ loc, (self.mw.to_3x3() @ nor).normalized()

    def from_center(self, center, direction):
        """point de surface en partant de l'extérieur vers le centre (direction = sens extérieur)"""
        d = Vector(direction).normalized()
        return self.hit(Vector(center) + d * 5.0, -d)


def ring(name, surf, center, z_of, n=64, off=.01, h=.06, th=.03, axis_dir=None):
    """anneau (ceinture, bracelet, col) qui épouse la surface : z_of(angle) donne la hauteur locale"""
    bm = bmesh.new(); loops = []
    for k in range(n):
        a = k / n * TAU; d = Vector((math.cos(a), math.sin(a), 0))
        c = Vector(center); c.z = z_of(a)
        p, nor = surf.from_center(c, d)
        if p is None: p = c + d * .1
        loops.append((p + d * off, d))
    vs = []
    for (p, d) in loops:
        vs.append([bm.verts.new(p + Vector((0, 0, -h / 2))), bm.verts.new(p + Vector((0, 0, h / 2))),
                   bm.verts.new(p + d * th + Vector((0, 0, h / 2))), bm.verts.new(p + d * th + Vector((0, 0, -h / 2)))])
    for k in range(n):
        a, b = vs[k], vs[(k + 1) % n]
        for j in range(4):
            bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return smooth(link(bpy.data.objects.new(name, me)))


def place(o, p, nor, up=Vector((0, 0, 1)), depth=0.0):
    """oriente un objet (axe -Y local = sortant de la surface) au point p de normale nor"""
    z = up - nor * up.dot(nor)
    if z.length < 1e-4: z = Vector((0, 1, 0))
    z.normalize(); y = -nor; x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = p - nor * depth
    o.matrix_world = m @ Matrix.Diagonal(o.scale.to_4d()) if False else m
    return o


def fib_sphere(n):
    g = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; r = math.sqrt(1 - z * z); th = g * i
        yield Vector((r * math.cos(th), r * math.sin(th), z))


# ------------------------------------------------------------------ scène de rendu
def stage(fond=(1, 1, 1), sol=True):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    try: sc.eevee.taa_render_samples = 32
    except Exception: pass
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = bpy.data.worlds.new('P_monde'); w.use_nodes = True
    # fond blanc vu par la caméra, mais lumière ambiante faible pour garder l'ombre franche du style cel
    wn = w.node_tree.nodes; wl = w.node_tree.links
    bg = wn['Background']; bg.inputs[0].default_value = (.22, .22, .25, 1); bg.inputs[1].default_value = 1.0
    bg2 = wn.new('ShaderNodeBackground'); bg2.inputs[0].default_value = tuple(fond) + (1,)
    lp = wn.new('ShaderNodeLightPath'); mx = wn.new('ShaderNodeMixShader')
    wl.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); wl.new(bg.outputs[0], mx.inputs[1]); wl.new(bg2.outputs[0], mx.inputs[2])
    wl.new(mx.outputs[0], wn['World Output'].inputs[0])
    sc.world = w
    sun = bpy.data.objects.new('P_soleil', bpy.data.lights.new('P_soleil', 'SUN'))
    sun.data.energy = 3.0; sun.data.angle = .05
    sun.rotation_euler = (math.radians(52), 0, math.radians(-38)); link(sun)
    sc.render.film_transparent = False
    if sol:
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=.6, segments=48)
        me = bpy.data.meshes.new('P_ombre_sol'); bm.to_mesh(me); bm.free()
        o = link(bpy.data.objects.new('P_ombre_sol', me)); o.scale = (1, .55, 1); o.location.z = .002
        m = bpy.data.materials.new('P_ombre'); m.use_nodes = True
        N = m.node_tree.nodes; bsdf = N.get('Principled BSDF')
        if bsdf is None:
            for n in list(N): N.remove(n)
            out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); m.node_tree.links.new(em.outputs[0], out.inputs[0])
            em.inputs[0].default_value = (.7, .7, .72, 1)
        else:
            for n in list(N):
                if n.type != 'OUTPUT_MATERIAL': N.remove(n)
            em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.7, .7, .72, 1)
            m.node_tree.links.new(em.outputs[0], N['Material Output'].inputs[0])
        set_mat(o, m)
    return sc


def camera(name, az, el, dist, cible, lens=85, w=900, h=1200):
    sc = bpy.context.scene
    cam = bpy.data.objects.get(name) or link(bpy.data.objects.new(name, bpy.data.cameras.new(name)))
    cam.data.lens = lens
    a = math.radians(az); e = math.radians(el); c = Vector(cible)
    cam.location = c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    d = c - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam; sc.render.resolution_x = w; sc.render.resolution_y = h
    return cam


def render(path):
    sc = bpy.context.scene; sc.render.filepath = path; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ décalques « dessinés »
def decal(name, pts, cible, mat, off=.004, coupe=3, sens='Y'):
    """forme plate (liste de (x, z), ou (y, z) si sens='X') projetée sur la surface de l'objet cible"""
    bm = bmesh.new()
    if sens == 'Y': vs = [bm.verts.new((x, -3.0, z)) for (x, z) in pts]
    else: vs = [bm.verts.new((3.0 * sens_sgn(sens), y, z)) for (y, z) in pts]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f])
    if coupe: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=coupe, use_grid_fill=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    sw = o.modifiers.new('pose', 'SHRINKWRAP'); sw.target = cible; sw.wrap_method = 'PROJECT'
    sw.use_project_x = sens.endswith('X'); sw.use_project_y = sens == 'Y'
    sw.use_negative_direction = True; sw.use_positive_direction = True; sw.offset = off
    bake(o)
    # sommets que la projection n'a pas posés sur la surface (restés sur le plan de départ) : supprimés
    bm = bmesh.new(); bm.from_mesh(o.data)
    loin = [v for v in bm.verts if (abs(v.co.y) > 2.0 if sens == 'Y' else abs(v.co.x) > 2.0)]
    if loin: bmesh.ops.delete(bm, geom=loin, context='VERTS')
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = False
    return set_mat(o, mat)


def sens_sgn(s): return -1.0 if s.startswith('-') else 1.0


def trait(pts, w0, w1=None, w_mid=None):
    """contour d'un trait de pinceau le long d'une polyligne 2D : épaisseur w0 → (w_mid) → w1, bouts pointus"""
    w1 = w0 if w1 is None else w1
    P = [Vector((x, z)) for (x, z) in pts]; n = len(P); g = []; d_ = []
    for i in range(n):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); nn = Vector((-d.y, d.x))
        t = i / (n - 1); w = (w0 + (w1 - w0) * t) if w_mid is None else (w0 + (w_mid - w0) * t * 2 if t < .5 else w_mid + (w1 - w_mid) * (t - .5) * 2)
        w *= min(1.0, 4 * t + .15, 4 * (1 - t) + .15)
        g.append(P[i] + nn * w / 2); d_.append(P[i] - nn * w / 2)
    return [tuple(v) for v in g + list(reversed(d_))]


def poly_ell(cx, cz, rx, rz, n=20, rot=0.0):
    out = []
    for k in range(n):
        a = k / n * TAU; x = rx * math.cos(a); z = rz * math.sin(a)
        out.append((cx + x * math.cos(rot) - z * math.sin(rot), cz + x * math.sin(rot) + z * math.cos(rot)))
    return out


def freestyle(exclure=None, epais=2.2):
    """traits d'encre : silhouettes, plis, bords, changements de matière, épaisseur « calligraphique »"""
    sc = bpy.context.scene; sc.render.use_freestyle = True
    sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 1.0
    vl = sc.view_layers[0]; vl.use_freestyle = True
    fs = vl.freestyle_settings; fs.crease_angle = math.radians(128)
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('encre')
    ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
    ls.select_by_edge_types = True
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
    ls.select_material_boundary = True; ls.select_external_contour = True; ls.select_contour = True
    if exclure is not None:
        ls.select_by_collection = True; ls.collection = exclure; ls.collection_negation = 'EXCLUSIVE'
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('encre')
    st = ls.linestyle; st.color = (.04, .03, .035); st.thickness = epais; st.caps = 'ROUND'
    st.chaining = 'PLAIN'; st.use_same_object = True
    cal = st.thickness_modifiers.new('pinceau', 'CALLIGRAPHY'); cal.orientation = 40; cal.thickness_min = epais * .45; cal.thickness_max = epais * 1.6
    return ls
