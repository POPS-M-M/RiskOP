"""RISK OP — icônes de la barre d'actions, version 2 (09/12/2026, demande : « style plus propre, pro, animé japonais, univers proche de One Piece »).
Modélisées et rendues dans le Blender de l'utilisateur : formes lissées (biseaux, subdivision), ombrage animé en 3 tons (ombre teintée,
ton moyen, reflet), liseré de lumière, reflets francs sur le métal, trait d'encre (coque inversée + Freestyle pour les plis), fond transparent.
Objets génériques seulement : aucun personnage, logo, emblème ni navire identifiable (la tête de mort du tricorne est un crâne générique). [I]
Usage : import ui_icones2 as U; U.lancer(dossier)  — scène séparée « RK_UI_Icones2 », une icône par pas de minuterie."""
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Matrix

SC = 'RK_UI_Icones2'
TAILLE = 512


def lin(c): return tuple(((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92 for v in c)


# couleurs écrites en sRGB : (base, ombre teintée, reflet) [I]
PAL = {
    'mur': ((.98, .93, .80), (.78, .66, .62), (1, .99, .94)), 'mur2': ((.93, .80, .62), (.70, .52, .48), (1, .92, .80)),
    'toit_r': ((.86, .22, .16), (.52, .08, .16), (1, .48, .36)), 'toit_o': ((.95, .50, .16), (.66, .22, .14), (1, .74, .40)),
    'toit_b': ((.20, .45, .86), (.12, .20, .52), (.48, .72, 1)), 'bois': ((.62, .38, .18), (.36, .18, .12), (.84, .58, .32)),
    'bois2': ((.40, .22, .10), (.22, .10, .08), (.60, .38, .20)), 'pierre': ((.78, .76, .72), (.48, .46, .56), (.95, .94, .90)),
    'roche': ((.62, .50, .40), (.36, .26, .30), (.80, .68, .54)), 'herbe': ((.40, .76, .30), (.16, .44, .28), (.66, .92, .42)),
    'feuille': ((.24, .64, .26), (.08, .34, .24), (.50, .86, .36)), 'acier': ((.80, .86, .94), (.42, .48, .64), (1, 1, 1)),
    'or': ((1.0, .78, .20), (.72, .40, .10), (1, .97, .70)), 'cuir': ((.42, .20, .12), (.22, .08, .08), (.62, .34, .20)),
    'noir': ((.16, .14, .18), (.06, .05, .09), (.34, .32, .40)), 'feutre': ((.20, .17, .22), (.08, .06, .12), (.40, .36, .46)),
    'os': ((.98, .96, .90), (.70, .66, .72), (1, 1, 1)), 'rouge': ((.86, .12, .12), (.50, .04, .12), (1, .45, .38)),
    'parch': ((.98, .90, .68), (.78, .60, .46), (1, .98, .86)), 'peau': ((1.0, .80, .62), (.84, .52, .44), (1, .92, .80)),
    'bleu': ((.18, .40, .82), (.08, .16, .46), (.46, .68, 1)), 'blanc': ((.98, .98, .97), (.68, .70, .82), (1, 1, 1)),
    'sable': ((1.0, .80, .36), (.80, .52, .24), (1, .94, .62)), 'verre': ((.74, .90, 1.0), (.46, .62, .86), (1, 1, 1)),
    'vitre': ((.46, .74, .96), (.22, .40, .70), (.86, .96, 1)),
}
METAL = {'acier', 'or', 'verre', 'vitre'}


# ---------- matériaux ----------
def _ramp(T, a, b, pos):
    r = T.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0; cr.elements[0].color = (0, 0, 0, 1); cr.elements[1].position = pos; cr.elements[1].color = (1, 1, 1, 1)
    T.links.new(a, r.inputs[0]); return r.outputs[0]


def _mix(T, fac, a, b, mode='MIX'):
    m = T.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = mode
    T.links.new(fac, m.inputs[0]) if not isinstance(fac, (int, float)) else m.inputs.__getitem__(0).__setattr__('default_value', fac)
    for i, v in ((6, a), (7, b)):
        if isinstance(v, tuple): m.inputs[i].default_value = (*v, 1)
        else: T.links.new(v, m.inputs[i])
    return m.outputs[2]


def mat(nom, img=None):
    key = 'U2_' + nom + ('_' + img.name if img else ''); m = bpy.data.materials.get(key)
    if m: return m
    base, omb, ref = (lin(c) for c in PAL[nom])
    m = bpy.data.materials.new(key); m.use_nodes = True; T = m.node_tree; N = T.nodes; N.clear()
    if img:
        tx = N.new('ShaderNodeTexImage'); tx.image = img; base = tx.outputs[0]
        omb = _mix(T, 1.0, tx.outputs[0], (.70, .58, .78), 'MULTIPLY'); ref = _mix(T, .3, tx.outputs[0], (1, 1, .95))
    out = N.new('ShaderNodeOutputMaterial'); dif = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB')
    T.links.new(dif.outputs[0], s2r.inputs[0])
    lum = s2r.outputs[0]
    f1 = _ramp(T, lum, None, .30); f2 = _ramp(T, lum, None, .88)
    col = _mix(T, f1, omb, base); col = _mix(T, f2, col, ref)
    # liseré de lumière sur les bords tournés vers le soleil [I]
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .22
    rim = _ramp(T, lw.outputs[1], None, .62); rimf = N.new('ShaderNodeMath'); rimf.operation = 'MULTIPLY'
    T.links.new(rim, rimf.inputs[0]); T.links.new(f1, rimf.inputs[1])
    rf = N.new('ShaderNodeMath'); rf.operation = 'MULTIPLY'; T.links.new(rimf.outputs[0], rf.inputs[0]); rf.inputs[1].default_value = .55
    col = _mix(T, rf.outputs[0], col, ref)
    if nom in METAL:
        gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .18; s2 = N.new('ShaderNodeShaderToRGB')
        T.links.new(gl.outputs[0], s2.inputs[0]); sp = _ramp(T, s2.outputs[0], None, .55)
        col = _mix(T, sp, col, (1, 1, 1))
    emi = N.new('ShaderNodeEmission'); T.links.new(col, emi.inputs[0])
    if nom == 'verre':
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .1
        T.links.new(tr.outputs[0], mx.inputs[1]); T.links.new(emi.outputs[0], mx.inputs[2]); T.links.new(mx.outputs[0], out.inputs[0])
        for a, v in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
            try: setattr(m, a, v)
            except Exception: pass
    else:
        T.links.new(emi.outputs[0], out.inputs[0])
    return m


def mat_trait():
    m = bpy.data.materials.get('U2_Trait')
    if m: return m
    m = bpy.data.materials.new('U2_Trait'); m.use_nodes = True; m.use_backface_culling = True
    N = m.node_tree.nodes; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission')
    e.inputs[0].default_value = (.035, .02, .025, 1); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m


# ---------- objets ----------
def obj(nom, bm, C, col, ep=.04, bev=0.0, sub=0, lisse=True, trait=True):
    me = bpy.data.meshes.new(nom); bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nom, me); C.objects.link(o)
    me.materials.append(mat(col)); me.materials.append(mat_trait())
    for p in me.polygons: p.use_smooth = lisse
    if bev:
        b = o.modifiers.new('biseau', 'BEVEL'); b.width = bev; b.segments = 2; b.limit_method = 'ANGLE'; b.harden_normals = False
    if sub:
        s = o.modifiers.new('lisse', 'SUBSURF'); s.levels = sub; s.render_levels = sub
    if trait and ep > 0:
        md = o.modifiers.new('trait', 'SOLIDIFY'); md.thickness = ep; md.offset = 1; md.use_flip_normals = True; md.material_offset = 1; md.use_rim = False
    return o


def boite(nom, C, col, sx, sy, sz, loc=(0, 0, 0), rot=(0, 0, 0), bev=.035, ep=.04):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    o = obj(nom, bm, C, col, ep, bev, lisse=False); o.location = loc; o.rotation_euler = rot; return o


def tour(nom, C, col, prof, loc=(0, 0, 0), rot=(0, 0, 0), n=40, ep=.04, sub=0):
    """volume de révolution : prof = [(rayon, z), …] de bas en haut"""
    bm = bmesh.new(); rings = []
    for (r, z) in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z)) for j in range(n)])
    for a, b in zip(rings, rings[1:]):
        for j in range(n): bm.faces.new([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])
    if prof[0][0] > 1e-4: bm.faces.new(list(reversed(rings[0])))
    if prof[-1][0] > 1e-4: bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj(nom, bm, C, col, ep, sub=sub); o.location = loc; o.rotation_euler = rot; return o


