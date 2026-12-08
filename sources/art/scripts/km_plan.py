"""Royaume de Kamabakka — plan de masse et plan de production (île 19, procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/kamabakka.json. Sources (consultées le 06/12/2026) : One Piece Wiki « Momoiro Island » ;
résumé de l'épisode 419 (daddyjim.com).
  [C] île Momoiro (« rose pêche ») de Paradise, près du royaume de Lulusia ; remplie d'animaux et de plantes roses ; royaume de
      Kamabakka, dirigé par sa « reine » Ivankov ; après la destruction de Baltigo, l'Armée révolutionnaire y a installé sa base
      (chap. 904) ; « pays rose bonbon, où tout est rose et à froufrous » (épisode 419).
  [C?] palais royal du royaume (seulement dans un passage non canonique du wiki : architecture non décrite).
  [I] relief, forêt rose, champs de fleurs, village de cottages à froufrous, palais à coupoles et cœurs, théâtre en plein air,
      base révolutionnaire (niveau 4), port.
Exclus : personnages, animaux identifiables, emblème de l'Armée révolutionnaire, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Royaume de Kamabakka'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

PALAIS = (-3.0, -15.0, 5.5)          # [C? palais] colline nord [I]
THEATRE = (10.0, 6.0, 3.6)           # [I] théâtre en plein air (arène des danses)
BASE = (-15.5, 8.0)                  # [C : base révolutionnaire] (niveau 4) au sud-ouest [I]
PORT_A = D(88)                       # [I] port au sud
LAGON = (15.5, -10.0, 4.0)           # [I] lagon rose
VILLAGE = (1.0, 2.0, 12.5)           # [I] village de cottages


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.0 + .5 * math.sin(x * .23 + 1) * math.cos(y * .19) + .3 * math.sin(x * .41 - y * .37)
    dp = math.hypot(x - PALAIS[0], (y - PALAIS[1]) * 1.2)
    h += 4.2 * (1 - ss(PALAIS[2], PALAIS[2] + 7, dp))                           # colline du palais, sommet plat
    dl = math.hypot(x - LAGON[0], y - LAGON[1]) - LAGON[2]
    if dl < 1.5: h = h * ss(-.5, 1.5, dl) + (-.5) * (1 - ss(-.5, 1.5, dl))
    port = angd(th, PORT_A) < .18
    k = ss(.86, .985, q) if not port else ss(.9, .99, q); edge = .2 if port else -.5
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .18 and q > .86: return 'port'
    if q > .88: return 'plage'
    dl = math.hypot(x - LAGON[0], y - LAGON[1]) - LAGON[2]
    if dl < 0: return 'lagon'
    if dl < 1.0: return 'rive'
    if math.hypot(x - PALAIS[0], (y - PALAIS[1]) * 1.2) < PALAIS[2]: return 'palais'
    if math.hypot(x - THEATRE[0], y - THEATRE[1]) < THEATRE[2] + .6: return 'theatre'
    if math.hypot(x - BASE[0], y - BASE[1]) < 3.6: return 'base'
    if math.hypot(x - VILLAGE[0], y - VILLAGE[1]) < VILLAGE[2]: return 'village'
    if fleurs(x, y) is not None: return 'fleurs'
    return 'foret'


def fleurs(x, y):
    """[I] champs de fleurs en bandes courbes (est et ouest), sinon None"""
    r, th, q = pol(x, y)
    if q > .86 or angd(th, D(180)) > .75 and angd(th, D(-10)) > .45: return None
    return int(math.floor((r + 2 * math.sin(th * 3)) / 1.6)) % 3


def allee_d(x, y):
    """[I] grande allée du port au palais, et anneau du village"""
    pts = [(at_coast(PORT_A, .9)), (1.0, 12.0), (0.0, 2.0), (-2.0, -7.5), (PALAIS[0], PALAIS[1] + 4.0)]
    m = 9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L / L))
        m = min(m, math.hypot(x - ax - t * dx, y - ay - t * dy))
    dv = abs(math.hypot(x - VILLAGE[0], y - VILLAGE[1]) - 8.0)
    return min(m, dv)


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('village', 'foret', 'port', 'fleurs', 'palais', 'base'): return True
    if allee_d(x, y) < .9 or math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6: return True
    if math.hypot(x - PALAIS[0], y - PALAIS[1]) < 4.2: return True
    if math.hypot(x - BASE[0], y - BASE[1]) < 3.0: return True
    if math.hypot(x - THEATRE[0], y - THEATRE[1]) < THEATRE[2] + 1.0: return True
    return False


def batiments(seed=1919):
    rnd = random.Random(seed); out = []; pris = []
    for k in range(8):                                                                       # port
        a = PORT_A + (k - 3.5) * .06; x, y = at_coast(a, .83 + .04 * (k % 2))
        if obstacle(x, y) or any(math.hypot(x - px, y - py) < .75 + ps + .2 for px, py, ps in pris): continue
        pris.append((x, y, .75)); out.append(dict(x=x, y=y, ang=a, w=1.3, d=1.0, type='cottage', etages=1, niveau=1, zone='port'))
    for essai in range(16000):
        x, y = rnd.uniform(-29, 29), rnd.uniform(-29, 29); z_ = zone(x, y)
        if z_ in ('foret', 'fleurs') and rnd.random() < .97: continue
        if z_ == 'palais' and rnd.random() < .5: continue
        s = .62 + .2 * rnd.random(); t = 'villa' if z_ == 'palais' else 'cottage'
        if t == 'villa': s = .9
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .22 for px, py, ps in pris): continue
        pris.append((x, y, s))
        dv = math.hypot(x - VILLAGE[0], y - VILLAGE[1])
        lv = 1 if (z_ == 'village' and dv < 10.5) or z_ == 'port' else (2 if z_ in ('village', 'palais') else 3)
        if z_ == 'base': lv = 4; t = 'caserne'
        ang = math.atan2(VILLAGE[1] - y, VILLAGE[0] - x) + math.pi
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .85, d=2 * s * .72, type=t, etages=1 + (rnd.random() < .35), niveau=lv, zone=z_))
    return out


def arbres(seed=91):
    """[C : plantes roses] forêt rose (arbres en boule, palmiers roses), quelques arbres au village"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ not in ('foret', 'village', 'rive', 'plage', 'fleurs') or allee_d(x, y) < .9: continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .4 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.4: continue
        p = {'foret': .2, 'village': .012, 'rive': .06, 'plage': .02, 'fleurs': .008}[z_]
        if rnd.random() < p: out.append((x, y, .75 + .45 * rnd.random(), 'palmier' if z_ in ('plage', 'rive') or rnd.random() < .15 else 'boule', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'palais', zone(*PALAIS[:2]), round(height(*PALAIS[:2]), 2), 'base', zone(*BASE), 'theatre', zone(*THEATRE[:2]))
