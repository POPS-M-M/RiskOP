"""Lodestar — plan de masse et plan de production (île 25 de la production, 22e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/lodestar.json. Sources (consultées le 06/12/2026) : OP Fanpage « Lodestar Island Mystery » ;
Sportskeeda « The Lodestar Island is just as important… » (la page « Lodestar Island » du One Piece Wiki n'a pas pu être lue).
  [C] dernière île du Nouveau Monde que le Log Pose peut indiquer, avant-dernière de Grand Line ; toutes les routes de Grand Line
      y convergent ; l'équipage de Roger y est arrivé le premier (il y a 39 ans) ; au-delà, une île que le Log Pose ne capte pas.
  [C] l'œuvre ne montre pas l'île en détail : son relief et ses bâtiments ne sont pas connus.
  [I] tout le décor : île « pierre d'aimant » (nom anglais lodestar ↔ lodestone) avec un grand piton de magnétite sombre veiné
      de rouille, veines de minerai, mines, ville portuaire d'escale au sud, place à rose des vents, observatoire au cap ouest
      (niveau 4) tourné vers le large, forêt de pins.
Exclus : personnages, Jolly Roger, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Lodestar'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

PITON = (11.0, -15.0, 8.0, 17.0)       # (x, y, rayon, hauteur) du piton de magnétite [I]
PLACE = (-3.0, 6.0, 2.6)              # place à rose des vents [I]
PORT_A = D(70)                        # port au sud-sud-est [I]
OBS_A = D(185)                        # cap de l'observatoire (niveau 4) [I]
MINES = [(4.0, -18.5), (16.5, -8.0), (18.0, -20.0)]   # entrées de mines au pied du piton [I]


def d_piton(x, y):
    px, py, pr, ph = PITON; a = math.atan2(y - py, x - px)
    return math.hypot(x - px, y - py) / (pr * (1 + .14 * math.sin(a * 3 + .7) + .07 * math.sin(a * 7)))


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.3 + .45 * math.sin(x * .22 + .4) * math.cos(y * .19) + .25 * math.sin(x * .6 - y * .4)
    h += 2.2 * ss(0, -22, y) * (1 - ss(.6, .95, q))                                         # le nord se relève vers le piton
    u = d_piton(x, y)
    if u < 1.6: h += PITON[3] * (1 - ss(0, 1.0, u)) ** 1.6 + 2.0 * (1 - ss(.9, 1.6, u))
    if math.hypot(x - PLACE[0], y - PLACE[1]) < PLACE[2] + .6: h = 1.4
    port = angd(th, PORT_A) < .32
    k = ss(.86, .98, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .32 and q > .84: return 'port'
    u = d_piton(x, y)
    if u < .75: return 'piton'
    if u < 1.15: return 'eboulis'
    if math.hypot(x - PLACE[0], y - PLACE[1]) < PLACE[2]: return 'place'
    if angd(th, OBS_A) < .2 and q > .7: return 'cap'
    if q > .9: return 'rivage'
    if y > -6 and q < .86: return 'ville'
    return 'foret'


def route_d(x, y):
    """[I] grand-rue du port à la place, route vers les mines, route du cap"""
    px, py = PLACE[0], PLACE[1]; hx, hy = at_coast(PORT_A, .84); cx, cy = at_coast(OBS_A, .78)
    def seg(ax, ay, bx, by):
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L / L)); return math.hypot(x - ax - t * dx, y - ay - t * dy)
    return min(seg(px, py, hx, hy), seg(px, py, MINES[0][0], MINES[0][1] + 3), seg(px, py, cx, cy), abs(math.hypot(x - px, y - py) - 9.0) if y > -3 else 9)


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('ville', 'port', 'foret'): return True
    if route_d(x, y) < .9 or math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.2: return True
    return False


def batiments(seed=2525):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(16000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ == 'foret' and rnd.random() < .93: continue
        t = 'entrepot' if z_ == 'port' else ('maison' if rnd.random() < .8 else 'auberge')
        if z_ == 'foret': t = 'cabane'
        s = {'maison': .62, 'auberge': .85, 'entrepot': .95, 'cabane': .5}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d0 = math.hypot(x - PLACE[0], y - PLACE[1])
        lv = 1 if (d0 < 8 or z_ == 'port') else (2 if z_ == "ville" and d0 < 17 else 3)
        ang = math.atan2(PLACE[1] - y, PLACE[0] - x)
        ang = round(ang / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .55) + (t == 'auberge'), niveau=lv, zone=z_))
    return out


def arbres(seed=2552):
    """[I] forêt de pins au nord et sur les pentes ; quelques arbres en ville"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ not in ('foret', 'ville', 'eboulis') or route_d(x, y) < .9: continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.2: continue
        p = {'foret': .2, 'ville': .015, 'eboulis': .05}[z_]
        if rnd.random() < p: out.append((x, y, .7 + .5 * rnd.random(), 'pin' if rnd.random() < .8 else 'rond', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'piton', round(height(PITON[0], PITON[1]), 1), 'cap', zone(*at_coast(OBS_A, .86)), 'mines', [zone(*m) for m in MINES])