def sphere(nom, C, col, r, loc=(0, 0, 0), sc=(1, 1, 1), rot=(0, 0, 0), ep=.035):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=r); bmesh.ops.scale(bm, vec=sc, verts=bm.verts)
    o = obj(nom, bm, C, col, ep); o.location = loc; o.rotation_euler = rot; return o


def tube(nom, C, col, pts, r, n=16, ep=.03, sc=(1, 1)):
    """tube le long d'une ligne de points ; r : rayon ou liste de rayons ; sc : aplatissement de la section"""
    pts = [Vector(p) for p in pts]; R = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    bm = bmesh.new(); rings = []; a = None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if a is None:   # premier repère, puis transport parallèle (pas de torsion)
            up = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0)); a = t.cross(up).normalized()
        else:
            a = (a - t * a.dot(t)).normalized()
        b = t.cross(a).normalized()
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * j / n) * sc[0] + b * math.sin(2 * math.pi * j / n) * sc[1]) * R[i]) for j in range(n)])
    for x, y in zip(rings, rings[1:]):
        for j in range(n): bm.faces.new([x[j], x[(j + 1) % n], y[(j + 1) % n], y[j]])
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(nom, bm, C, col, ep)


def toit(nom, C, col, sx, sy, h, loc, rotz=0, deb=.12):
    """toit à deux pans avec débord"""
    bm = bmesh.new(); a, b = sx / 2 + deb, sy / 2 + deb
    v = [bm.verts.new(p) for p in [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, 0, h), (a, 0, h)]]
    for f in [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]: bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.solidify(bm, geom=[f for f in bm.faces], thickness=.07)
    o = obj(nom, bm, C, col, .04, lisse=False); o.location = loc; o.rotation_euler = (0, 0, rotz); return o


