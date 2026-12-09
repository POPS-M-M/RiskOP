"""RISK OP — icônes de la barre d'actions (Ville, Armée, Commandant, Carte, Diplomatie, Fin du tour), modélisées et rendues dans Blender
en style animé (aplat 2 tons + trait d'encre), fond transparent, pour l'interface inspirée de l'image de référence de l'utilisateur.
Objets génériques seulement : aucun personnage, logo, emblème ni navire identifiable. Formes et couleurs : [I].
Usage dans le Blender de l'utilisateur : import ui_icones as U; U.lancer(dossier_sortie)  (scène séparée « RK_UI_Icones »)."""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

SC = 'RK_UI_Icones'
COL = {
    'mur': (.96, .90, .76), 'toit_r': (.80, .20, .16), 'toit_b': (.22, .36, .66), 'bois': (.50, .30, .14), 'bois2': (.34, .19, .08),
    'pierre': (.70, .68, .64), 'acier': (.82, .86, .92), 'or': (.98, .74, .18), 'cuir': (.36, .18, .10), 'noir': (.10, .09, .10),
    'parch': (.97, .88, .66), 'rouge': (.78, .10, .10), 'vert': (.36, .66, .30), 'sable': (.98, .78, .36), 'verre': (.70, .88, .98),
    'feutre': (.16, .13, .14), 'plume': (.97, .97, .95), 'bleu': (.24, .55, .85),
}


# ---------- matériaux ----------
def mat_toon(nom, c):
    m = bpy.data.materials.get('UI_' + nom)
    if m: return m
    m = bpy.data.materials.new('UI_' + nom); m.use_nodes = True
    T = m.node_tree; N = T.nodes; L = T.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); dif = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB')
    ramp = N.new('ShaderNodeValToRGB'); mul = N.new('ShaderNodeMix'); emi = N.new('ShaderNodeEmission')
    mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = (.58, .52, .78, 1)      # ombre teintée violette
    cr.elements[1].position = .30; cr.elements[1].color = (1, 1, 1, 1)
    e = cr.elements.new(.80); e.color = (1.12, 1.10, 1.04, 1)                       # reflet léger
    mul.inputs[7].default_value = (*c, 1)
    L.new(dif.outputs[0], s2r.inputs[0]); L.new(s2r.outputs[0], ramp.inputs[0]); L.new(ramp.outputs[0], mul.inputs[6])
    L.new(mul.outputs[2], emi.inputs[0]); L.new(emi.outputs[0], out.inputs[0])
    return m


def mat_trait():
    m = bpy.data.materials.get('UI_Trait')
    if m: return m
    m = bpy.data.materials.new('UI_Trait'); m.use_nodes = True; m.use_backface_culling = True
    N = m.node_tree.nodes; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission')
    e.inputs[0].default_value = (.06, .04, .03, 1); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m


def fin(o, col, ep=.035):
    o.data.materials.clear(); o.data.materials.append(mat_toon(col, COL[col])); o.data.materials.append(mat_trait())
    md = o.modifiers.new('trait', 'SOLIDIFY'); md.thickness = ep; md.offset = 1; md.use_flip_normals = True; md.material_offset = 1
    for p in o.data.polygons: p.use_smooth = False
    return o


def _lier(o, coll):
    coll.objects.link(o); return o


# ---------- primitives (bmesh, sans opérateurs : rien ne dépend du contexte de la fenêtre) ----------
def obj(nom, bm, coll, col, ep=.035, lisse=False):
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nom, me); _lier(o, coll); fin(o, col, ep)
    if lisse:
        for p in me.polygons: p.use_smooth = True
    return o


def boite(nom, coll, col, sx, sy, sz, loc=(0, 0, 0), rot=(0, 0, 0), ep=.035):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    o = obj(nom, bm, coll, col, ep); o.location = loc; o.rotation_euler = rot; return o


def cyl(nom, coll, col, r1, r2, h, loc=(0, 0, 0), rot=(0, 0, 0), n=24, ep=.035, lisse=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=h)
    o = obj(nom, bm, coll, col, ep, lisse); o.location = loc; o.rotation_euler = rot; return o


def sphere(nom, coll, col, r, loc=(0, 0, 0), sc=(1, 1, 1), ep=.03):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r)
    bmesh.ops.scale(bm, vec=sc, verts=bm.verts)
    o = obj(nom, bm, coll, col, ep, True); o.location = loc; return o


