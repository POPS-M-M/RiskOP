"""Portgas D. Ace — modèle 3D chibi d'après art/troupes/cmd_ace/source/ace.png (planche OPTC fournie par chef)."""
import bpy, math, random
from mathutils import Vector, Matrix
import perso_lib as L

V = Vector
PEAU = (.97, .74, .56); NOIR_CH = (.07, .065, .09); SHORT = (.13, .13, .17); BOTTE = (.09, .09, .11)
ORANGE = (.97, .52, .12); CEINT = (.86, .40, .12); ROUGE = (.78, .13, .10); TRAIT = (.42, .20, .14)
BLEU_PATCH = (.25, .62, .86); TATOU = (.10, .12, .26)


def corps():
    P = [V((0, 0, .80)), V((0, 0, .93)), V((0, 0, 1.10)), V((0, 0, 1.25)), V((0, 0, 1.40)), V((0, -.01, 1.50)),
         V((.25, .01, 1.30)), V((.40, .03, 1.06)), V((.47, -.03, .87)),
         V((-.25, .01, 1.30)), V((-.40, .03, 1.06)), V((-.47, -.03, .87)),
         V((.11, 0, .74)), V((.17, -.03, .42)), V((.19, 0, .14)),
         V((-.11, 0, .74)), V((-.17, -.03, .42)), V((-.19, 0, .14))]
    E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (3, 6), (6, 7), (7, 8), (3, 9), (9, 10), (10, 11),
         (0, 12), (12, 13), (13, 14), (0, 15), (15, 16), (16, 17)]
    R = [(.2, .15), (.17, .13), (.22, .155), (.26, .16), (.075, .075), (.07, .07),
         (.105, .10), (.082, .08), (.062, .06), (.105, .10), (.082, .08), (.062, .06),
         (.115, .11), (.085, .085), (.065, .065), (.115, .11), (.085, .085), (.065, .065)]
    o = L.skin_body('Ace_corps', P, E, R, subdiv=2)
    mus = [L.apply_tf(L.ellipsoid('Ace_delto', P[i] + V((s * .015, 0, -.02)), (.1, .1, .12))) for i, s in ((6, 1), (9, -1))]
    mus += [L.apply_tf(L.ellipsoid('Ace_pecto', (s * .1, -.07, 1.2), (.12, .07, .085))) for s in (1, -1)]
    o = L.join('Ace_corps', [o] + mus)
    return L.set_mat(o, L.toon('Ace_peau', PEAU)), P


def mains(P):
    out = []
    for s in (1, -1):
        w = P[8] if s == 1 else P[11]
        c = w + V((.02 * s, -.03, -.08))
        poing = L.ellipsoid('Ace_poing', c, (.07, .078, .08))
        pouce = L.ellipsoid('Ace_pouce', c + V((-.035 * s, -.06, .02)), (.025, .03, .022))
        out += [L.apply_tf(poing), L.apply_tf(pouce)]
    o = L.join('Ace_mains', out)
    return L.set_mat(o, L.toon('Ace_peau', PEAU))


def tete():
    h = L.ellipsoid('Ace_crane', (0, -.01, 1.83), (.355, .33, .37), 48, 24)
    mach = L.ellipsoid('Ace_machoire', (0, -.07, 1.66), (.25, .22, .17), 32, 16)
    ore = [L.ellipsoid('Ace_oreille', (s * .345, .0, 1.79), (.05, .035, .08)) for s in (1, -1)]
    o = L.join('Ace_tete', [L.apply_tf(x) for x in [h, mach] + ore])
    return L.set_mat(o, L.toon('Ace_peau', PEAU))


