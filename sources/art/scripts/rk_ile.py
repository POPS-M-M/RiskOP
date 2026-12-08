"""RISK OP — outils communs à la production des îles 18 à 53 (procédure art/PROCEDURE_ILE.md).
Ne contient AUCUNE composition d'île : seulement le contour lu dans islands.json, le maillage du sol peint, les rubans
(rues, ponts, quais), l'enregistrement de la scène et l'image du plan de masse. Chaque île garde son plan (<xx>_plan.py),
son relief, ses monuments et son kit propres.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import json, math, os

ART = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TAU = 2 * math.pi
D = math.radians


def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def angd(a, b): return abs((a - b + math.pi) % TAU - math.pi)


class Contour:
    """contour réel de l'île dans le jeu (cote3d de islands.json) : jamais modifié"""
    def __init__(self, nom):
        d = json.load(open(os.path.join(ART, 'data', 'islands.json'), encoding='utf-8'))
        self.isl = [i for i in d['iles'] if i['nom'] == nom][0]
        c = self.isl['cote3d']; self.COAST = [(c[k], c[k + 1]) for k in range(0, len(c), 2)]; self.R = self.isl['rayon']
        self.BADGE3D, self.BADGE25 = (0.0, -9.0), (0.0, .55 * self.R)

    def coast_r(self, th):
        B = len(self.COAST); f = ((th + math.pi) / TAU) * B; i = int(math.floor(f)) % B; j = (i + 1) % B; k = f - math.floor(f)
        return math.hypot(*self.COAST[i]) + (math.hypot(*self.COAST[j]) - math.hypot(*self.COAST[i])) * k

    def pol(self, x, y):
        r = math.hypot(x, y); th = math.atan2(y, x); return r, th, r / self.coast_r(th)

    def at(self, a, k): r = self.coast_r(a) * k; return (math.cos(a) * r, math.sin(a) * r)


def placer(rnd, essais, tirage, ok, pris, marge=.22):
    """placement sans recouvrement : tirage() → (x, y, s, données) ; ok(x, y, s) ; pris = [(x, y, s)…] (complété)"""
    out = []
    for _ in range(essais):
        t = tirage()
        if t is None: continue
        x, y, s, dat = t
        if not ok(x, y, s): continue
        if any(math.hypot(x - px, y - py) < s + ps + marge for px, py, ps in pris): continue
        pris.append((x, y, s)); out.append((x, y, s, dat))
    return out


# ------------------------------------------------------------------ Blender (importé seulement dans les scènes)
def sol(nom, P, couleur, ext, step=.5):
    """maillage du sol sur le contour : hauteur P.height, couleur couleur(x, y, h, zone, q) → couleur linéaire"""
    import bmesh, rk_common as C
    bm = bmesh.new(); colL = bm.verts.layers.float_color.new('Col'); n = int(2 * ext / step) + 1; grid = {}
    for j in range(n):
        for i in range(n):
            x = -ext + i * step; y = -ext + j * step; r, th, q = P.K.pol(x, y)
            if q > 1.1: continue
            h = P.height(x, y); v = bm.verts.new(C.g2b(x, y, h)); grid[(i, j)] = v
            v[colL] = couleur(x, y, h, P.zone(x, y), q)
    for (i, j), v in grid.items():
        qd = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        if all(k in grid for k in qd): bm.faces.new([grid[k] for k in qd])
    M = C.materials(); g = C.mk_obj(nom, bm, C.coll('RK_SOL'), M['peint'], smooth=False)
    g.data.color_attributes.active_color = g.data.color_attributes['Col']; C.normals_up(g); return g


def ruban(B, pts, w, zoff, col, zg, ok=lambda x, y: True, plat=None):
    """ruban lisse (rue, chemin, pont) le long de pts ; plat = altitude fixe (pont), sinon suit le sol + zoff"""
    import rk_common as C
    prev = None
    for k, (x, y) in enumerate(pts):
        x2, y2 = pts[min(k + 1, len(pts) - 1)]; x1, y1 = pts[max(k - 1, 0)]; tx, ty = x2 - x1, y2 - y1; l = math.hypot(tx, ty) or 1
        nx_, ny_ = -ty / l * w / 2, tx / l * w / 2
        za = plat if plat is not None else zg(x + nx_, y + ny_) + zoff; zb = plat if plat is not None else zg(x - nx_, y - ny_) + zoff
        row = (B.bm.verts.new(C.g2b(x + nx_, y + ny_, za)), B.bm.verts.new(C.g2b(x - nx_, y - ny_, zb)))
        B.paint(row, col, .04)
        if prev and ok((x + pts[k - 1][0]) / 2, (y + pts[k - 1][1]) / 2): B.bm.faces.new((prev[0], prev[1], row[1], row[0]))
        prev = row


def dense(pts, pas=.5):
    """re-échantillonne une polyligne tous les 'pas' (pour que les rubans suivent le sol)"""
    out = [pts[0]]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / pas))
        out += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(1, n + 1)]
    return out


def disque(B, cx, cy, r, z, col, seg=40, ry=None):
    import rk_common as C
    ry = ry or r
    vs = [B.bm.verts.new(C.g2b(cx + math.cos(a) * r, cy + math.sin(a) * ry, z)) for a in [k / seg * TAU for k in range(seg)]]
    B.bm.faces.new(vs); B.paint(vs, col, .03); return vs