def pyramide(nom, C, col, s, h, loc, n=4, ep=.04):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=s, radius2=0, depth=h)
    o = obj(nom, bm, C, col, ep, lisse=False); o.location = loc; o.rotation_euler = (0, 0, math.pi / n); return o


def arbre(C, k, x, y, z, s=1.0):
    tube('tronc%d' % k, C, 'bois2', [(x, y, z), (x, y, z + .38 * s)], .06 * s, n=8)
    for i, (dx, dy, dz, r) in enumerate([(0, 0, .55, .30), (.13, .05, .42, .22), (-.12, -.04, .44, .22), (0, 0, .78, .20)]):
        sphere('feuil%d_%d' % (k, i), C, 'feuille', r * s, (x + dx * s, y + dy * s, z + dz * s), ep=.03)


# ---------- icônes ----------
def ic_ville(C):
    tour('ile', C, 'roche', [(0, -.62), (1.05, -.6), (1.5, -.36), (1.68, -.12), (1.7, 0)], n=48)
    tour('pre', C, 'herbe', [(1.74, -.02), (1.74, .06), (0, .1)], n=48, ep=.03)
    # hôtel de ville avec tour de l'horloge
    boite('hdv', C, 'mur', 1.15, .8, .78, (0, .2, .5))
    toit('hdv_t', C, 'toit_r', 1.15, .8, .42, (0, .2, .89))
    boite('tour', C, 'mur', .44, .44, 1.45, (0, -.08, .82), bev=.03)
    boite('tour_c', C, 'pierre', .52, .52, .12, (0, -.08, 1.58), bev=.02)
    pyramide('tour_t', C, 'toit_b', .42, .62, (0, -.08, 1.95))
    tour('cadran', C, 'blanc', [(0, 0), (.14, 0), (.14, .03), (0, .03)], (0, -.31, 1.3), (math.pi / 2, 0, 0), n=28, ep=.02)
    tour('cadran_or', C, 'or', [(.14, -.005), (.17, -.005), (.17, .035), (.14, .035)], (0, -.31, 1.3), (math.pi / 2, 0, 0), n=28, ep=.015)
    tube('mat', C, 'bois2', [(0, -.08, 2.2), (0, -.08, 2.65)], .025, n=8, ep=.012)
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(0, 0, 0), (.36, 0, -.06), (.34, 0, -.2), (0, 0, -.22)]]; bm.faces.new(vs)
    d = obj('drapeau', bm, C, 'rouge', .015, lisse=False); d.location = (.02, -.08, 2.63)
    boite('porte', C, 'bois2', .26, .05, .38, (0, -.31, .29), bev=.02, ep=.02)
    for i, x in enumerate((-.36, .36)):
        boite('fen%d' % i, C, 'vitre', .17, .05, .2, (x, -.21, .62), bev=.015, ep=.02)
    # maisons
    for i, (x, y, w, d_, h, tc, rz) in enumerate([(-1.0, .05, .62, .6, .5, 'toit_o', .25), (.98, .15, .6, .58, .55, 'toit_r', -.3), (-.55, .92, .55, .5, .42, 'toit_b', .1), (.62, .92, .5, .5, .4, 'toit_o', -.15)]):
        boite('m%d' % i, C, 'mur2' if i % 2 else 'mur', w, d_, h, (x, y, h / 2 + .08), (0, 0, rz))
        toit('m%d_t' % i, C, tc, w, d_, .32, (x, y, h + .08), rz, deb=.08)
        boite('m%d_f' % i, C, 'vitre', .13, .05, .14, (x + math.sin(rz) * .0, y - d_ / 2 - .01, h * .62 + .08), (0, 0, rz), bev=.01, ep=.015)
    boite('chem', C, 'pierre', .1, .1, .3, (-1.1, .15, .78), bev=.01, ep=.02)
    for k, (x, y, s) in enumerate([(1.3, -.65, 1), (-1.35, -.55, .9), (1.45, .55, .8), (-1.45, .6, .85)]): arbre(C, k, x, y, .08, s)
    tube('chemin', C, 'sable', [(0, -.35, .09), (.1, -.9, .09), (.0, -1.55, .09)], .14, n=12, ep=.0, sc=(1, .15))
    return (0, 0, .9), 4.3