def visage(tete_o):
    S = L.Surf(tete_o); objs = []
    m_bl = L.toon('Ace_oeil', (1, 1, 1), ombre=.85); m_no = L.toon('Ace_noir', (.04, .03, .04), ombre=1.0)
    m_bouche = L.toon('Ace_bouche', (.35, .08, .08), ombre=.9); m_dent = L.toon('Ace_dents', (1, 1, .97), ombre=.85)
    m_tache = L.toon('Ace_tache', (.70, .38, .24), ombre=1.0); m_nez = L.toon('Ace_peau', PEAU)

    def deco(name, x, z, r, mat, depth=.004, up=V((0, 0, 1)), rot=0.0):
        p, n = S.hit(V((x, -2, z)), V((0, 1, 0)))
        if p is None: return None
        o = L.ellipsoid(name, (0, 0, 0), r, 24, 12)
        L.place(o, p, n, up=V((math.sin(rot), 0, math.cos(rot))), depth=depth)
        o.scale = r; return L.set_mat(o, mat)

    for s in (1, -1):
        # œil en amande, regard dur (planche : yeux mi-clos)
        objs.append(deco('Ace_blanc', s * .115, 1.79, (.078, .018, .045), m_bl, rot=s * .15))
        objs.append(deco('Ace_pupille', s * .1, 1.785, (.032, .022, .04), m_no, depth=-.006))
        # paupière haute épaisse et sourcil froncé (bout intérieur plus bas)
        pts = []
        for k in range(7):
            t = k / 6; x = s * (.035 + .16 * t); z = 1.83 + .012 * math.sin(t * math.pi) - .005 * t
            p, n = S.hit(V((x, -2, z)), V((0, 1, 0)))
            if p is not None: pts.append(p + n * .006)
        objs.append(L.set_mat(L.tube('Ace_paupiere', pts, .016, .008, seg=6), m_no))
        pts = []
        for k in range(7):
            t = k / 6; x = s * (.03 + .17 * t); z = 1.875 + .06 * t - .025 * t * t
            p, n = S.hit(V((x, -2, z)), V((0, 1, 0)))
            if p is not None: pts.append(p + n * .01)
        objs.append(L.set_mat(L.tube('Ace_sourcil', pts, .028, .014, seg=6), m_no))
        # taches de rousseur
        for (dx, dz) in ((.17, 1.735), (.20, 1.75), (.225, 1.725), (.19, 1.71)):
            objs.append(deco('Ace_rousseur', s * dx, dz, (.008, .004, .008), m_tache, depth=.0))
    objs.append(deco('Ace_nez', 0, 1.745, (.03, .035, .035), m_nez, depth=.015))
    # bouche : rictus serré, dents visibles
    objs.append(deco('Ace_bouche', 0, 1.65, (.11, .02, .042), m_bouche, depth=.0))
    objs.append(deco('Ace_dents', 0, 1.652, (.1, .02, .03), m_dent, depth=-.006))
    return [o for o in objs if o]


def cheveux(tete_o):
    """calotte + mèches noires ondulées qui tombent jusqu'à la nuque, frange en pointes sur le front"""
    rnd = random.Random(7)
    C = V((0, .0, 1.86)); R = V((.375, .35, .385))
    calotte = L.ellipsoid('Ace_calotte', C, R * 1.0, 48, 24); L.apply_tf(calotte)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(calotte.data)
    kill = [v for v in bm.verts if ((v.co - C).y / R.y < -.25 and (v.co - C).z / R.z < .55) or (v.co - C).z / R.z < -.55]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(calotte.data); bm.free()
    meches = [calotte]

    def dehors(p):
        q = V(((p - C).x / (R.x * 1.02), (p - C).y / (R.y * 1.02), (p - C).z / (R.z * 1.02)))
        if q.length < 1.0:
            q = q.normalized(); p = C + V((q.x * R.x * 1.02, q.y * R.y * 1.02, q.z * R.z * 1.02))
        return p

    for d in L.fib_sphere(150):
        if d.z < -.35: continue
        front = d.y < -.35
        if front and d.z < .25: continue
        if front and d.z > .8: continue
        root = C + V((d.x * R.x, d.y * R.y, d.z * R.z)) * .97
        if front:   # frange : retombe sur le front, pointes au-dessus des yeux
            L_ = rnd.uniform(.22, .32); down = .85; out = .35
        else:
            L_ = rnd.uniform(.3, .48) if d.z < .5 else rnd.uniform(.22, .36); down = .8 + .3 * (1 - d.z); out = .35
        side = V((d.x, d.y, 0)).normalized() if abs(d.x) + abs(d.y) > .01 else V((0, 1, 0))
        pts = [root]; p = root.copy(); ph = rnd.uniform(0, 6.28)
        n = 9
        for k in range(1, n):
            t = k / (n - 1)
            dirv = (d * out * (1 - t) + side * .12 + V((0, 0, -1)) * (down * (.4 + t))).normalized()
            dirv += side.cross(V((0, 0, 1))) * .3 * math.sin(ph + t * 5) + side * (.9 * t * t if not front else .2 * t)
            p = dehors(p + dirv.normalized() * (L_ / (n - 1)))
            pts.append(p)
        r0 = rnd.uniform(.055, .08) if not front else rnd.uniform(.05, .065)
        meches.append(L.tube('Ace_meche', pts, r0, .0, seg=8, rfun=lambda t, r0=r0: r0 * (1 - t) ** .8 * (1 + .25 * math.sin(t * 3.1))))
    o = L.join('Ace_cheveux', [L.apply_tf(m) for m in meches])
    return L.set_mat(o, L.toon('Ace_cheveux', NOIR_CH, ombre=.7, brillant=(.9, 4.0)))