def toit(nom, coll, col, sx, sy, h, loc, rotz=0):
    """toit à deux pans (prisme)"""
    bm = bmesh.new(); a, b = sx / 2, sy / 2
    v = [bm.verts.new(p) for p in [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, 0, h), (a, 0, h)]]
    for f in [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]: bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj(nom, bm, coll, col); o.location = loc; o.rotation_euler = (0, 0, rotz); return o


# ---------- icônes ----------
def ic_ville(C):
    boite('socle', C, 'vert', 3.0, 2.4, .25, (0, 0, -.12))
    for i, (x, y, w, d, h, tc) in enumerate([(-.75, .25, 1.0, .9, .9, 'toit_r'), (.55, -.35, .9, .8, .75, 'toit_b'), (.65, .7, .7, .7, .6, 'toit_r')]):
        boite('maison%d' % i, C, 'mur', w, d, h, (x, y, h / 2))
        toit('toit%d' % i, C, tc, w * 1.12, d * 1.15, .55, (x, y, h))
        boite('porte%d' % i, C, 'bois2', .2, .04, .36, (x, y - d / 2 - .01, .18), ep=.02)
        for k in (-1, 1): boite('fen%d%d' % (i, k), C, 'bleu', .16, .04, .16, (x + k * w * .27, y - d / 2 - .01, h * .62), ep=.02)
    cyl('tour', C, 'pierre', .34, .34, 1.9, (-.05, -.55, .95), n=16)
    cyl('tour_t', C, 'toit_b', .46, 0, .8, (-.05, -.55, 2.3), n=16)
    cyl('mat', C, 'bois2', .03, .03, .6, (-.05, -.55, 2.95), n=8)
    boite('drap', C, 'rouge', .34, .02, .2, (.13, -.55, 3.12), ep=.015)
    return 4.2