def _sabre(C, nom, M):
    """sabre d'abordage courbe : lame (fil + dos), garde-coquille dorée, poignée de cuir, pommeau"""
    L = 3.0; bm = bmesh.new(); N = 24; top, bot = [], []
    for i in range(N + 1):
        u = i / N; x = .16 * u * u * L * .35; z = u * L
        w = .26 * (1 - .55 * u) if u < .93 else .26 * .45 * (1 - (u - .93) / .07 * .95)
        top.append((x - w * .3, z)); bot.append((x + w * .7, z + (0 if u < .93 else (u - .93) * -.6)))
    prof = top + list(reversed(bot))
    f = [bm.verts.new((px, -.03, pz)) for px, pz in prof]; b = [bm.verts.new((px, .03, pz)) for px, pz in prof]
    n = len(prof); bm.faces.new(f); bm.faces.new(list(reversed(b)))
    for i in range(n): bm.faces.new([f[i], f[(i + 1) % n], b[(i + 1) % n], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts = [obj(nom + '_lame', bm, C, 'acier', .03, lisse=False)]
    parts.append(tube(nom + '_fil', C, 'blanc', [(-.06, 0, .1), (-.03, 0, L * .6)], .012, n=6, ep=0))
    parts.append(tube(nom + '_garde', C, 'or', [(-.32, 0, .02), (-.1, 0, .06), (.12, 0, .05), (.32, 0, -.05), (.36, 0, -.35), (.3, 0, -.7), (.12, 0, -.86)], .05, n=10, ep=.025))
    parts.append(tour(nom + '_coq', C, 'or', [(0, -.04), (.2, -.02), (.24, .04), (0, .06)], (0, 0, 0), n=24, ep=.025))
    parts.append(tube(nom + '_poign', C, 'cuir', [(0, 0, -.06), (0, 0, -.82)], [.075, .085, .075], n=14, ep=.025))
    for k in range(5): parts.append(tour(nom + '_lien%d' % k, C, 'bois2', [(.086, 0), (.092, .02), (.086, .04)], (0, 0, -.18 - k * .14), n=14, ep=0))
    parts.append(sphere(nom + '_pom', C, 'or', .11, (0, 0, -.92)))
    for p in parts:
        p.matrix_world = M @ p.matrix_world


def ic_armee(C):
    _sabre(C, 'sg', Matrix.Translation((-.85, -.05, -.7)) @ Matrix.Rotation(math.radians(36), 4, 'Y') @ Matrix.Scale(1, 4))
    _sabre(C, 'sd', Matrix.Translation((.85, .08, -.7)) @ Matrix.Rotation(math.radians(-36), 4, 'Y') @ Matrix.Rotation(math.pi, 4, 'Z'))
    return (0, 0, .35), 3.9


def _lift(t, r, R):
    return max(0.0, math.cos(3 * t)) ** 1.6 * .9 * ((r - .6) / (R - .6)) ** 1.5


def ic_commandant(C):
    """tricorne de capitaine générique, galon doré, crâne et tibias génériques, plume"""
    bm = bmesh.new(); R = 1.6; NR, NA = 8, 72; rows = []
    for i in range(NR + 1):
        r = .6 + (R - .6) * i / NR
        rows.append([bm.verts.new((r * math.cos(2 * math.pi * j / NA), r * math.sin(2 * math.pi * j / NA), _lift(2 * math.pi * j / NA, r, R))) for j in range(NA)])
    for i in range(NR):
        for j in range(NA): bm.faces.new([rows[i][j], rows[i][(j + 1) % NA], rows[i + 1][(j + 1) % NA], rows[i + 1][j]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.07)
    rot = math.radians(-90 + 60)
    o = obj('bord', bm, C, 'feutre', .04, sub=1); o.rotation_euler = (0, 0, rot)
    edge = [((R + .02) * math.cos(2 * math.pi * j / 96), (R + .02) * math.sin(2 * math.pi * j / 96), _lift(2 * math.pi * j / 96, R, R) + .04) for j in range(97)]
    g = tube('galon', C, 'or', edge, .045, n=8, ep=.02); g.rotation_euler = (0, 0, rot)
    tour('calotte', C, 'feutre', [(.66, 0), (.64, .3), (.58, .62), (.46, .84), (.26, .96), (0, 1.0)], n=48, sub=0)
    tour('bande', C, 'rouge', [(.675, .03), (.67, .2)], n=48, ep=.02)
    # crâne générique de face (vers -Y après rotation de la vue)
    cz, cy = .52, -.6
    sphere('crane', C, 'os', .2, (0, cy, cz + .03), (1, .55, .95))
    sphere('machoire', C, 'os', .12, (0, cy - .01, cz - .14), (1, .6, .7))
    for s in (-1, 1):
        sphere('oeil%d' % s, C, 'noir', .055, (s * .075, cy - .1, cz + .03), (1, .4, 1.1), ep=0)
        tube('tibia%d' % s, C, 'os', [(-.42 * s, cy + .02, cz - .3), (.42 * s, cy + .02, cz + .22)], .035, n=10, ep=.02)
        for e in (-1, 1): sphere('noeud%d%d' % (s, e), C, 'os', .055, (e * .44 * s, cy + .02, cz - .04 + e * .27), ep=.02)
    # plume
    pts = [(.45 + .35 * u, .45 + .1 * u, .72 + .9 * u - .35 * u * u) for u in [i / 10 for i in range(11)]]
    tube('plume', C, 'rouge', pts, [.03, .16, .22, .25, .25, .23, .2, .16, .12, .07, .01], n=12, ep=.025, sc=(1, .25))
    tube('tige', C, 'bois2', pts, .015, n=6, ep=0)
    return (0, -.1, .55), 3.6


def _img_carte(nom, w=512, h=384):
    im = bpy.data.images.get(nom) or bpy.data.images.new(nom, w, h)
    import numpy as np
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = xx / w; v = yy / h
    rnd = np.random.default_rng(3)
    base = np.stack([np.full_like(u, .96), np.full_like(u, .87), np.full_like(u, .64)], -1)
    edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); burn = np.clip(1 - edge / .08, 0, 1) ** 2
    base *= (1 - .35 * burn)[..., None]
    mer = np.array([.62, .80, .82]); land = np.array([.54, .74, .36]); coast = np.array([.36, .26, .16])
    col = base * .6 + mer * .4
    ang = np.arctan2(v - .5, u - .5)
    for (cx, cy, r, ph) in [(.28, .38, .13, 1.0), (.62, .62, .16, 2.1), (.78, .3, .08, .4), (.45, .78, .06, 3.0)]:
        d = np.hypot((u - cx) * w / h, v - cy); a = np.arctan2(v - cy, u - cx)
        rr = r * (1 + .18 * np.sin(3 * a + ph) + .09 * np.sin(7 * a + ph * 2))
        col = np.where((d < rr)[..., None], base * .5 + land * .5, col)
        col = np.where((np.abs(d - rr) < .006)[..., None], coast, col)
    # chemin en pointillés rouges et croix
    path = [(.18, .66), (.3, .55), (.42, .5), (.53, .55), (.6, .6)]
    for (a0, a1) in zip(path, path[1:]):
        for t in np.linspace(0, 1, 9)[::2]:
            px, py = a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t
            m = np.hypot((u - px) * w / h, v - py) < .009; col[m] = (.72, .08, .06)
    X, Y = .62, .6
    for s in (1, -1):
        m = (np.abs((u - X) * w / h - s * (v - Y)) < .011) & (np.abs(v - Y) < .045); col[m] = (.78, .06, .05)
    # rose des vents simple
    d = np.hypot((u - .84) * w / h, v - .8); a = np.arctan2(v - .8, u - .84)
    star = d < .06 * (.35 + .65 * np.abs(np.cos(2 * a)) ** 6); col[star] = (.45, .28, .14)
    col = col[::-1]   # l'image Blender part du bas
    rgba = np.concatenate([col, np.ones_like(col[..., :1])], -1).astype(np.float32)
    im.pixels.foreach_set(rgba.ravel()); im.pack()
    return im


def ic_carte(C):
    W, H, NX = 3.0, 2.0, 30; bm = bmesh.new(); vs = []
    for i in range(NX + 1):
        x = -W / 2 + W * i / NX; z = .05 * math.sin(i / NX * math.pi)
        vs.append((bm.verts.new((x, -H / 2, z)), bm.verts.new((x, H / 2, z))))
    for i in range(NX): bm.faces.new([vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]])
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = ((l.vert.co.x + W / 2) / W, (l.vert.co.y + H / 2) / H)
    o = obj('feuille', bm, C, 'parch', .03, lisse=True)
    o.data.materials[0] = mat('parch', _img_carte('U2_carte_tex'))
    for k, x in enumerate((-W / 2 - .1, W / 2 + .1)):
        tube('rouleau%d' % k, C, 'parch', [(x, -H / 2 - .05, .14), (x, H / 2 + .05, .14)], .17, n=20, ep=.03)
        for s in (-1, 1):
            tour('pom%d%d' % (k, s), C, 'bois', [(0, 0), (.1, 0), (.13, .08), (.08, .2), (0, .22)], (x, s * (H / 2 + .05), .14), (-s * math.pi / 2, 0, 0), n=16, ep=.02)
    return (0, 0, .1), 3.9


def _img_traite(nom, w=384, h=512):
    im = bpy.data.images.get(nom) or bpy.data.images.new(nom, w, h)
    import numpy as np
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = xx / w; v = 1 - yy / h
    col = np.stack([np.full_like(u, .97), np.full_like(u, .89), np.full_like(u, .68)], -1)
    edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); col *= (1 - .3 * np.clip(1 - edge / .07, 0, 1) ** 2)[..., None]
    rnd = np.random.default_rng(5)
    for k, y in enumerate(np.arange(.16, .74, .055)):
        L = .78 if k % 4 != 3 else .45; x0 = .12 if k else .3
        m = (np.abs(v - y) < .007) & (u > x0) & (u < x0 + L - (.18 if k == 0 else 0)); col[m] = (.35, .25, .18)
    m = (np.abs(v - .85) < .018) & (u > .25) & (u < .75); col[m] = (.30, .18, .12)
    col = col[::-1]
    im.pixels.foreach_set(np.concatenate([col, np.ones_like(col[..., :1])], -1).astype(np.float32).ravel()); im.pack()
    return im


