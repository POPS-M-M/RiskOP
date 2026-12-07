"""Rusukaina — plan de masse et plan de production (île 47 de la production, 46e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/rusukaina.json. Source (consultée le 06/12/2026) : Sportskeeda Wiki, « Rusukaina in One Piece ».
  [C] île de Calm Belt, au nord-ouest d'Amazon Lily ; climat rude ; quarante-huit saisons par an qui changent chaque semaine ;
      beaucoup d'animaux sauvages dangereux ; seul refuge : un arbre que tous les animaux évitent ; l'île a été habitée, mais ses
      habitants n'ont pas survécu au climat et ont disparu.
  [I] les 48 saisons rendues par quatre secteurs de saison visibles en même temps (hiver au nord-ouest, automne au nord-est,
      été tropical au sud-est, printemps au sud-ouest), deux sommets rocheux au nord (comme l'aperçu 2.5D), le grand arbre-refuge
      dans une clairière, les ruines du village abandonné, un petit campement d'entraînement.
Exclus : personnages, animaux (aucune bête représentée), emblèmes, inscriptions.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Rusukaina'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

PICS = [(-11.5, -10.5, 8.5, 13.0), (11.0, -11.5, 7.5, 10.0)]      # (x, y, rayon, hauteur) [I : aperçu 2.5D, deux sommets]
ARBRE = (5.5, 5.0)              # [C] l'arbre que les animaux évitent ; position [I]
RUINES = (-11.0, 9.0)           # [C] habitants disparus → [I] ruines du village
CAMP = (8.5, 11.5)              # [I] campement d'entraînement


def saison(x, y):
    """[I] secteur de saison : 'hiver' NO, 'automne' NE, 'ete' SE, 'printemps' SO (frontières ondulées)"""
    a = math.atan2(y, x) + .25 * math.sin(math.hypot(x, y) * .35)
    if -math.pi < a <= -math.pi / 2: return 'hiver'
    if -math.pi / 2 < a <= 0: return 'automne'
    if 0 < a <= math.pi / 2: return 'ete'
    return 'printemps'


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = .9 + .5 * math.sin(x * .45) * math.cos(y * .4)
    for px, py, pr, ph in PICS:
        d = math.hypot(x - px, y - py) / pr
        h += ph * (1 - ss(0, 1, d)) ** 1.6 * (1 + .12 * math.sin(math.atan2(y - py, x - px) * 5))
    cote = ss(.99, .86, q)
    return h * cote + (-.5) * (1 - cote)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if q > .9: return 'plage' if saison(x, y) in ('ete', 'printemps') else 'roche'
    if height(x, y) > 7.5: return 'sommet'
    if math.hypot(x - ARBRE[0], y - ARBRE[1]) < 3.8: return 'clairiere'
    if math.hypot(x - RUINES[0], y - RUINES[1]) < 5.2: return 'ruines'
    return saison(x, y)


def obstacle(x, y):
    if zone(x, y) not in ('ruines', 'hiver', 'automne', 'ete', 'printemps'): return True
    if height(x, y) > 4: return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - ARBRE[0], y - ARBRE[1]) < 4.5: return True
    return False


def batiments(seed=4747):
    """[C : habitants disparus] maisons en ruine du village abandonné ; [I] campement d'entraînement (tentes)"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(12000):
        camp = len([b for b in out if b['type'] == 'tente']) < 5 and rnd.random() < .3
        c = CAMP if camp else RUINES
        x, y = c[0] + rnd.gauss(0, 1.8 if camp else 3.4), c[1] + rnd.gauss(0, 1.6 if camp else 3.0)
        t = 'tente' if camp else 'ruine'
        s = {'tente': .55, 'ruine': .75, 'tour_ruine': .6}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .5 for px, py, ps in pris): continue
        pris.append((x, y, s))
        dm = math.hypot(x - c[0], y - c[1])
        lv = 1 if dm < 2.5 else (2 if dm < 4.5 else 3)
        ang = rnd.choice((0, math.pi / 2, math.pi, -math.pi / 2)) + rnd.uniform(-.2, .2)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .8, type=t, etages=1, niveau=lv, zone=zone(x, y)))
        if len(out) >= 30: break
    return out


def arbres(seed=4704):
    """[I] végétation de chaque saison : sapins enneigés (hiver), érables rouges (automne), palmiers et arbres de jungle (été),
    cerisiers en fleur et feuillus (printemps) ; rochers ; [C] l'arbre-refuge est construit à part"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(11000):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
        z_ = zone(x, y)
        if z_ in ('mer', 'clairiere', 'sommet'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        p = rnd.random(); s = saison(x, y)
        if z_ in ('roche', 'plage'):
            if p < .04: out.append((x, y, .5 + .4 * rnd.random(), 'rocher' if z_ == 'roche' else ('palmier' if s == 'ete' else 'rocher'), 1))
            continue
        dens = .04 if z_ == 'ruines' else (.066 if height(x, y) < 5 else .035)
        if p < dens:
            kind = {'hiver': 'sapin', 'automne': 'erable', 'ete': rnd.choice(('palmier', 'palmier', 'jungle')), 'printemps': rnd.choice(('cerisier', 'feuillu'))}[s]
            out.append((x, y, .7 + .5 * rnd.random(), kind, 1))
        elif p < dens + .012: out.append((x, y, .5 + .4 * rnd.random(), 'rocher', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), round(height(*BADGE3D), 2), 'badge25', zone(*BADGE25), 'arbre', zone(*ARBRE), 'ruines', zone(*RUINES), 'camp', zone(*CAMP))