def finir(slug, lots, etiquette, nb, cnt, t0):
    import bpy, time, rk_common as C
    for Bt in lots: Bt.done()
    os.makedirs(os.path.join(C.ART, 'blender', 'islands'), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(C.ART, 'blender', 'islands', slug + '.blend'))
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.get('rk_25d_seul')]
    per = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
    print(etiquette, 'ok', round(time.time() - t0, 1), 's · bâtiments', nb, cnt, '· triangles', sum(per.values()), per)


def scene(prefixe):
    """nouvelle scène, matériaux, collections, lots par niveau de ville"""
    import rk_common as C, rk_lib as L
    C.new_scene(); M = C.materials()
    LV = {1: C.coll('RK_DECOR'), 2: C.coll('RK_VILLE_2'), 3: C.coll('RK_VILLE_3'), 4: C.coll('RK_VILLE_4')}
    B = {k: L.Batch('%s_ville_%d' % (prefixe, k), LV[k], M['peint']) for k in LV}
    return M, LV, B


# ------------------------------------------------------------------ plan de masse (PIL, sans Blender)
def plan_image(P, slug, titre, couleurs, legende, extra=None, couleur_pt=None, N=None):
    """image du plan de masse : zones (couleurs[zone]), bâtiments par niveau, arbres, numéros, badges, légende
    legende = [(numéro, x, y, texte)…] ; extra(d, X) dessine les monuments ; couleur_pt(x, y, zone) → couleur ou None"""
    from PIL import Image, ImageDraw, ImageFont
    OUT = os.path.join(ART, 'out', slug, 'presentation'); os.makedirs(OUT, exist_ok=True)
    F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)
    N = N or int(P.K.R + 6); S = 16; W = 2 * N * S
    im = Image.new('RGB', (W + 600, max(W, 900)), (246, 241, 230)); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, W), fill=(50, 110, 160))
    X = lambda v: (v + N) * S
    for j in range(4 * N):
        for i in range(4 * N):
            x = -N + (i + .5) / 2; y = -N + (j + .5) / 2; z_ = P.zone(x, y)
            if z_ == 'mer': continue
            c = (couleur_pt(x, y, z_) if couleur_pt else None) or couleurs.get(z_, (180, 180, 160))
            d.rectangle((X(x) - S / 4, X(y) - S / 4, X(x) + S / 4, X(y) + S / 4), fill=c)
    LVC = {1: (176, 60, 50), 2: (204, 132, 70), 3: (150, 112, 168), 4: (64, 80, 190)}
    for b in P.batiments():
        s = max(b['w'], b['d']) / 2; d.rectangle((X(b['x'] - s), X(b['y'] - s * .8), X(b['x'] + s), X(b['y'] + s * .8)), fill=LVC[b['niveau']], outline=(40, 30, 20))
    for a in P.arbres(): d.ellipse((X(a[0] - .4), X(a[1] - .4), X(a[0] + .4), X(a[1] + .4)), fill=(40, 110, 50))
    if extra: extra(d, X)
    for k, x, y, t in legende:
        w = d.textlength(k, font=F(24, True)); d.rounded_rectangle((X(x) - w / 2 - 8, X(y) - 16, X(x) + w / 2 + 8, X(y) + 16), 8, fill=(29, 42, 54))
        d.text((X(x) - w / 2, X(y) - 14), k, font=F(24, True), fill=(255, 255, 255))
    for (x, y), t in ((P.K.BADGE3D, '3D'), (P.K.BADGE25, '2.5D')):
        d.ellipse((X(x - 2.6), X(y - 2.6), X(x + 2.6), X(y + 2.6)), outline=(220, 40, 40), width=4); d.text((X(x) + 44, X(y) - 12), 'badge ' + t, font=F(20, True), fill=(220, 40, 40))
    d.text((20, 18), 'N ↑', font=F(36, True), fill=(255, 255, 255))
    x0 = W + 30; y = 30
    d.text((x0, y), titre.upper(), font=F(36 if len(titre) < 18 else 28, True), fill=(29, 42, 54)); y += 56
    d.text((x0, y), 'Plan de masse (vue de dessus)', font=F(24), fill=(93, 107, 120)); y += 50
    for k, x, yy, t in legende:
        d.rounded_rectangle((x0, y, x0 + 46, y + 32), 8, fill=(29, 42, 54)); d.text((x0 + 23 - d.textlength(k, font=F(20, True)) / 2, y + 4), k, font=F(20, True), fill=(255, 255, 255))
        d.text((x0 + 58, y + 3), t, font=F(18), fill=(29, 42, 54)); y += 40
    y += 10; d.text((x0, y), 'Bâtiments par niveau de ville', font=F(24, True), fill=(29, 42, 54)); y += 36
    for lv in (1, 2, 3, 4):
        d.rectangle((x0, y, x0 + 32, y + 26), fill=LVC[lv], outline=(60, 40, 30)); d.text((x0 + 44, y), 'niveau %d' % lv, font=F(21), fill=(29, 42, 54)); y += 32
    d.ellipse((x0, y + 4, x0 + 30, y + 34), outline=(220, 40, 40), width=4); d.text((x0 + 44, y + 6), "emprise du badge d'armée", font=F(21), fill=(29, 42, 54))
    p = os.path.join(OUT, 'plan_de_masse.png'); im.save(p, optimize=True); print('PLAN', p, im.size); return p
