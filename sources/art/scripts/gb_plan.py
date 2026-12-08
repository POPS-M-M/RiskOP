"""Green Bit — plan de masse et plan de production (île 50 de la production, 50e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/green_bit.json. Sources (consultées le 06/12/2026) :
  Scifi-Universe, One Piece saison 17, épisode 12 « Aventure ! L'île des fées, Green Bit ! » (résumé) ;
  One Piece Wiki (Fandom), « Tontatta Kingdom ».
  [C] Green Bit est une immense jungle où poussent des plantes gigantesques ; un bateau s'y est échoué, sa course terminée dans la
      végétation. Le royaume Tontatta est situé juste sous Green Bit (souterrain, plafond de pierre, cascade) ; un passage souterrain
      mène à Dressrosa ; les fleurs y sont de taille normale mais paraissent énormes à côté des maisons ovales des nains.
  [C?] (de mémoire) l'île est reliée à Dressrosa par un long pont de fer ; poissons de combat dans la mer (non représentés).
  [I] pont de fer à poutres en treillis franchissant une crique au nord-est ; colline centrale ; arbres géants à contreforts,
      feuilles géantes, fougères, fleurs ; petites portes ovales au pied des arbres (entrées du royaume souterrain) ; épave générique.
Exclus : personnages (aucun nain), animaux, emblèmes, inscriptions, navire identifiable (épave sans figure de proue).
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Green Bit'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

CRIQUE_A, CRIQUE_W, CRIQUE_R = -0.85, .55, 10.0      # crique du nord-est (angle, demi-ouverture, rayon de départ) [I]
PONT_A = (math.cos(CRIQUE_A) * 7.0, math.sin(CRIQUE_A) * 7.0)        # [C?] pont de fer : culée sur l'île
PONT_B = (math.cos(CRIQUE_A) * 30.0, math.sin(CRIQUE_A) * 30.0)      # sort du territoire vers le large
PONT_Z = 5.5
EPAVE = (-12.0, 9.0, .7)         # [C] bateau échoué dans la végétation ; (x, y, cap) [I]
COLLINE = (-4.0, 2.0, 9.0, 3.2)  # [I] (x, y, rayon, hauteur)


def _crique(x, y):
    a = math.atan2(y, x); r = math.hypot(x, y)
    return angd(a, CRIQUE_A) < CRIQUE_W * (1 + .25 * math.sin(r * .5)) and r > CRIQUE_R


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    if _crique(x, y): return -1.2
    cx, cy, cr, ch = COLLINE
    h = .9 + ch * (1 - ss(0, 1, math.hypot(x - cx, y - cy) / cr)) ** 1.4 + .4 * math.sin(x * .5) * math.cos(y * .45)
    da = angd(math.atan2(y, x), CRIQUE_A) - CRIQUE_W
    if math.hypot(x, y) > CRIQUE_R - 1: h *= ss(0, .25, da)                                     # berges de la crique
    cote = ss(.99, .9, q)
    return h * cote + (-.4) * (1 - cote)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if height(x, y) < 0: return 'crique'
    if q > .92: return 'rive'
    return 'jungle'


def obstacle(x, y):
    if zone(x, y) != 'jungle': return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - EPAVE[0], y - EPAVE[1]) < 4.5: return True
    return False


def batiments(seed=5050):
    """[C : maisons ovales des nains, royaume sous l'île] [I] petites portes ovales au pied des grands arbres (entrées), deux ou
    trois appentis de bois oubliés"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(9000):
        x, y = rnd.uniform(-24, 24), rnd.uniform(-24, 26)
        if obstacle(x, y): continue
        t = 'entree' if rnd.random() < .85 else 'appentis'
        s = {'entree': .5, 'appentis': .6}[t]
        if any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + 1.6 for px, py, ps in pris): continue
        pris.append((x, y, s)); dc = math.hypot(x - COLLINE[0], y - COLLINE[1])
        lv = 1 if dc < 7 else (2 if dc < 13 else 3)
        out.append(dict(x=x, y=y, ang=rnd.uniform(0, 6.28), w=2 * s, d=2 * s * .8, type=t, etages=1, niveau=lv, zone='jungle'))
        if len(out) >= 26: break
    return out


def arbres(seed=5004):
    """[C] jungle immense aux plantes gigantesques ; [I] arbres géants à contreforts, feuilles géantes, fougères, grandes fleurs"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(10000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
        z_ = zone(x, y)
        if z_ not in ('jungle', 'rive'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < 1.3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if math.hypot(x - EPAVE[0], y - EPAVE[1]) < 3.6 or math.hypot(x - PONT_A[0], y - PONT_A[1]) < 2.2: continue
        if angd(math.atan2(y, x), CRIQUE_A) < CRIQUE_W + .25 and math.hypot(x, y) > 5: continue
        p = rnd.random()
        if z_ == 'rive':
            if p < .04: out.append((x, y, .6 + .3 * rnd.random(), 'fougere', 1))
        elif p < .02: out.append((x, y, 1.0 + .6 * rnd.random(), "geant", 1))
        elif p < .06: out.append((x, y, .8 + .5 * rnd.random(), 'feuille', 1))
        elif p < .085: out.append((x, y, .6 + .4 * rnd.random(), 'fougere', 1))
        elif p < .1: out.append((x, y, .7 + .5 * rnd.random(), 'fleur', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'epave', zone(*EPAVE[:2]), 'pontA', zone(*PONT_A), [zone(math.cos(CRIQUE_A) * r, math.sin(CRIQUE_A) * r) for r in (12, 18, 24)])
