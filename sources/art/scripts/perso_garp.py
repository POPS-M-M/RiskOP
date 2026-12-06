"""Monkey D. Garp — modèle 3D chibi d'après art/troupes/cmd_garp/source/garp.png (planche OPTC fournie par chef)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import perso_lib as L

V = Vector
PEAU = (.95, .72, .55); COSTUME = (.86, .87, .90); MANTEAU = (.97, .97, .98); DOUBLURE = (.40, .38, .52)
BLEU = (.16, .36, .80); OR = (.93, .76, .26); ROUGE = (.76, .13, .16); GRIS_CH = (.80, .80, .83); CRAVATE = (.95, .85, .30)


def bande(name, a, b, t, r, w, mat):
    c = a.lerp(b, t); ax = (b - a).normalized(); u = ax.orthogonal().normalized(); v = ax.cross(u)
    path = [c + (u * math.cos(k / 24 * math.tau) + v * math.sin(k / 24 * math.tau)) * r for k in range(25)]
    return L.set_mat(L.tube(name, path, w, w, seg=10, cap=False), mat)


def corps():
    P = [V((0, 0, .80)), V((0, 0, .93)), V((0, 0, 1.10)), V((0, 0, 1.26)), V((0, 0, 1.40)), V((0, -.01, 1.50)),
         V((.29, .01, 1.30)), V((.44, .03, 1.05)), V((.50, -.04, .86)),
         V((-.29, .01, 1.30)), V((-.44, .03, 1.05)), V((-.50, -.04, .86)),
         V((.12, 0, .74)), V((.18, -.03, .42)), V((.20, 0, .14)),
         V((-.12, 0, .74)), V((-.18, -.03, .42)), V((-.20, 0, .14))]
    E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (3, 6), (6, 7), (7, 8), (3, 9), (9, 10), (10, 11),
         (0, 12), (12, 13), (13, 14), (0, 15), (15, 16), (16, 17)]
    R = [(.23, .18), (.22, .17), (.26, .19), (.30, .20), (.09, .09), (.08, .08),
         (.12, .115), (.1, .1), (.08, .08), (.12, .115), (.1, .1), (.08, .08),
         (.135, .13), (.115, .115), (.095, .095), (.135, .13), (.115, .115), (.095, .095)]
    o = L.skin_body('Garp_costume', P, E, R, subdiv=2)
    mus = [L.apply_tf(L.ellipsoid('Garp_epaule', P[i] + V((s * .01, 0, -.01)), (.13, .13, .13))) for i, s in ((6, 1), (9, -1))]
    o = L.join('Garp_costume', [o] + mus)
    return L.set_mat(o, L.toon('Garp_costume', COSTUME, ombre=.7)), P


def chaussures():
    bo = []
    for s in (1, -1):
        Pb = [V((s * .2, -.01, .2)), V((s * .2, 0, .1)), V((s * .21, -.17, .08))]
        bo.append(L.skin_body('Garp_chaussure', Pb, [(0, 1), (1, 2)], [(.1, .1), (.105, .1), (.095, .075)]))
    return L.set_mat(L.join('Garp_chaussures', bo), L.toon('Garp_chaussures', (.93, .93, .95), ombre=.72, brillant=(.9, 1.15)))


def mains(P):
    out = []
    for s in (1, -1):
        w = P[8] if s == 1 else P[11]
        c = w + V((.02 * s, -.03, -.09))
        out += [L.apply_tf(L.ellipsoid('Garp_poing', c, (.085, .095, .095))),
                L.apply_tf(L.ellipsoid('Garp_pouce', c + V((-.045 * s, -.075, .025)), (.03, .035, .026)))]
    return L.set_mat(L.join('Garp_mains', out), L.toon('Garp_peau', PEAU))


def tete():
    h = L.ellipsoid('Garp_crane', (0, -.01, 1.84), (.35, .33, .36), 48, 24)
    mach = L.ellipsoid('Garp_machoire', (0, -.06, 1.65), (.29, .25, .2), 32, 16)
    ore = [L.ellipsoid('Garp_oreille', (s * .345, .0, 1.79), (.055, .04, .085)) for s in (1, -1)]
    o = L.join('Garp_tete', [L.apply_tf(x) for x in [h, mach] + ore])
    return L.set_mat(o, L.toon('Garp_peau', PEAU))


def visage(tete_o):
    S = L.Surf(tete_o); objs = []
    m_bl = L.toon('Garp_oeil', (1, 1, 1), ombre=.85); m_no = L.toon('Garp_noir', (.04, .03, .04), ombre=1.0)
    m_bouche = L.toon('Garp_bouche', (.35, .08, .08), ombre=.9); m_dent = L.toon('Garp_dents', (1, 1, .97), ombre=.85)
    m_cic = L.toon('Garp_cicatrice', (.55, .28, .22), ombre=1.0); m_poil = L.toon('Garp_poils', GRIS_CH, ombre=.72)

    def deco(name, x, z, r, mat, depth=.004, rot=0.0):
        p, n = S.hit(V((x, -2, z)), V((0, 1, 0)))
        if p is None: return None
        o = L.ellipsoid(name, (0, 0, 0), r, 24, 12)
        L.place(o, p, n, up=V((math.sin(rot), 0, math.cos(rot))), depth=depth); o.scale = r
        return L.set_mat(o, mat)

    def ligne(name, xz, r, r1, mat, off=.006):
        pts = []
        for (x, z) in xz:
            p, n = S.hit(V((x, -2, z)), V((0, 1, 0)))
            if p is not None: pts.append(p + n * off)
        return L.set_mat(L.tube(name, pts, r, r1, seg=6), mat) if len(pts) > 2 else None

    for s in (1, -1):
        objs.append(deco('Garp_blanc', s * .12, 1.80, (.07, .018, .04), m_bl, rot=s * .2))
        objs.append(deco('Garp_pupille', s * .115, 1.80, (.018, .02, .02), m_no, depth=-.006))
        objs.append(ligne('Garp_paupiere', [(s * (.05 + .14 * k / 6), 1.83 + .008 * math.sin(k / 6 * math.pi) - .025 * (1 - k / 6)) for k in range(7)], .013, .007, m_no))
        # sourcils gris broussailleux, froncés
        for j in range(5):
            t = j / 4; objs.append(deco('Garp_sourcil', s * (.05 + .14 * t), 1.885 + .05 * t - .01, (.04, .03, .028), m_poil, depth=-.012, rot=-s * .5))
    # cicatrice sur l'œil gauche (+X)
    objs.append(ligne('Garp_cicatrice', [(.12 + .06 * (t - .5), 1.70 + .23 * t) for t in [k / 8 for k in range(9)]], .007, .007, m_cic, .008))
    objs.append(deco('Garp_nez', 0, 1.745, (.045, .05, .045), L.toon('Garp_peau', PEAU), depth=.02))
    # bouche : grimace, dents serrées
    objs.append(deco('Garp_bouche', 0, 1.645, (.13, .02, .05), m_bouche, depth=.0))
    objs.append(deco('Garp_dents', 0, 1.648, (.12, .02, .036), m_dent, depth=-.006))
    for x in (-.06, -.02, .02, .06):
        objs.append(ligne('Garp_dent_l', [(x, 1.62), (x, 1.645), (x, 1.675)], .003, .003, m_no, .012))
    # barbe : touffes rondes le long de la mâchoire (d'une oreille à l'autre) + moustache
    rnd = random.Random(3)
    for k in range(34):
        t = k / 33; a = math.radians(-180 + 180 * t)            # de la droite (-X) à la gauche (+X) en passant sous le menton
        d = V((math.cos(a), -.75 * abs(math.sin(a)) - .25, 0)).normalized()
        z = 1.71 - .17 * math.sin(math.pi * t) + rnd.uniform(-.015, .015)
        p, n = S.from_center(V((0, -.03, z)), d)
        if p is None: continue
        r = rnd.uniform(.055, .075)
        objs.append(L.set_mat(L.ellipsoid('Garp_barbe', p + d * r * .35, (r, r * .8, r), 16, 8), m_poil))
    for s in (1, -1):
        for j in range(3):
            objs.append(deco('Garp_moustache', s * (.03 + .045 * j), 1.69 - .012 * j, (.04, .03, .03), m_poil, depth=-.01))
    return [o for o in objs if o]


def cheveux():
    """cheveux gris courts, en pointes rejetées vers l'arrière ; front dégagé"""
    rnd = random.Random(11)
    C = V((0, .02, 1.86)); R = V((.36, .34, .37))
    cal = L.ellipsoid('Garp_calotte', C, R, 48, 24); L.apply_tf(cal)
    bm = bmesh.new(); bm.from_mesh(cal.data)
    kill = [v for v in bm.verts if ((v.co - C).y / R.y < -.05 and (v.co - C).z / R.z < .72) or (v.co - C).z / R.z < -.5 or (abs((v.co - C).x) / R.x > .8 and (v.co - C).z / R.z < .1 and (v.co - C).y / R.y < .3)]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(cal.data); bm.free()
    ms = [cal]
    for d in L.fib_sphere(170):
        if d.z < -.45 or (d.y < -.05 and d.z < .72): continue
        root = C + V((d.x * R.x, d.y * R.y, d.z * R.z)) * .97
        dirv = (d * .6 + V((0, .75, .1 if d.z > 0 else -.25))).normalized()
        L_ = rnd.uniform(.08, .14)
        pts = [root + dirv * L_ * k / 4 + V((0, 0, -.02)) * (k / 4) ** 2 for k in range(5)]
        r0 = rnd.uniform(.05, .07)
        ms.append(L.tube('Garp_meche', pts, r0, 0.0, seg=7))
    o = L.join('Garp_cheveux', [L.apply_tf(m) for m in ms])
    return L.set_mat(o, L.toon('Garp_cheveux', GRIS_CH, ombre=.7, brillant=(.92, 1.12)))