def short_bottes(P):
    Ps = [V((0, 0, .97)), V((0, 0, .80)), V((.12, 0, .72)), V((.185, -.03, .30)), V((-.12, 0, .72)), V((-.185, -.03, .30))]
    E = [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5)]
    R = [(.175, .135), (.215, .165), (.135, .13), (.112, .11), (.135, .13), (.112, .11)]
    sh = L.set_mat(L.skin_body('Ace_short', Ps, E, R), L.toon('Ace_short', SHORT, ombre=.7))
    bo = []
    for s in (1, -1):
        Pb = [V((s * .185, -.02, .36)), V((s * .19, 0, .12)), V((s * .2, -.16, .085))]
        bo.append(L.skin_body('Ace_botte', Pb, [(0, 1), (1, 2)], [(.1, .1), (.105, .105), (.095, .08)]))
    b = L.set_mat(L.join('Ace_bottes', bo), L.toon('Ace_bottes', BOTTE, ombre=.72, brillant=(.85, 2.2)))
    # pièces bleues sur la cuisse gauche (planche)
    S = L.Surf(sh); pt = []
    for (z, w) in ((.55, .05), (.47, .035)):
        p, n = S.hit(V((2, -.05, z)), V((-1, 0, 0)))
        if p is None: continue
        q = L.ellipsoid('Ace_piece', (0, 0, 0), (w, .008, .02)); L.place(q, p, n, depth=-.002); q.scale = (w, .008, .02)
        pt.append(L.set_mat(q, L.toon('Ace_piece', BLEU_PATCH)))
    return sh, b, pt


def accessoires(corps_o, short_o, P):
    objs = []
    Sc = L.Surf(corps_o); Ss = L.Surf(short_o)
    # collier de perles rouges : plus bas devant (sur la poitrine) que derrière
    m_r = L.toon('Ace_perles', ROUGE, brillant=(.92, 1.6))
    n = 26
    for k in range(n):
        a = k / n * math.tau; d = V((math.cos(a), math.sin(a), 0))
        z = 1.30 + .085 * math.sin(a)
        p, nor = Sc.from_center(V((0, 0, z)), d)
        if p is None: continue
        objs.append(L.set_mat(L.ellipsoid('Ace_perle', p + d * .03, (.042, .042, .042), 16, 8), m_r))
    # ceinture orange + boucle + étui de couteau
    ce = L.ring('Ace_ceinture', Ss, (0, 0, .9), lambda a: .91 + .01 * math.sin(a), n=72, off=.008, h=.085, th=.028)
    objs.append(L.set_mat(ce, L.toon('Ace_ceinture', CEINT)))
    p, nor = Ss.from_center(V((0, 0, .905)), V((0, -1, 0)))
    bc = L.ellipsoid('Ace_boucle', (0, 0, 0), (.065, .02, .05), 24, 12); L.place(bc, p + V((0, -.03, 0)), nor); bc.scale = (.065, .02, .05)
    objs.append(L.set_mat(bc, L.toon('Ace_boucle', (.92, .78, .35), brillant=(.9, 1.5))))
    p, nor = Ss.from_center(V((0, 0, .86)), V((-.6, .8, 0)))
    et = L.ellipsoid('Ace_etui', (0, 0, 0), (.035, .03, .11)); et.location = p + V((-.6, .8, 0)).normalized() * .035
    et.rotation_euler = (0, .2, 0); objs.append(L.set_mat(et, L.toon('Ace_etui', (.45, .25, .12))))
    # bracelet orange (log pose) au poignet gauche, coudière rouge au coude gauche
    def bande(name, a, b, t, r, w, mat):
        c = a.lerp(b, t); ax = (b - a).normalized(); u = ax.orthogonal().normalized(); v = ax.cross(u)
        path = [c + (u * math.cos(k / 24 * math.tau) + v * math.sin(k / 24 * math.tau)) * r for k in range(25)]
        o = L.tube(name, path, w, w, seg=10, cap=False); o.scale = (1, 1, 1)
        return L.set_mat(o, mat)
    objs.append(bande('Ace_logpose', P[7], P[8], .72, .062, .028, L.toon('Ace_logpose', ORANGE)))
    objs.append(bande('Ace_coudiere', P[6], P[7], .95, .078, .035, L.toon('Ace_coudiere', (.82, .22, .12))))
    return objs


def tatouage(corps_o, P):
    """« ASCE » (le S barré) sur le haut du bras gauche"""
    cu = bpy.data.curves.new('Ace_tatouage', 'FONT'); cu.body = 'ASCE'; cu.size = .075; cu.extrude = .002
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = L.link(bpy.data.objects.new('Ace_tatouage', cu))
    sh, e = P[6], P[7]; mid = sh.lerp(e, .45)
    o.location = mid + V((.08, -.02, 0)); o.rotation_euler = (math.radians(90), math.radians(-56), math.radians(90))
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    t = L.link(bpy.data.objects.new('Ace_tatouage_m', me)); t.matrix_world = o.matrix_world.copy(); bpy.data.objects.remove(o)
    sw = t.modifiers.new('colle', 'SHRINKWRAP'); sw.target = corps_o; sw.offset = .003; sw.wrap_mode = 'OUTSIDE_SURFACE'
    t = L.bake(t); t.name = 'Ace_tatouage'
    return L.set_mat(t, L.toon('Ace_tatouage', TATOU, ombre=1.0))


