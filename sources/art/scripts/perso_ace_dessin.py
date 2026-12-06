"""Ace, version « dessinée » (retour de chef : trop arrondi, pas assez dessiné) :
formes cassées (lissage réduit, mâchoire en V), mèches en lames plates, yeux/bouche/muscles en aplats d'encre
projetés sur le modèle, traits Freestyle à épaisseur de pinceau, ombre teintée hachurée."""
import bpy, bmesh, math, random
from mathutils import Vector
import perso_lib as L
import perso_ace as A

V = Vector
NOIR = (.05, .04, .045)


def tete():
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=20, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        if z < .15:                       # bas du visage : joues plates, mâchoire en V, menton pointu
            k = min(1.0, (.15 - z) / 1.1)
            x *= 1 - .52 * k ** 1.2
            if y < 0: y *= 1 - .18 * k
        if y < -.55: y = -.55 + (y + .55) * .45      # face aplatie (plan du visage)
        if z > .55: z = .55 + (z - .55) * .85        # crâne un peu moins rond
        v.co = V((x, y, z))
    me = bpy.data.meshes.new('Ace_tete'); bm.to_mesh(me); bm.free()
    h = L.link(bpy.data.objects.new('Ace_crane', me)); h.location = (0, -.01, 1.81); h.scale = (.36, .34, .40)
    ore = [L.ellipsoid('Ace_oreille', (s * .335, .02, 1.79), (.045, .03, .075), 12, 8) for s in (1, -1)]
    o = L.join('Ace_tete', [L.apply_tf(x) for x in [h] + ore])
    return L.set_mat(o, L.toon('Ace_peau', A.PEAU))


def visage(t):
    m_no = L.toon('Ace_encre', NOIR, ombre=1.0, clair=1.0); m_bl = L.toon('Ace_blanc', (1, 1, 1), ombre=.9)
    m_bou = L.toon('Ace_bouche', (.42, .1, .1), ombre=1.0); m_tache = L.toon('Ace_tache', (.66, .36, .24), ombre=1.0)
    m_nez = L.toon('Ace_nez', (.74, .46, .34), ombre=1.0)
    D = []
    for s in (1, -1):
        X = lambda pts: [(s * x, z) for (x, z) in pts]
        # blanc de l'œil en amande, coin extérieur relevé (regard dur)
        D.append(L.decal('Ace_oeil_blanc', X([(.045, 1.79), (.075, 1.81), (.12, 1.822), (.165, 1.82), (.19, 1.808), (.17, 1.79), (.12, 1.778), (.075, 1.778)]), t, m_bl, off=.003))
        # iris noir, haut, coupé par la paupière
        D.append(L.decal('Ace_iris', X(L.poly_ell(.108, 1.797, .022, .026, 14)), t, m_no, off=.0045))
        # paupière supérieure : gros trait qui déborde en pointe vers l'extérieur
        D.append(L.decal('Ace_paupiere', X(L.trait([(.04, 1.788), (.08, 1.813), (.125, 1.826), (.17, 1.824), (.205, 1.812)], .014, .006, .022)), t, m_no, off=.005))
        # paupière basse fine
        D.append(L.decal('Ace_paup_bas', X(L.trait([(.07, 1.779), (.12, 1.775), (.17, 1.787)], .005, .003)), t, m_no, off=.005))
        # sourcil épais froncé (bout intérieur bas)
        D.append(L.decal('Ace_sourcil', X(L.trait([(.03, 1.842), (.08, 1.858), (.14, 1.878), (.205, 1.89)], .03, .01, .036)), t, m_no, off=.005))
        # pli du froncement entre les yeux
        D.append(L.decal('Ace_pli', X(L.trait([(.022, 1.86), (.03, 1.835)], .006, .002)), t, m_no, off=.005))
        # taches de rousseur
        for (dx, dz) in ((.15, 1.735), (.18, 1.748), (.205, 1.73), (.17, 1.718), (.135, 1.722)):
            D.append(L.decal('Ace_rousseur', X(L.poly_ell(dx, dz, .007, .006, 8)), t, m_tache, off=.0035, coupe=1))
        # pommette (trait)
        D.append(L.decal('Ace_joue', X(L.trait([(.2, 1.70), (.215, 1.67)], .006, .002)), t, m_nez, off=.004))
    # nez : arête + narine en traits
    D.append(L.decal('Ace_nez', L.trait([(-.005, 1.775), (.012, 1.745), (.0, 1.73)], .006, .004), t, m_nez, off=.004))
    # bouche : rictus dents serrées, large, coin gauche relevé
    bouche = [(-.115, 1.668), (-.06, 1.672), (0, 1.672), (.06, 1.676), (.12, 1.69), (.105, 1.655), (.05, 1.638), (-.02, 1.634), (-.09, 1.645)]
    D.append(L.decal('Ace_bouche', bouche, t, m_bou, off=.003))
    dents = [(-.1, 1.664), (-.05, 1.667), (0, 1.667), (.06, 1.671), (.105, 1.683), (.095, 1.66), (.05, 1.645), (-.02, 1.641), (-.08, 1.65)]
    D.append(L.decal('Ace_dents', dents, t, m_bl, off=.0045))
    D.append(L.decal('Ace_bouche_tr', L.trait(bouche[:5] + [(.125, 1.69)], .008, .006), t, m_no, off=.0055))
    D.append(L.decal('Ace_dents_l', L.trait([(-.09, 1.655), (-.02, 1.654), (.05, 1.657), (.1, 1.672)], .004, .004), t, m_no, off=.0055))
    for x in (-.065, -.025, .015, .055, .085):
        D.append(L.decal('Ace_dent', L.trait([(x, 1.67), (x - .002, 1.643)], .0035, .0035), t, m_no, off=.0055, coupe=1))
    return D