def tenue(cost_o, P):
    S = L.Surf(cost_o); objs = []
    # col de chemise bleu + cravate jaune
    col = L.ring('Garp_col', S, (0, 0, 1.41), lambda a: 1.41 - .03 * max(0, -math.sin(a)), n=48, off=.0, h=.07, th=.03)
    objs.append(L.set_mat(col, L.toon('Garp_chemise', BLEU)))
    p, n = S.from_center(V((0, 0, 1.33)), V((0, -1, 0)))
    cr = L.ellipsoid('Garp_cravate', p + V((0, -.02, 0)), (.03, .015, .055)); objs.append(L.set_mat(cr, L.toon('Garp_cravate', CRAVATE)))
    # veste croisée : deux rangées de boutons dorés
    for s in (1, -1):
        for z in (1.18, 1.06, .94):
            p, n = S.hit(V((s * .08, -2, z)), V((0, 1, 0)))
            if p is not None:
                objs.append(L.set_mat(L.ellipsoid('Garp_bouton', p + n * .01, (.018, .012, .018), 12, 6), L.toon('Garp_or', OR, brillant=(.9, 1.4))))
    # poignets bleus
    for (a, b) in ((P[7], P[8]), (P[10], P[11])):
        objs.append(bande('Garp_poignet', a, b, .9, .085, .03, L.toon('Garp_chemise', BLEU)))
    return objs