def traits_torse(corps_o):
    """lignes de dessin des pectoraux et des abdominaux (comme le trait des sprites)"""
    S = L.Surf(corps_o); m = L.toon('Ace_trait', TRAIT, ombre=1.0); objs = []

    def ligne(xz, r=.0055):
        pts = []
        for (x, z) in xz:
            p, n = S.hit(V((x, -2, z)), V((0, 1, 0)))
            if p is not None: pts.append(p + n * .003)
        if len(pts) > 2: objs.append(L.set_mat(L.tube('Ace_trait', pts, r, r * .4, seg=5), m))
    for s in (1, -1):
        ligne([(s * (.03 + .16 * t), 1.15 - .05 * math.sin(t * math.pi) + .04 * t) for t in [k / 8 for k in range(9)]])
        for z in (1.04, .97):
            ligne([(s * (.015 + .06 * t), z - .006 * math.sin(t * math.pi)) for t in [k / 4 for k in range(5)]], .0045)
    ligne([(0, 1.10 - .17 * t) for t in [k / 6 for k in range(7)]], .004)
    return objs


def construire():
    L.reset()
    corps_o, P = corps()
    tete_o = tete()
    vis = visage(tete_o)
    ch = cheveux(tete_o)
    mn = mains(P)
    sh, bo, pt = short_bottes(P)
    acc = accessoires(corps_o, sh, P)
    tat = tatouage(corps_o, P)
    tr = traits_torse(corps_o)
    chap = chapeau(corps_o)
    for o, e in ((corps_o, .012), (tete_o, .012), (ch, .01), (mn, .01), (sh, .012), (bo, .012)):
        L.contour(o, e)
    for o in acc + chap:
        if o.name.startswith(('Ace_ceinture', 'Ace_logpose', 'Ace_coudiere', 'Ace_chapeau', 'Ace_etui')): L.contour(o, .007)
    c = L.coll('Ace')
    for o in list(bpy.context.scene.collection.objects):
        if o.name.startswith('Ace'):
            bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
    return c


def chapeau(corps_o):
    """chapeau de cow-boy orange porté dans le dos (planche), deux badges (sourire / tristesse), cordon"""
    import bmesh
    m = L.toon('Ace_chapeau', ORANGE, brillant=(.93, 1.25)); objs = []
    bm = bmesh.new(); rings = []
    prof = [(0.0, .30), (.0, .2), (.02, .17), (.15, .16), (.2, .13), (.215, .0)]
    seg = 40
    for (z, r) in prof:
        ring = []
        for k in range(seg):
            a = k / seg * math.tau; x = r * math.cos(a); y = r * math.sin(a)
            zz = z + (.55 * (x / .30) ** 2 * .12 if r > .25 else 0) - (.03 if (z > .2 and abs(math.cos(a)) < .3) else 0)
            ring.append(bm.verts.new((x, y * (.92 if r > .25 else 1), zz)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    me = bpy.data.meshes.new('Ace_chapeau'); bm.to_mesh(me); bm.free()
    h = L.smooth(L.link(bpy.data.objects.new('Ace_chapeau', me)))
    sd = h.modifiers.new('ep', 'SOLIDIFY'); sd.thickness = .012
    sb = h.modifiers.new('lisse', 'SUBSURF'); sb.levels = 1; sb.render_levels = 1
    h.rotation_euler = (math.radians(-80), 0, 0); h.location = (0, .21, 1.08)
    L.bake(h); L.set_mat(h, m); objs.append(h)
    # badges
    for s, col in ((1, (.95, .85, .3)), (-1, (.35, .55, .85))):
        b = L.ellipsoid('Ace_badge', (s * .1, .38, 1.2), (.035, .012, .035)); b.rotation_euler = (math.radians(10), 0, 0)
        objs.append(L.set_mat(b, L.toon('Ace_badge%d' % s, col)))
    # cordon (perle) qui passe sur les épaules vers le cou
    for s in (1, -1):
        pts = [V((s * .2, .24, 1.25)), V((s * .19, .12, 1.38)), V((s * .12, -.02, 1.42)), V((s * .07, -.12, 1.36)), V((0, -.17, 1.30))]
        objs.append(L.set_mat(L.tube('Ace_cordon', pts, .005, .005, seg=6), L.toon('Ace_cordon', (.35, .2, .1))))
    return objs
