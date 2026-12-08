"""Skypiea — plan de masse et plan de production (île 23, procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/skypiea.json. Sources (consultées le 06/12/2026) : One Piece Wiki « Shandian Village » (sections
Upper Yard, Giant Jack, Shandora, cloche) ; Sportskeeda, « Cloud End » ; la page « Skypiea » du wiki n'a pas pu être lue.
  [C] Skypiea repose sur une immense masse de nuages fossilisés ; zones : Porte du Ciel, île des Anges, plage des Anges, rue Lovely,
      maison de Gan Fall, Upper Yard, village caché dans les nuages, Wagomuland ; infrastructure en grande partie faite de nuages.
  [C] Upper Yard : l'autre moitié de Jaya, montée au ciel il y a 400 ans, bien plus grande que l'île des Anges ; arbres et animaux
      géants ; autel sacrificiel ; route lactée (Milky Road) vers l'île des Anges ; haricot géant Giant Jack au centre, qui perce les
      ruines de l'ancienne cité de Shandora ; la cloche d'or de Shandora repose sur un nuage voisin.
  [C] village shandia : habitations en forme de tipi, routes bordées de mâts totems.
  [C?] maisons rondes en nuage de l'île des Anges (de mémoire).
  [I] disposition, tailles, cloche posée sur un nuage en haut du haricot, Porte du Ciel au niveau 4.
Exclus : personnages, animaux géants identifiables, navire Maxim, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Skypiea'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

UPPER = (-5.0, -6.0, 15.0)              # [C : Upper Yard, plus grande que l'île des Anges] [position I]
JACK = (-7.5, -11.0)                     # [C : Giant Jack au centre de l'Upper Yard] [I]
SHANDORA = (-7.5, -11.0, 6.5)           # [C : ruines percées par le haricot]
AUTEL = (-15.0, -1.0)                    # [C : autel sacrificiel]
ANGES = (14.0, 11.0, 7.5)               # [C : île des Anges] [I]
SHANDIA = (-15.0, 14.0, 4.5)            # [C : village caché dans les nuages, tipis, totems]
PORTE = D(60)                            # [C : Porte du Ciel] (niveau 4) [I]
MER_Z, NUAGE_Z, SOL_Z = .6, 1.4, 2.4    # mer blanche, nuages d'île, sol de l'Upper Yard


def up_d(x, y): return math.hypot(x - UPPER[0], y - UPPER[1]) / (UPPER[2] * (1 + .08 * math.sin(math.atan2(y - UPPER[1], x - UPPER[0]) * 5 + 1)))
def an_d(x, y): return math.hypot(x - ANGES[0], y - ANGES[1]) / (ANGES[2] * (1 + .06 * math.sin(math.atan2(y - ANGES[1], x - ANGES[0]) * 6)))
def sh_d(x, y): return math.hypot(x - SHANDIA[0], y - SHANDIA[1]) / SHANDIA[2]


def route_d(x, y):
    """[C : route lactée de l'île des Anges à l'Upper Yard] tracé [I]"""
    ax, ay = ANGES[0] - 5, ANGES[1] - 4; bx, by = UPPER[0] + 9, UPPER[1] + 8
    dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L / L))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = MER_Z                                                                           # mer blanche (nuage de mer)
    u = up_d(x, y)
    if u < 1.15: h = max(h, MER_Z + (SOL_Z - MER_Z) * (1 - ss(.9, 1.12, u)) + .5 * (1 - ss(.2, .9, u)) * (.6 + .4 * math.sin(x * .5) * math.cos(y * .4)))
    a = an_d(x, y)
    if a < 1.15: h = max(h, MER_Z + (NUAGE_Z - MER_Z) * (1 - ss(.9, 1.12, a)))
    if sh_d(x, y) < 1.15: h = max(h, MER_Z + (NUAGE_Z - MER_Z) * (1 - ss(.9, 1.12, sh_d(x, y))))
    if route_d(x, y) < 1.0: h = max(h, MER_Z + .35)
    if q > .94: h = h + (-1.8 - h) * ss(.94, 1, q)
    return h


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if q > .94: return 'bord'
    if up_d(x, y) < .92:
        if math.hypot(x - SHANDORA[0], y - SHANDORA[1]) < SHANDORA[2]: return 'shandora'
        if math.hypot(x - AUTEL[0], y - AUTEL[1]) < 2.2: return 'autel'
        return 'upper'
    if an_d(x, y) < .92: return 'anges'
    if sh_d(x, y) < .92: return 'shandia'
    if route_d(x, y) < .9: return 'route'
    return 'mer_blanche'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('anges', 'shandia', 'shandora'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - JACK[0], y - JACK[1]) < 3.0: return True
    if z_ == 'anges' and math.hypot(x - ANGES[0], y - ANGES[1]) < 1.6: return True
    return False


def batiments(seed=2323):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(14000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        t = {'anges': 'maison_nuage', 'shandia': 'tipi', 'shandora': 'ruine'}.get(z_)
        if t is None: continue
        s = {'maison_nuage': .5 + .15 * rnd.random(), 'tipi': .45, 'ruine': .8 + .3 * rnd.random()}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .22 for px, py, ps in pris): continue
        if t == 'ruine' and rnd.random() < .4: continue
        pris.append((x, y, s))
        if t == 'maison_nuage': lv = 1 if an_d(x, y) < .62 else 2
        elif t == 'tipi': lv = 2 if sh_d(x, y) < .6 else 3
        else: lv = 1
        ang = math.atan2(-y, -x) + math.pi
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .85, d=2 * s * .85, type=t, etages=1 + (rnd.random() < .3), niveau=lv, zone=z_))
    return out


def arbres(seed=2332):
    """[C : arbres géants de l'Upper Yard] jungle géante ; palmiers de la plage des Anges [I]"""
    rnd = random.Random(seed); out = []
    for k in range(9000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6: continue
        if z_ == 'upper' and math.hypot(x - SHANDORA[0], y - SHANDORA[1]) > SHANDORA[2] + 1.5 and math.hypot(x - AUTEL[0], y - AUTEL[1]) > 3.5 and rnd.random() < .075: out.append((x, y, 1.0 + .6 * rnd.random(), 'geant', 1))
        elif z_ == 'anges' and an_d(x, y) > .75 and rnd.random() < .03: out.append((x, y, .8, 'palmier', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'jack', zone(*JACK), 'autel', zone(*AUTEL), 'porte', zone(*at_coast(PORTE, .88)))
