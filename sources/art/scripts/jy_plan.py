"""Jaya — plan de masse et plan de production (île 39 de la production, 38e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/jaya.json. Source (consultée le 06/12/2026) : One Piece Wiki (Fandom), « Jaya ».
  [C] île de printemps en forme de « U » déchiqueté : à l'origine un crâne, dont plus de la moitié a été projetée dans le ciel par le
      Knock Up Stream ; il n'en reste que les « mâchoires ». Mouth Bay est le passage de mer entre les deux extrémités.
  [C] Mock Town, seule zone urbaine, sur une bande d'allure de station balnéaire ; ville sans loi où se retrouvent les pirates ;
      toits rappelant les toits thaïs à pentes, nombreuses fenêtres rondes de style chinois.
  [C] sur la côte est, la maison de brique de Montblanc Cricket n'est qu'une moitié de maison ; il a masqué la moitié manquante par
      un grand contreplaqué en forme de château, illusion pour les navires qui approchent.
  [C] au sud-est, South Grave : forêt pluviale d'insectes géants et d'oiseaux du sud.
  [I] baie intérieure creusée dans le contour du jeu (contour, zones de clic et coordonnées inchangés), emplacements, formes, couleurs.
Exclus : personnages, animaux et insectes identifiables, emblèmes, inscriptions, navires identifiables.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Jaya'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

BAIE = (8.0, 6.0, -1.0)               # [C] Mouth Bay entre les deux mâchoires ; (x axe, demi-largeur, fond y) [I], ouverte au nord
MOCK = (-13.0, -4.0, 8.5)             # [C] Mock Town ; place [I] (bras ouest)
CRICKET_A = D(-12)                    # [C] maison de Cricket sur la côte est
SOUTH_GRAVE = (13.0, 15.0, 10.0)      # [C] forêt du sud-est
PORT_A = D(-150)                      # [I] port de Mock Town (nord-ouest)


def _baie(x, y):
    """distance signée au bord de la baie (> 0 dedans) ; bords déchiquetés [C U déchiqueté]"""
    bx, bw, by = BAIE
    w = bw * (1 + .18 * math.sin(y * .7) + .1 * math.sin(y * 1.9 + 1)) * (.65 + .35 * ss(by, by - 12, y))
    return min(w - abs(x - bx), by - y + .8 * math.sin(x * 1.3))


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.4 + .5 * math.sin(x * .27 + .4) * math.cos(y * .24) + .3 * math.sin(x * .65 - y * .5)
    sx, sy, sr = SOUTH_GRAVE
    h += 1.6 * (1 - ss(0, sr * 1.2, math.hypot(x - sx, y - sy)))
    mx, my, mr = MOCK
    if math.hypot(x - mx, y - my) < mr: h = h * .4 + 1.3 * .6
    b = _baie(x, y)
    if b > -1.2: h = h * (1 - ss(-1.2, .8, b)) + (-1.8) * ss(-1.2, .8, b)               # falaises basses vers la baie
    port = angd(th, PORT_A) < .25
    k = ss(.86, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1 or _baie(x, y) > .2: return 'mer'
    if angd(th, PORT_A) < .25 and q > .84: return 'port'
    if angd(th, CRICKET_A) < .18 and q > .78: return 'cricket'
    if math.hypot(x - MOCK[0], y - MOCK[1]) < MOCK[2]: return 'ville'
    if _baie(x, y) > -1.2: return 'rivage'
    if math.hypot(x - SOUTH_GRAVE[0], y - SOUTH_GRAVE[1]) < SOUTH_GRAVE[2]: return 'jungle'
    if q > .9: return 'rivage'
    return 'bois'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('ville', 'port', 'bois'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    return False


def batiments(seed=3939):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(15000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ == 'bois' and rnd.random() < .995: continue
        t = {'ville': 'mock', 'port': 'mock', 'bois': 'cabane'}.get(z_)
        if t is None: continue
        if z_ == 'ville' and rnd.random() < .1: t = 'taverne'
        s = {'mock': .62, 'taverne': .9, 'cabane': .5}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .28 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d = math.hypot(x - MOCK[0], y - MOCK[1])
        lv = 1 if d < 4 else (2 if z_ in ('ville', 'port') else 3)
        ang = round(math.atan2(MOCK[1] - y, MOCK[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .45), niveau=lv, zone=z_))
    return out


def arbres(seed=3909):
    """[C] South Grave : forêt pluviale ; [I] bois tropicaux ailleurs, palmiers à Mock Town (station balnéaire)"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(11000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ not in ('jungle', 'bois', 'ville', 'rivage'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        p = {'jungle': .055, 'bois': .018, 'ville': .02, 'rivage': .015}[z_]
        if rnd.random() < p: out.append((x, y, .8 + .5 * rnd.random(), 'geant' if z_ == 'jungle' and rnd.random() < .35 else ('jungle' if z_ in ('jungle', 'bois') else 'palmier'), 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'mock', zone(*MOCK[:2]), 'cricket', zone(*at_coast(CRICKET_A, .88)), 'sg', zone(*SOUTH_GRAVE[:2]), 'baie', zone(8, -15))
