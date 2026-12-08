"""Impel Down — plan de masse et plan de production (île 24 de la production, 19e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/impel_down.json. Sources (consultées le 06/12/2026) : Sportskeeda Wiki « Impel Down » ;
One Piece Wiki « Gates of Justice » (la page « Impel Down » du wiki n'a pas pu être lue).
  [C] prison sous-marine : grande tour immergée fondée sur le fond de la mer ; au centre de la Calm Belt, entourée de Rois des mers ;
      défendue par des navires de guerre de la Marine ; on y entre par les Portes de la Justice, situées au bord de la Calm Belt ;
      la salle des générateurs qui commande les Portes est au premier étage, avant le niveau 1 ; six niveaux (Enfer pourpre,
      Enfer des bêtes sauvages, Enfer de la faim, Enfer ardent, Enfer glacial, Enfer éternel) et le niveau caché 5,5.
  [C?] partie émergée : énorme tour de pierre grise, massive, à large porte d'accès pour les navires (de mémoire).
  [I] socle rocheux, canal d'accès, quai, casernes de gardiens, entrepôts, tours de guet, mur d'enceinte, cheminées d'aération,
      Portes de la Justice au niveau 4.
Exclus : personnages, Rois des mers, emblème du Gouvernement mondial, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Impel Down'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

TOUR = (-1.0, 3.0)                    # [C? tour émergée] [position I : entre les deux badges]
TOUR_R0, TOUR_R1, TOUR_H = 7.0, 5.6, 22.0   # rayon au pied, rayon au sommet, hauteur [I]
SOCLE_Z = 1.6                         # plateau rocheux [I]
CANAL_Y, CANAL_W = 3.0, 2.0           # canal d'accès des navires vers la porte, à l'est [C? porte pour navires ; tracé I]
PORTES = D(150)                       # [C : Portes de la Justice] au large, sud-ouest (niveau 4) [I]
CHEMINEES = [(-9.5, -2.5), (-8.0, 9.5), (5.5, -6.5)]   # [I] aération (l'Enfer ardent est au niveau 4 sous la mer [C])


def d_tour(x, y): return math.hypot(x - TOUR[0], y - TOUR[1])


def canal(x, y):
    return x > TOUR[0] + TOUR_R0 - .6 and abs(y - CANAL_Y) < CANAL_W


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = SOCLE_Z + .25 * math.sin(x * .35 + 1.1) * math.cos(y * .3) + .15 * math.sin(x * .9 + y * .7)
    if canal(x, y): return -.9
    if x > TOUR[0] + TOUR_R0 - .6 and abs(y - CANAL_Y) < CANAL_W + .6: h = 1.1          # quais
    k = ss(.84, .97, q)
    if q < .97: return h * (1 - k) + .2 * k
    return .2 + (-1.8 - .2) * ss(.97, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if canal(x, y): return 'canal'
    if d_tour(x, y) < TOUR_R0 + .2: return 'tour'
    if x > TOUR[0] + TOUR_R0 - .6 and abs(y - CANAL_Y) < CANAL_W + 2.8 and q < .93: return 'quai'
    if q > .87: return 'roche'
    if d_tour(x, y) < TOUR_R0 + 2.2: return 'parvis'
    return 'garnison'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('garnison', 'quai'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.0: return True
    if any(math.hypot(x - cx, y - cy) < 1.6 for cx, cy in CHEMINEES): return True
    if abs(math.hypot(x - TOUR[0], y - TOUR[1]) - 14.0) < .8: return True               # chemin de ronde intérieur [I]
    return False


def batiments(seed=2424):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(14000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ not in ('garnison', 'quai'): continue
        t = 'entrepot' if z_ == 'quai' else ('caserne' if rnd.random() < .6 else 'bloc')
        s = {'caserne': 1.0, 'bloc': .75, 'entrepot': .95}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .5 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d = d_tour(x, y)
        lv = 1 if (d < 13 or z_ == 'quai') else (2 if d < 18.5 else 3)
        a = math.atan2(y - TOUR[1], x - TOUR[0]); ang = round(a / (math.pi / 2)) * (math.pi / 2) + math.pi
        if z_ == 'quai': ang = -math.pi / 2 if y < CANAL_Y else math.pi / 2
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .62, type=t, etages=1 + (rnd.random() < .5), niveau=lv, zone=z_))
    return out


def tours_guet():
    """[I] tours de guet sur le pourtour du plateau"""
    out = []
    for k in range(10):
        a = k / 10 * TAU + .2
        x, y = at_coast(a, .84)
        if zone(x, y) in ('canal', 'quai') or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 3 or math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 3: continue
        out.append((x, y))
    return out


def arbres(seed=2442):
    """[I] rares buissons sombres dans les failles du rocher (Calm Belt : île nue)"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(5000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30); z_ = zone(x, y)
        if z_ not in ('garnison', 'roche'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .4 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6: continue
        if rnd.random() < .02: out.append((x, y, .6 + .3 * rnd.random(), 'buisson', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres'); print('guet', len(tours_guet()))
    print('R', R, 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), BADGE25, 'tour', zone(*TOUR), 'portes', at_coast(PORTES, .95), 'est', round(K.coast_r(0), 1))