def ic_diplomatie(C):
    """traité scellé (parchemin, ruban et sceau de cire), plume dans l'encrier : génériques"""
    W, H = 1.9, 2.5; bm = bmesh.new(); vs = []; NY = 20
    for i in range(NY + 1):
        y = -H / 2 + H * i / NY; z = .06 * math.sin(i / NY * math.pi * 1.0)
        vs.append((bm.verts.new((-W / 2, y, z)), bm.verts.new((W / 2, y, z))))
    for i in range(NY): bm.faces.new([vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]])
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = ((l.vert.co.x + W / 2) / W, (l.vert.co.y + H / 2) / H)
    o = obj('traite', bm, C, 'parch', .03); o.data.materials[0] = mat('parch', _img_traite('U2_traite_tex')); o.rotation_euler = (0, 0, math.radians(-8))
    tube('rouleau_h', C, 'parch', [(-W / 2 - .05, H / 2, .16), (W / 2 + .05, H / 2, .16)], .17, n=20).rotation_euler = (0, 0, math.radians(-8))
    tube('rouleau_b', C, 'parch', [(-W / 2 - .05, -H / 2, .12), (W / 2 + .05, -H / 2, .12)], .13, n=20).rotation_euler = (0, 0, math.radians(-8))
    # ruban et sceau
    tube('ruban1', C, 'rouge', [(.15, -.75, .06), (.32, -1.2, .05), (.42, -1.6, .02)], .08, n=10, sc=(1, .2))
    tube('ruban2', C, 'rouge', [(.25, -.75, .06), (.62, -1.15, .05), (.82, -1.45, .02)], .08, n=10, sc=(1, .2))
    tour('sceau', C, 'rouge', [(0, 0), (.33, 0), (.36, .05), (.3, .12), (0, .13)], (.2, -.72, .07), n=28)
    tour('sceau_m', C, 'toit_r', [(0, 0), (.17, 0), (.15, .03), (0, .03)], (.2, -.72, .2), n=6, ep=.015)
    # encrier et plume
    tour('encrier', C, 'noir', [(0, 0), (.36, 0), (.4, .1), (.36, .32), (.2, .4), (.18, .5), (.22, .54), (0, .54)], (-1.15, .55, .02), n=32)
    pts = [(-1.15 + .55 * u, .55 + .05 * u, .45 + 1.5 * u - .25 * u * u) for u in [i / 12 for i in range(13)]]
    tube('plume', C, 'blanc', pts, [.01, .02, .06, .11, .15, .17, .18, .18, .17, .15, .12, .07, .01], n=14, ep=.025, sc=(1, .22))
    tube('calame', C, 'or', pts[:4], .025, n=8, ep=.015)
    for k, (x, z, sz) in enumerate([(.95, 1.35, .14), (1.2, 1.0, .09)]):
        bm = bmesh.new(); pts2 = []
        for jj in range(8):
            rr = sz if jj % 2 == 0 else sz * .4; a = jj * math.pi / 4 + math.pi / 2
            pts2.append(bm.verts.new((rr * math.cos(a), 0, rr * math.sin(a))))
        bm.faces.new(pts2); oo = obj('eclat%d' % k, bm, C, 'or', .02, lisse=False); oo.location = (x, -.5, z)
    return (0, 0, .3), 3.6