def cheveux():
    """mèches en lames plates et pointues (comme les aplats noirs du dessin), frange en dents de scie"""
    rnd = random.Random(17)
    C = V((0, .01, 1.86)); R = V((.37, .355, .39))
    cal = L.ellipsoid('Ace_calotte', C, R * .985, 36, 18); L.apply_tf(cal)
    bm = bmesh.new(); bm.from_mesh(cal.data)
    kill = [v for v in bm.verts if ((v.co - C).y / R.y < -.3 and (v.co - C).z / R.z < .5) or (v.co - C).z / R.z < -.5]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(cal.data); bm.free()
    ms = [cal]

    def surf(d): return C + V((d.x * R.x, d.y * R.y, d.z * R.z))

    def dehors(p, k=1.03):
        q = V(((p - C).x / (R.x * k), (p - C).y / (R.y * k), (p - C).z / (R.z * k)))
        if q.length < 1.0: q = q.normalized(); p = C + V((q.x * R.x * k, q.y * R.y * k, q.z * R.z * k))
        return p

    def meche(root, dirs, L_, w, n=8, ondule=.0, ep_dir=None):
        pts = [root]; p = root.copy()
        for k in range(1, n):
            t = k / (n - 1)
            dv = dirs(t); p = dehors(p + dv.normalized() * (L_ / (n - 1))); pts.append(p)
        nor = (root - C).normalized() if ep_dir is None else ep_dir
        ms.append(L.tube('Ace_meche', pts, w, 0, seg=8, plat=.32, epais=nor,
                         rfun=lambda t, w=w: w * (1 - t) ** 1.15 * (1 + .35 * math.sin(t * 3.0))))

    # mèches du dessus et de l'arrière : retombent, pointes qui s'écartent
    for d in L.fib_sphere(90):
        if d.z < -.3 or (d.y < -.3 and d.z < .62): continue
        root = surf(d) * 1.0; side = V((d.x, d.y, 0)).normalized() if abs(d.x) + abs(d.y) > .02 else V((0, 1, 0))
        L_ = rnd.uniform(.34, .5) if d.z < .55 else rnd.uniform(.26, .4)
        ph = rnd.uniform(0, 6.28); kick = rnd.uniform(.5, 1.1)
        meche(root, lambda t, d=d, side=side, ph=ph, kick=kick: d * .45 * (1 - t) + V((0, 0, -1)) * (.55 + t) + side * (kick * t * t) +
              side.cross(V((0, 0, 1))) * .25 * math.sin(ph + t * 4), L_, rnd.uniform(.08, .11))
    # frange : grosses mèches pointues sur le front, entre et au-dessus des yeux
    for (x, l, w, dx) in ((-.2, .30, .09, -.08), (-.11, .27, .1, -.03), (-.02, .24, .095, .03), (.07, .27, .1, .06), (.16, .3, .09, .1), (-.27, .34, .08, -.1), (.25, .34, .08, .12)):
        d = V((x / R.x, -.75, .55)).normalized(); root = surf(d)
        meche(root, lambda t, dx=dx: V((dx, -.35 * (1 - t), -1.0)), l, w, ep_dir=V((0, -1, .15)))
    o = L.join('Ace_cheveux', [L.apply_tf(m) for m in ms])
    for p in o.data.polygons: p.use_smooth = True
    return L.set_mat(o, L.toon('Ace_cheveux', A.NOIR_CH, ombre=.6, brillant=(.93, 5.0)))