def _sabre(C, nom, ang):
    piv = bpy.data.objects.new(nom, None); C.objects.link(piv)
    bm = bmesh.new(); L, w = 3.0, .2
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2 + .05, L * .55), (w * .35, L * .92), (-w / 2 + .02, L), (-w / 2 - .02, L * .55)]
    vs = [bm.verts.new((x, -.025, y)) for x, y in pts] + [bm.verts.new((x, .025, y)) for x, y in pts]
    n = len(pts); bm.faces.new(vs[:n]); bm.faces.new(list(reversed(vs[n:])))
    for i in range(n): bm.faces.new([vs[i], vs[(i + 1) % n], vs[n + (i + 1) % n], vs[n + i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lame = obj(nom + '_lame', bm, C, 'acier', .03); lame.parent = piv
    for o in [boite(nom + '_garde', C, 'or', .75, .14, .12, (0, 0, -.02)), cyl(nom + '_poign', C, 'cuir', .08, .08, .8, (0, 0, -.45), n=12),
              sphere(nom + '_pom', C, 'or', .13, (0, 0, -.9))]:
        o.parent = piv
    piv.location = (0, 0, 0); piv.rotation_euler = (0, ang, 0)
    return piv


def ic_armee(C):
    a = _sabre(C, 'sabre_g', math.radians(36)); a.location = (-.95, 0, -.5)
    b = _sabre(C, 'sabre_d', math.radians(-36)); b.location = (.95, .14, -.5)
    return 3.6


def ic_commandant(C):
    """tricorne de capitaine générique (aucun chapeau de personnage)"""
    bm = bmesh.new(); R = 1.55; NR, NA = 10, 48
    rows = []
    for i in range(NR + 1):
        r = .55 + (R - .55) * i / NR; row = []
        for j in range(NA):
            t = 2 * math.pi * j / NA; lift = max(0.0, math.cos(3 * t)) ** 1.5 * .95 * ((r - .55) / (R - .55)) ** 1.6
            row.append(bm.verts.new((r * math.cos(t), r * math.sin(t), lift)))
        rows.append(row)
    for i in range(NR):
        for j in range(NA): bm.faces.new([rows[i][j], rows[i][(j + 1) % NA], rows[i + 1][(j + 1) % NA], rows[i + 1][j]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.06)
    o = obj('bord', bm, C, 'feutre', .035, True); o.rotation_euler = (0, 0, math.radians(-30))
    cyl('calotte', C, 'feutre', .62, .5, .7, (0, 0, .33), n=32)
    sphere('dome', C, 'feutre', .5, (0, 0, .68), (1, 1, .55))
    cyl('galon', C, 'or', .635, .62, .14, (0, 0, .1), n=32, ep=.02)
    p = sphere('plume', C, 'plume', .5, (.55, .2, .75), (1.5, .32, .1)); p.rotation_euler = (math.radians(70), math.radians(-20), math.radians(-60))
    sphere('crane', C, 'plume', .17, (0, -.6, .42), (1, .5, 1.05))
    return 3.4


def _img_carte(nom, w=256, h=192):
    im = bpy.data.images.get(nom) or bpy.data.images.new(nom, w, h)
    import random
    rnd = random.Random(7); px = []
    iles = [(rnd.uniform(.15, .85) * w, rnd.uniform(.2, .8) * h, rnd.uniform(14, 30)) for _ in range(6)]
    for y in range(h):
        for x in range(w):
            c = (.93, .82, .58)
            for (cx, cy, r) in iles:
                d = math.hypot(x - cx, y - cy)
                if d < r: c = (.52, .70, .38) if d < r * .8 else (.86, .72, .42)
            if abs((x - w * .7) - (y - h * .35)) < 3 and abs(x - w * .7) < 10 or abs((x - w * .7) + (y - h * .35)) < 3 and abs(x - w * .7) < 10:
                c = (.75, .08, .06)
            if (x // 6 + y // 6) % 2 == 0 and abs(y - (h * .35 + (x - w * .2) * .0)) < 1.2 and w * .2 < x < w * .66: c = (.55, .1, .08)
            px += [*c, 1.0]
    im.pixels = px; im.pack()
    return im


def ic_carte(C):
    bm = bmesh.new(); W, H, NX = 3.0, 2.1, 24
    vs = []
    for i in range(NX + 1):
        x = -W / 2 + W * i / NX; z = .03 * math.sin(i / NX * math.pi * 2)
        vs.append((bm.verts.new((x, -H / 2, z)), bm.verts.new((x, H / 2, z))))
    for i in range(NX): bm.faces.new([vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]])
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = ((l.vert.co.x + W / 2) / W, (l.vert.co.y + H / 2) / H)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.02)
    o = obj('feuille', bm, C, 'parch', .03)
    m = mat_toon('parch_carte', COL['parch']).copy(); m.name = 'UI_carte_img'
    T = m.node_tree; tex = T.nodes.new('ShaderNodeTexImage'); tex.image = _img_carte('UI_carte_tex'); tex.interpolation = 'Closest'
    mix = [n for n in T.nodes if n.bl_idname == 'ShaderNodeMix'][0]; T.links.new(tex.outputs[0], mix.inputs[7])
    o.data.materials[0] = m
    for k, x in enumerate((-W / 2 - .12, W / 2 + .12)):
        cyl('rouleau%d' % k, C, 'parch', .2, .2, H + .3, (x, 0, .1), (math.pi / 2, 0, 0), n=20)
        for s in (-1, 1): cyl('bout%d%d' % (k, s), C, 'bois2', .11, .11, .16, (x, s * (H / 2 + .23), .1), (math.pi / 2, 0, 0), n=12)
    return 3.9


def ic_diplomatie(C):
    """parchemin roulé, ruban et sceau de cire, plume d'écriture : génériques"""
    cyl('rouleau', C, 'parch', .45, .45, 2.6, (0, 0, .45), (0, math.pi / 2, math.radians(15)), n=28)
    boite('feuille', C, 'parch', 2.2, 1.3, .04, (.05, -.75, .02), (0, 0, math.radians(15)))
    cyl('ruban', C, 'rouge', .48, .48, .22, (0, 0, .45), (0, math.pi / 2, math.radians(15)), n=28, ep=.02)
    cyl('sceau', C, 'rouge', .34, .34, .1, (.18, -.55, .55), (math.radians(80), 0, math.radians(15)), n=20)
    boite('sceau_m', C, 'toit_r', .22, .04, .22, (.18, -.61, .55), (0, 0, math.radians(15)), ep=.015)
    p = sphere('plume', C, 'plume', .45, (-1.0, -1.05, .2), (1.6, .25, .06)); p.rotation_euler = (math.radians(10), math.radians(-15), math.radians(-30))
    cyl('tige', C, 'bois2', .025, .01, 1.3, (-.45, -1.3, .12), (0, math.radians(80), math.radians(-30)), n=8, ep=.01)
    return 3.4


def ic_fin(C):
    """sablier"""
    for z in (0, 2.6): cyl('plateau%d' % z, C, 'bois', .95, .95, .22, (0, 0, z), n=28)
    for k in range(3):
        t = 2 * math.pi * k / 3 + .4; cyl('mont%d' % k, C, 'bois2', .07, .07, 2.4, (.78 * math.cos(t), .78 * math.sin(t), 1.3), n=10)
    cyl('verre_h', C, 'verre', .66, .08, 1.15, (0, 0, 1.87), n=28); cyl('verre_b', C, 'verre', .08, .66, 1.15, (0, 0, .73), n=28)
    cyl('sable_b', C, 'sable', .6, .3, .45, (0, 0, .35), n=28, ep=.0); cyl('sable_h', C, 'sable', .38, .08, .4, (0, 0, 1.5), n=28, ep=.0)
    cyl('filet', C, 'sable', .03, .03, .9, (0, 0, .95), n=8, ep=.0)
    return 3.6


ICONES = [('ville', ic_ville), ('armee', ic_armee), ('commandant', ic_commandant), ('carte', ic_carte), ('diplomatie', ic_diplomatie), ('fin', ic_fin)]


def scene():
    s = bpy.data.scenes.get(SC) or bpy.data.scenes.new(SC)
    try: s.render.engine = 'BLENDER_EEVEE'
    except TypeError: s.render.engine = 'BLENDER_EEVEE_NEXT'
    s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 384; s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
    s.view_settings.view_transform = 'Standard'
    try: s.eevee.taa_render_samples = 32
    except Exception: pass
    if not s.world: s.world = bpy.data.worlds.new('UI_Monde')
    return s


def preparer(nom):
    """vide la scène et construit l'icône `nom` ; renvoie la scène"""
    s = scene()
    for o in list(s.collection.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(s.collection.children): bpy.data.collections.remove(c)
    C = bpy.data.collections.new('UI_' + nom); s.collection.children.link(C)
    taille = dict(ICONES)[nom](C)
    cam = bpy.data.cameras.new('UI_cam'); cam.type = 'ORTHO'; cam.ortho_scale = taille
    co = bpy.data.objects.new('UI_cam', cam); C.objects.link(co)
    # centre de la boîte englobante
    pts = [o.matrix_world @ Vector(v) for o in C.all_objects if o.type == 'MESH' for v in o.bound_box]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(v) for o in C.all_objects if o.type == 'MESH' for v in o.bound_box]
    ctr = sum(pts, Vector()) / max(1, len(pts))
    d = Vector((0, -1, .72)).normalized() * 12; d.rotate(Matrix.Rotation(math.radians(-28), 3, 'Z'))
    co.location = ctr + d; co.rotation_euler = (ctr - co.location).to_track_quat('-Z', 'Y').to_euler()
    s.camera = co
    sun = bpy.data.lights.new('UI_soleil', 'SUN'); sun.energy = 4.0; sun.angle = math.radians(8)
    so = bpy.data.objects.new('UI_soleil', sun); C.objects.link(so); so.rotation_euler = (math.radians(42), math.radians(18), math.radians(-35))
    w = s.world; w.use_nodes = True
    bg = [n for n in w.node_tree.nodes if n.bl_idname == 'ShaderNodeBackground']
    if bg: bg[0].inputs[0].default_value = (.55, .55, .6, 1); bg[0].inputs[1].default_value = .6
    return s


def rendre(nom, dossier):
    s = preparer(nom); os.makedirs(dossier, exist_ok=True)
    s.render.filepath = os.path.join(dossier, nom + '.png')
    bpy.ops.render.render(write_still=True, scene=s.name)
    return s.render.filepath


def lancer(dossier, montrer=True):
    """rend les 6 icônes, une par pas de minuterie (Blender reste réactif) ; marqueur FINI dans le dossier"""
    file = [n for n, _ in ICONES]
    try: os.remove(os.path.join(dossier, 'FINI'))
    except OSError: pass
    if montrer:
        try: bpy.context.window.scene = scene()
        except Exception: pass

    def pas():
        if not file:
            open(os.path.join(dossier, 'FINI'), 'w').write('ok'); return None
        n = file.pop(0)
        try: rendre(n, dossier)
        except Exception as e: open(os.path.join(dossier, 'ERREUR_' + n), 'w').write(repr(e))
        return .3
    bpy.app.timers.register(pas, first_interval=.2)