def ic_fin(C):
    """sablier en bois tourné"""
    cap = [(0, 0), (.95, 0), (1.0, .06), (1.0, .16), (.9, .2), (.78, .24), (0, .24)]
    tour('socle', C, 'bois', cap, (0, 0, 0), n=48)
    tour('chapeau', C, 'bois', [(0, 0), (.78, 0), (.9, .04), (1.0, .08), (1.0, .18), (.95, .24), (0, .24)], (0, 0, 2.56), n=48)
    for k in range(3):
        t = 2 * math.pi * k / 3 + .5; x, y = .8 * math.cos(t), .8 * math.sin(t)
        tour('fuseau%d' % k, C, 'bois2', [(.08, 0), (.06, .3), (.1, .55), (.06, .8), (.055, 1.15), (.1, 1.3), (.055, 1.45), (.06, 1.8), (.1, 2.05), (.06, 2.3), (.08, 2.32)], (x, y, .24), n=12, ep=.025)
    glass = [(.1, .24), (.5, .3), (.66, .55), (.62, .9), (.34, 1.22), (.07, 1.38), (.07, 1.42), (.34, 1.58), (.62, 1.9), (.66, 2.25), (.5, 2.5), (.1, 2.56)]
    tour('verre', C, 'verre', glass, n=48, ep=0)
    tour('sable_b', C, 'toit_o', [(.0, .28), (.5, .32), (.6, .52), (.5, .68), (.25, .8), (0, .86)], n=40, ep=0)
    tour('sable_h', C, 'toit_o', [(0, 1.44), (.3, 1.62), (.48, 1.86), (0, 1.86)], n=40, ep=0)
    tube('filet', C, 'toit_o', [(0, 0, .86), (0, 0, 1.44)], .025, n=8, ep=0)
    tube('reflet', C, 'blanc', [(-.4, -.45, 1.75), (-.5, -.5, 2.0), (-.48, -.45, 2.2)], .03, n=6, ep=0)
    return (0, 0, 1.35), 3.4