def manteau():
    """manteau blanc de vice-amiral posé sur les épaules (manches vides), doublure sombre, épaulettes dorées à franges"""
    prof = [(1.50, .15, .13), (1.45, .30, .20), (1.36, .40, .25), (1.20, .43, .28), (.95, .47, .32), (.70, .52, .36), (.46, .57, .40)]
    seg = 64; bm = bmesh.new(); rows = []
    for i, (z, rx, ry) in enumerate(prof):
        ouv = math.radians(20 + 26 * i / (len(prof) - 1))
        row = []
        for k in range(seg + 1):
            a = -math.pi / 2 + ouv + (math.tau - 2 * ouv) * k / seg
            row.append(bm.verts.new((rx * math.cos(a), ry * math.sin(a) + .03, z)))
        rows.append(row)
    for i in range(len(rows) - 1):
        for k in range(seg):
            bm.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
    me = bpy.data.meshes.new('Garp_manteau'); bm.to_mesh(me); bm.free()
    o = L.smooth(L.link(bpy.data.objects.new('Garp_manteau', me)))
    sd = o.modifiers.new('ep', 'SOLIDIFY'); sd.thickness = .018
    sb = o.modifiers.new('lisse', 'SUBSURF'); sb.levels = 2; sb.render_levels = 2
    o = L.bake(o)
    L.set_mat(o, L.toon('Garp_manteau', MANTEAU, ombre=.72, interieur=DOUBLURE))
    objs = [o]
    # col montant
    path = [V((.2 * math.cos(a), .16 * math.sin(a) + .03, 1.52)) for a in [-math.pi / 2 + .5 + (math.tau - 1.0) * k / 30 for k in range(31)]]
    objs.append(L.set_mat(L.tube('Garp_col_manteau', path, .045, .045, seg=8), L.toon('Garp_manteau', MANTEAU)))
    # manches vides qui pendent, revers rayés rouge et blanc
    for s in (1, -1):
        pts = [V((s * .40, .06, 1.36)), V((s * .47, .1, 1.15)), V((s * .5, .14, .95)), V((s * .52, .17, .8))]
        objs.append(L.set_mat(L.tube('Garp_manche', pts, .085, .095, seg=12), L.toon('Garp_manteau', MANTEAU)))
        objs.append(L.set_mat(L.tube('Garp_revers', [V((s * .52, .17, .82)), V((s * .525, .175, .74))], .1, .1, seg=12), L.toon('Garp_revers', ROUGE)))
        # épaulette
        c = V((s * .33, .0, 1.44))
        ep = L.ellipsoid('Garp_epaulette', c, (.12, .09, .03)); ep.rotation_euler = (0, s * -.35, 0)
        objs.append(L.set_mat(ep, L.toon('Garp_or', OR, brillant=(.9, 1.4))))
        for j in range(11):
            a = math.radians(-70 + 140 * j / 10); q = c + V((s * .11 * math.cos(a) * 1.05, .085 * math.sin(a), -.03 * abs(math.cos(a)) - .01))
            objs.append(L.set_mat(L.tube('Garp_frange', [q, q + V((s * .02, 0, -.05)), q + V((s * .025, 0, -.1))], .014, .012, seg=6), L.toon('Garp_or', OR)))
    return objs


def construire():
    L.reset()
    cost, P = corps()
    te = tete(); vis = visage(te); ch = cheveux(); mn = mains(P); sh = chaussures()
    tn = tenue(cost, P); ma = manteau()
    for o, e in ((cost, .013), (te, .012), (ch, .01), (mn, .011), (sh, .012)):
        L.contour(o, e)
    for o in ma:
        if o.name.startswith(('Garp_manteau', 'Garp_manche', 'Garp_col_manteau', 'Garp_revers', 'Garp_epaulette')): L.contour(o, .01)
    c = L.coll('Garp')
    for o in list(bpy.context.scene.collection.objects):
        if o.name.startswith('Garp'):
            bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
    return c
