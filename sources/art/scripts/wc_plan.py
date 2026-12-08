"""Whole Cake Island — plan de masse et plan de production (refonte du prototype dans la DA actuelle, 08/12/2026).
Fiche canonique : art/data/fiches/whole_cake.json. Sources (consultées le 08/12/2026) : One Piece Wiki « Totland » ;
Sportskeeda Wiki « Whole Cake Island » (résumé du wiki).
  [C] île centrale de Totland, base de Big Mom ; autrefois île ordinaire aux collines rondes, transformée en territoire de
      sucreries, nommée d'après ses gigantesques bâtiments-gâteaux ; Whole Cake Chateau à peu près au milieu, plus grand bâtiment-
      gâteau, surmonté de grands poteaux en forme de bougies ; Sweet City, la capitale, au milieu de l'île au nord-ouest du château,
      bâtiments en bonbons et biscuits, une rivière de jus la traverse, des collines vivantes l'entourent ; Seducing Woods entre la
      périphérie de Sweet City et la côte sud-ouest, cascade de jus de pomme, rivière de jus de melon, maison de Brûlée près de la
      cascade (moulin à eau, murs de biscuit) ; lac Aprico derrière le château (à l'est), qui se jette dans la mer, avec un port ;
      rive sud-ouest couverte de meringue ; baie de l'est aux structures de corail ; grand bâtiment-gâteau sombre au nord-ouest.
  [I] positions exactes, tailles, nombre de maisons, couleurs ; collines vivantes figurées en collines-gâteaux (sans visages).
Exclus : personnages, homies (arbres et objets vivants à visage), lettres « BM » / « BIG MOM », emblème, navires (Tartes),
         copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, D

K = RI.Contour('Whole Cake Island'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

CHATEAU = (4.0, 2.0, 6.2)            # [C : à peu près au milieu, plus grand bâtiment-gâteau]
CITY = (-9.0, -6.0, 9.5)             # [C : Sweet City au milieu, au nord-ouest du château]
BOIS = (-14.0, 14.0, 9.5)            # [C : Seducing Woods entre Sweet City et la côte sud-ouest]
CASCADE = (-9.5, 9.0)                # [C : cascade de jus de pomme dans les bois]
BRULEE = (-7.0, 11.5)                # [C : maison de Brûlée près de la cascade]
LAC = (16.0, 3.0, 5.0)               # [C : lac Aprico derrière le château (est), se jette dans la mer]
PORT_A = D(8)                        # [C : port du lac] embouchure vers l'est
CORAIL_A = D(-38)                    # [C : baie de l'est, structures de corail]
SOMBRE_A = D(-138)                   # [C : bâtiment-gâteau sombre au nord-ouest]
MERINGUE = (D(95), D(175))           # [C : rive sud-ouest couverte de meringue]
COLLINES = [(-21, -10, 3.4), (-17, -19, 3.6), (-6, -21, 3.2), (4, -16, 3.0), (-1, -6.5, 2.4), (-19, 1, 3.0), (-3, 3, 2.2),   # [C : collines vivantes autour de Sweet City]
            (10, -13, 3.6), (19, -8, 3.0), (12, 16, 3.4), (-1, 21, 3.0), (22, 14, 2.6)]                                       # [C : collines rondes d'origine]
RIV_JUS = [(-4, -19), (-6, -12), (-9, -6), (-13, -1), (-20, 3), (-29, 4), (-36, 4)]          # [C : rivière de jus qui traverse Sweet City] (tracé I)
RIV_MELON = [(-9.5, 9.0), (-13, 13), (-18, 18), (-22, 22), (-27, 27)]                       # [C : rivière de jus de melon] (tracé I)
RIV_LAC = [(16.0, 3.0), (24, 4.5), (30, 5.0), (38, 5.0)]


def _seg_d(x, y, pts):
    best = 99
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def riviere(x, y):
    """distance à la rivière la plus proche et sa nature"""
    l = [(_seg_d(x, y, RIV_JUS), 'jus'), (_seg_d(x, y, RIV_MELON), 'melon'), (_seg_d(x, y, RIV_LAC), 'lac')]
    return min(l)


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.0 + .3 * math.sin(x * .2 + 1) * math.cos(y * .17)
    for cx, cy, cr in COLLINES:
        d = math.hypot(x - cx, y - cy); h += 2.8 * (1 - ss(cr * .3, cr * 1.25, d))
    db = math.hypot(x - CASCADE[0] + 1.8, y - CASCADE[1] + 2.2); h += 3.6 * (1 - ss(1.6, 4.0, db))      # butte de la cascade
    dc = math.hypot(x - CHATEAU[0], y - CHATEAU[1]); h = h * ss(CHATEAU[2], CHATEAU[2] + 2, dc) + 1.4 * (1 - ss(CHATEAU[2], CHATEAU[2] + 2, dc))
    dl = math.hypot(x - LAC[0], y - LAC[1])
    d, kind = riviere(x, y)
    w = .9 if kind != 'lac' else 1.2
    if dl < LAC[2]: h = min(h, -.5 - .5 * (1 - dl / LAC[2]))
    elif d < w: h = min(h, -.35)
    elif d < w + 1.2: h = min(h, h * ss(w, w + 1.2, d) + .3 * (1 - ss(w, w + 1.2, d)))
    k = ss(.86, .985, q); edge = .25
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if math.hypot(x - LAC[0], y - LAC[1]) < LAC[2]: return 'lac'
    d, kind = riviere(x, y)
    if d < (.9 if kind != 'lac' else 1.2): return 'riv_' + kind
    if q > .9:
        if MERINGUE[0] < th < MERINGUE[1]: return 'meringue'
        if angd(th, CORAIL_A) < .28: return 'corail'
        if angd(th, PORT_A) < .2: return 'port'
        return 'plage'
    if math.hypot(x - CHATEAU[0], y - CHATEAU[1]) < CHATEAU[2] + .4: return 'chateau'
    if math.hypot(x - CHATEAU[0], y - CHATEAU[1]) < CHATEAU[2] + 2.6: return 'parvis'
    if math.hypot(x - BOIS[0], y - BOIS[1]) < BOIS[2] or (x < -3 and y > 5 and q > .45): return 'bois'
    if math.hypot(x - CITY[0], y - CITY[1]) < CITY[2]: return 'city'
    for cx, cy, cr in COLLINES:
        if math.hypot(x - cx, y - cy) < cr * .8: return 'colline'
    return 'pres'


def rue_d(x, y):
    """[I] avenues de Sweet City : rayons depuis la place, rocade, allée vers le château"""
    a = math.atan2(y - CITY[1], x - CITY[0]); d = math.hypot(x - CITY[0], y - CITY[1])
    ray = min(angd(a, b) for b in (D(20), D(110), D(200), D(290))) * d
    av = _seg_d(x, y, [(CITY[0], CITY[1]), (CHATEAU[0], CHATEAU[1])])
    return min(ray, abs(d - 5.5), av)


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('city', 'pres', 'port', 'parvis'): return True
    if rue_d(x, y) < .55 or math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.8: return True
    if math.hypot(x - CITY[0], y - CITY[1]) < 1.8: return True
    if z_ == 'parvis': return True
    return False


def batiments(seed=1210):
    """[C : bâtiments en bonbons et biscuits, Sweet City] niveau 1 = cœur de Sweet City"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(30000):
        x, y = rnd.uniform(-34, 34), rnd.uniform(-34, 34); z_ = zone(x, y)
        if z_ == 'pres' and rnd.random() < .5: continue
        if z_ == 'pres' and rnd.random() < .93: continue
        s = (.5 + .2 * rnd.random()) if z_ == 'city' else (.62 + .25 * rnd.random())
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s * .8, y + math.sin(b) * s * .8) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        dcity = math.hypot(x - CITY[0], y - CITY[1]); dl = math.hypot(x - LAC[0], y - LAC[1])
        if z_ == 'city': lv = 1 if dcity < 7.0 else 2
        elif dl < 11 or z_ == 'port' or dcity > 25: lv = 4
        else: lv = 3
        t = ['gateau', 'biscuit', 'bonbon'][rnd.randrange(3)]
        ang = math.atan2(CITY[1] - y, CITY[0] - x) + math.pi + rnd.uniform(-.2, .2)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .85, d=2 * s * .75, type=t, etages=1 + rnd.randrange(2), niveau=lv, zone=z_))
    return out


def arbres(seed=121):
    """[C : Seducing Woods, arbres et sucettes] ; arbres-sucettes et barbes à papa dans les prés"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-34, 34), rnd.uniform(-34, 34); z_ = zone(x, y)
        if z_ not in ('bois', 'pres', 'colline', 'city'): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.8: continue
        if math.hypot(x - BRULEE[0], y - BRULEE[1]) < 2.4 or math.hypot(x - CASCADE[0], y - CASCADE[1]) < 2.2: continue
        if z_ == 'city' and rue_d(x, y) < .55: continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .35 for b in B): continue
        if any(math.hypot(x - a, y - b) < .9 for a, b, *_ in out): continue
        p = {'bois': .64, 'pres': .1, 'colline': .08, 'city': .02}[z_]
        if rnd.random() < p:
            kind = ['foret', 'foret', 'sucette', 'barbe'][rnd.randrange(4)] if z_ == 'bois' else ['sucette', 'barbe', 'sucre_orge'][rnd.randrange(3)]
            out.append((x, y, .75 + .45 * rnd.random(), kind, 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('R', R, 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'chateau', zone(*CHATEAU[:2]), 'city', zone(*CITY[:2]), 'cascade', zone(*CASCADE), 'brulee', zone(*BRULEE))