def ic_entrainement(C):
    """entraînement : poteau de frappe en bois (makiwara) entouré de corde, gros haltère de fonte devant"""
    tour('socle_e', C, 'bois', [(0, 0), (.95, 0), (1.0, .08), (.92, .2), (0, .2)], (0, .25, 0), n=40)
    boite('poteau', C, 'bois2', .34, .28, 2.5, (0, .25, 1.42), bev=.04)
    for k in range(7):
        boite('corde%d' % k, C, 'sable', .4, .34, .085, (0, .25, 1.98 + k * .095), bev=.02, ep=.025)
    boite('bras_g', C, 'bois2', .9, .16, .16, (-.55, .25, 1.35), (0, math.radians(-18), 0), bev=.03)
    boite('bras_d', C, 'bois2', .9, .16, .16, (.55, .25, 1.35), (0, math.radians(18), 0), bev=.03)
    # haltère : barre d'acier, deux disques de fonte de chaque côté, bagues dorées
    M = Matrix.Translation((0, -.75, .46)) @ Matrix.Rotation(math.radians(-14), 4, 'Z')
    parts = [tube('barre', C, 'acier', [(-1.15, 0, 0), (1.15, 0, 0)], .07, n=16, ep=.025)]
    for sx in (-1, 1):
        for j, (x, r, w) in enumerate([(.62, .46, .1), (.78, .38, .1)]):
            parts.append(tour('disque%d%d' % (sx + 1, j), C, 'noir', [(0, -w), (r, -w), (r + .03, 0), (r, w), (0, w)], (0, 0, 0), n=40, ep=.03))
            parts[-1].matrix_world = Matrix.Translation((sx * x, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
        parts.append(tour('bague%d' % (sx + 1), C, 'or', [(0, -.05), (.12, -.05), (.12, .05), (0, .05)], (0, 0, 0), n=20, ep=.02))
        parts[-1].matrix_world = Matrix.Translation((sx * .5, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    for p in parts:
        p.matrix_world = M @ p.matrix_world
    return (0, -.2, 1.2), 3.7


ICONES = [('ville', ic_ville), ('armee', ic_armee), ('commandant', ic_commandant), ('carte', ic_carte), ('diplomatie', ic_diplomatie), ('fin', ic_fin), ('entrainement', ic_entrainement)]


def scene():
    s = bpy.data.scenes.get(SC) or bpy.data.scenes.new(SC)
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: s.render.engine = e; break
        except TypeError: pass
    r = s.render; r.film_transparent = True; r.resolution_x = r.resolution_y = TAILLE; r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'Standard'
    try: s.eevee.taa_render_samples = 64
    except Exception: pass
    # Freestyle : plis et bords intérieurs, trait fin (le contour extérieur vient de la coque)
    r.use_freestyle = False; r.line_thickness_mode = 'ABSOLUTE'; r.line_thickness = 1.4
    vl = s.view_layers[0]; vl.use_freestyle = True; fs = vl.freestyle_settings; fs.crease_angle = math.radians(128)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new('UI')
    ls.select_by_visibility = True; ls.select_by_edge_types = True
    ls.select_silhouette = True; ls.select_crease = True; ls.select_border = True; ls.select_material_boundary = True
    ls.linestyle.color = (.035, .02, .025); ls.linestyle.thickness = 1.6
    if not s.world: s.world = bpy.data.worlds.new('U2_Monde')
    w = s.world; w.use_nodes = True
    for n in w.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeBackground': n.inputs[0].default_value = (.5, .52, .6, 1); n.inputs[1].default_value = .35
    return s


def preparer(nom):
    s = scene()
    for o in list(s.collection.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(s.collection.children): bpy.data.collections.remove(c)
    C = bpy.data.collections.new('U2_' + nom); s.collection.children.link(C)
    ctr, taille = dict(ICONES)[nom](C)
    cam = bpy.data.cameras.new('U2_cam'); cam.type = 'ORTHO'; cam.ortho_scale = taille
    co = bpy.data.objects.new('U2_cam', cam); C.objects.link(co)
    d = Vector((0, -1, .62)).normalized() * 14; d.rotate(Matrix.Rotation(math.radians(-24), 3, 'Z'))
    co.location = Vector(ctr) + d; co.rotation_euler = (Vector(ctr) - co.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = co
    sun = bpy.data.lights.new('U2_soleil', 'SUN'); sun.energy = 4.2; sun.angle = math.radians(5)
    so = bpy.data.objects.new('U2_soleil', sun); C.objects.link(so); so.rotation_euler = (math.radians(48), math.radians(-28), math.radians(-30))
    return s


def rendre(nom, dossier):
    s = preparer(nom); os.makedirs(dossier, exist_ok=True)
    s.render.filepath = os.path.join(dossier, nom + '.png')
    bpy.ops.render.render(write_still=True, scene=s.name)
    return s.render.filepath


def lancer(dossier, montrer=True, noms=None):
    file = list(noms or [n for n, _ in ICONES])
    os.makedirs(dossier, exist_ok=True)
    for f in os.listdir(dossier):
        if f == 'FINI' or f.startswith('ERREUR'): os.remove(os.path.join(dossier, f))
    if montrer:
        try: bpy.context.window.scene = scene()
        except Exception: pass

    def pas():
        if not file:
            open(os.path.join(dossier, 'FINI'), 'w').write('ok'); return None
        n = file.pop(0)
        try: rendre(n, dossier)
        except Exception as e:
            import traceback; open(os.path.join(dossier, 'ERREUR_' + n), 'w').write(traceback.format_exc())
        return .3
    bpy.app.timers.register(pas, first_interval=.2)
