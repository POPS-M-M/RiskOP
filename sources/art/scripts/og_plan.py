"""Onigashima — plan de masse et plan de production (île 27 de la production, 24e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/onigashima.json. Sources (consultées le 06/12/2026) : site officiel one-piece.com, « The Secret of
Onigashima!? » ; ComicBook.com, « One Piece Reveals Onigashima ».
  [C] l'île est bâtie autour du crâne d'un être gigantesque semblable à Oars ; une épée immense est plantée à côté, peut-être dans
      les restes du corps ; le contour de l'île évoque un crâne ; l'île est bien plus luxueuse que le reste du pays des Wa.
  [C?] (de mémoire) château du chef pirate au sommet du crâne (« Skull Dome ») ; cornes au sommet du crâne ; architecture du pays
      des Wa ; torii ; quais.
  [I] disposition, tailles, couleurs ; ville de bâtiments wa luxueux (dorures, lanternes), port au niveau 4.
Exclus : personnages, Jolly Roger et emblème d'équipage, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Onigashima'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

CRANE = (-1.0, 2.0, 7.0)              # [C : crâne géant] (x, y, rayon) [position I]
EPEE = (9.0, -3.0)                    # [C : épée immense plantée à côté] [position I]
PORT_A = D(200)                       # [I] quais à l'ouest
PORT4_A = D(-40)                      # [I] port du niveau 4 au nord-est


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.6 + .5 * math.sin(x * .3 + .4) * math.cos(y * .27) + .3 * math.sin(x * .7 - y * .5)
    dc = math.hypot(x - CRANE[0], y - CRANE[1])
    h += 2.2 * (1 - ss(CRANE[2], CRANE[2] + 5, dc))                                  # butte rocheuse sous le crâne
    port = angd(th, PORT_A) < .3 or angd(th, PORT4_A) < .22
    k = ss(.82, .97, q) if not port else ss(.9, .99, q); edge = .3 if port else -.5
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .3 and q > .82: return 'port'
    if angd(th, PORT4_A) < .22 and q > .82: return 'port4'
    dc = math.hypot(x - CRANE[0], y - CRANE[1])
    if dc < CRANE[2] + .8: return 'crane'
    if math.hypot(x - EPEE[0], y - EPEE[1]) < 1.8: return 'epee'
    if q > .86: return 'roche'
    return 'ville'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('ville', 'port', 'port4'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - CRANE[0], y - CRANE[1]) < CRANE[2] + 1.6: return True
    if abs(y - CRANE[1]) < .7 and x < CRANE[0]: return True                             # allée des torii vers le port ouest
    return False


def batiments(seed=2727):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(14000):
        x, y = rnd.uniform(-26, 26), rnd.uniform(-26, 26); z_ = zone(x, y)
        if z_ not in ('ville', 'port', 'port4'): continue
        t = 'machiya' if rnd.random() < .7 else 'minka'
        if z_ in ('port', 'port4'): t = 'entrepot'
        s = {'machiya': .62, 'minka': .72, 'entrepot': .8}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        dc = math.hypot(x - CRANE[0], y - CRANE[1])
        lv = 4 if z_ == 'port4' else (1 if (dc < 11 or z_ == 'port') else (2 if dc < 15 else 3))
        ang = round(math.atan2(CRANE[1] - y, CRANE[0] - x) / (math.pi / 2)) * (math.pi / 2)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (t == 'machiya' and rnd.random() < .5), niveau=lv, zone=z_))
    return out


def arbres(seed=2772):
    """[I] pins et cerisiers dans la ville, pins noirs sur les rochers"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(6000):
        x, y = rnd.uniform(-26, 26), rnd.uniform(-26, 26); z_ = zone(x, y)
        if z_ not in ('ville', 'roche'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3 or math.hypot(x - CRANE[0], y - CRANE[1]) < CRANE[2] + 1.4: continue
        if rnd.random() < (.05 if z_ == 'ville' else .08): out.append((x, y, .7 + .4 * rnd.random(), 'sakura' if (z_ == 'ville' and rnd.random() < .4) else 'pin', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('R', R, 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), BADGE25, 'crane', zone(*CRANE[:2]), 'epee', zone(*EPEE), round(height(*EPEE), 1))