def mains(P):
    out = []
    for s in (1, -1):
        w = P[8] if s == 1 else P[11]
        a = w + V((.0, -.0, .03)); b = w + V((.02 * s, -.05, -.11))
        out.append(L.skin_body('Ace_poing', [a, b], [(0, 1)], [(.06, .058), (.085, .072)], subdiv=1))
        out.append(L.skin_body('Ace_pouce', [b + V((-.05 * s, -.02, .05)), b + V((-.03 * s, -.07, .03))], [(0, 1)], [(.025, .025), (.022, .022)], subdiv=1))
    return L.set_mat(L.join('Ace_mains', out), L.toon('Ace_peau', A.PEAU))


def traits_corps(corps_o):
    m = L.toon('Ace_trait', (.5, .24, .17), ombre=1.0); D = []
    for s in (1, -1):
        X = lambda pts: [(s * x, z) for (x, z) in pts]
        D.append(L.decal('Ace_pecto_tr', X(L.trait([(.02, 1.14), (.07, 1.115), (.14, 1.12), (.2, 1.15), (.22, 1.19)], .006, .008, .012)), corps_o, m))
        D.append(L.decal('Ace_clavicule', X(L.trait([(.05, 1.37), (.12, 1.385), (.2, 1.38)], .005, .002, .007)), corps_o, m))
        for z in (1.055, .985):
            D.append(L.decal('Ace_abdo', X(L.trait([(.02, z), (.055, z - .008), (.08, z + .004)], .005, .003, .007)), corps_o, m))
        D.append(L.decal('Ace_oblique', X(L.trait([(.15, 1.08), (.13, .98), (.1, .92)], .005, .002, .006)), corps_o, m))
    D.append(L.decal('Ace_ligne_blanche', L.trait([(0, 1.12), (0, 1.03), (0, .95)], .004, .002, .006), corps_o, m))
    D.append(L.decal('Ace_nombril', L.trait([(-.008, .935), (.0, .925), (.008, .935)], .005, .005), corps_o, m, coupe=1))
    return D


def construire():
    L.STYLE.clear(); L.STYLE.update(dessin=True, subdiv=1)
    L.reset()
    corps_o, P = A.corps()
    te = tete(); vis = visage(te); ch = cheveux(); mn = mains(P)
    sh, bo, pt = A.short_bottes(P)
    acc = A.accessoires(corps_o, sh, P); tat = A.tatouage(corps_o, P); tr = traits_corps(corps_o); chap = A.chapeau(corps_o)
    dec = L.coll('Ace_decalques'); c = L.coll('Ace')
    noms_dec = {o.name for o in vis + tr + pt + [tat]}
    for o in list(bpy.context.scene.collection.objects):
        if o.name.startswith('Ace'):
            bpy.context.scene.collection.objects.unlink(o)
            (dec if o.name in noms_dec or o.name.startswith(('Ace_rousseur', 'Ace_badge')) else c).objects.link(o)
    L.freestyle(exclure=dec, epais=2.4)
    return c
