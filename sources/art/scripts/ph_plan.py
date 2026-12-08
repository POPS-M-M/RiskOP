"""Punk Hazard — plan de masse et plan de production (île 28 de la production, 25e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/punk_hazard.json. Source (consultée le 06/12/2026) : Sportskeeda, « Punk Hazard in One Piece ».
  [C] une moitié brûlante (mer de feu pleine d'os de poissons morts autour des terres brûlantes, volcan dont la chaleur a fait fondre
      et déformer les bâtiments voisins) et une moitié glacée (énormes montagnes de glace, vents glacials, port plein de navires
      capturés, rivière vers le port bloquée par des icebergs) ; un lac central, trou où entre l'eau de mer, sépare les deux moitiés ;
      la frontière extérieure est lourdement clôturée et la base militaire est à l'intérieur ; laboratoires et installations
      souterraines côté glace ; gaz toxique partout sauf autour du centre de recherche ; entrée signalée par un panneau à rayures.
  [I] orientation (feu à l'est, glace à l'ouest), formes, tailles, couleurs ; dragon artificiel non modélisé (animal identifiable).
Exclus : personnages, dragon, emblèmes, inscriptions, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Punk Hazard'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

LAC = (0.0, 3.0, 5.0)                 # [C : lac central] (x, y, rayon) [I]
LABO = (-9.5, 3.0)                    # [C : laboratoires côté glace] [I]
VOLCAN = (15.0, -10.0, 7.0, 12.0)     # [C : volcan] (x, y, rayon, hauteur) [I]
BASE_FONDUE = (11.0, 9.0, 5.5)        # [C : bâtiments fondus près du volcan] [I]
GLACE = [(-17.0, -12.0, 6.0, 12.0), (-21.0, 9.0, 4.5, 8.0), (-8.0, -18.0, 4.0, 7.0)]   # [C : montagnes de glace] [I]
PORT_A = D(190)                       # [C : port de la moitié glacée] [position I]


def fissure(x, y):
    """[I] faille sombre nord-sud qui prolonge le lac et sépare les moitiés, interrompue sous les badges"""
    return abs(x - .6 * math.sin(y * .25)) < .7 and not (abs(y - BADGE3D[1]) < 3.2 or abs(y - BADGE25[1]) < 3.0)


def feu(x, y): return x - .6 * math.sin(y * .25) > 0


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.4 + .4 * math.sin(x * .3 + .2) * math.cos(y * .25) + .2 * math.sin(x * .8 - y * .6)
    vx, vy, vr, vh = VOLCAN; dv = math.hypot(x - vx, y - vy)
    if dv < vr * 1.4: h += vh * (1 - ss(0, vr * 1.3, dv)) ** 1.3 - (vh * .55) * (1 - ss(0, 1.8, dv))
    for gx, gy, gr, gh in GLACE:
        dg = math.hypot(x - gx, y - gy) / (gr * (1 + .2 * math.sin(math.atan2(y - gy, x - gx) * 4 + gx)))
        if dg < 1.2: h = max(h, 1.2 + gh * (1 - ss(0, 1.1, dg)) ** 1.2)
    dl = math.hypot(x - LAC[0], y - LAC[1])
    if dl < LAC[2] + 1.5: h = h * ss(LAC[2], LAC[2] + 1.5, dl) - .9 * (1 - ss(LAC[2], LAC[2] + 1.5, dl))
    if fissure(x, y): h = -.9
    port = angd(th, PORT_A) < .25
    k = ss(.86, .97, q) if not port else ss(.92, .99, q); edge = .3 if port else -.4
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if math.hypot(x - LAC[0], y - LAC[1]) < LAC[2] + .3 or fissure(x, y): return 'lac'
    if angd(th, PORT_A) < .25 and q > .84: return 'port'
    if math.hypot(x - LABO[0], y - LABO[1]) < 5.5: return 'labo'
    if feu(x, y):
        if math.hypot(x - VOLCAN[0], y - VOLCAN[1]) < VOLCAN[2]: return 'volcan'
        if math.hypot(x - BASE_FONDUE[0], y - BASE_FONDUE[1]) < BASE_FONDUE[2]: return 'base_fondue'
        return 'rivage_feu' if q > .88 else 'feu'
    for gx, gy, gr, gh in GLACE:
        if math.hypot(x - gx, y - gy) < gr: return 'montagne_glace'
    return 'rivage_glace' if q > .88 else 'glace'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('labo', 'base_fondue', 'glace', 'feu', 'port'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.4: return True
    if math.hypot(x - LABO[0], y - LABO[1]) < 2.8: return True                           # dôme du laboratoire
    return False


def batiments(seed=2828):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(16000):
        x, y = rnd.uniform(-32, 32), rnd.uniform(-32, 32); z_ = zone(x, y)
        if z_ in ('glace', 'feu') and rnd.random() < (.9 if z_ == 'glace' else .965): continue
        t = {'labo': 'labo', 'base_fondue': 'fondu', 'feu': 'fondu', 'glace': 'caserne', 'port': 'hangar'}.get(z_)
        if t is None: continue
        s = {'labo': .8, 'fondu': .75, 'caserne': .8, 'hangar': 1.0}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .45 for px, py, ps in pris): continue
        pris.append((x, y, s))
        lv = {'labo': 1, 'caserne': 2, 'fondu': 3, 'hangar': 4}[t]
        if t == 'caserne' and math.hypot(x - LABO[0], y - LABO[1]) < 10: lv = 1
        if t == 'fondu' and z_ == 'base_fondue': lv = 2
        ang = round(math.atan2(LABO[1] - y, LABO[0] - x) / (math.pi / 2)) * (math.pi / 2)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .7, type=t, etages=1 + (rnd.random() < .5), niveau=lv, zone=z_))
    return out


def arbres(seed=2882):
    """[I] sapins morts givrés côté glace, troncs calcinés côté feu"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(6000):
        x, y = rnd.uniform(-32, 32), rnd.uniform(-32, 32); z_ = zone(x, y)
        if z_ not in ('glace', 'feu'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.4: continue
        if rnd.random() < .04: out.append((x, y, .7 + .4 * rnd.random(), 'givre' if z_ == 'glace' else 'calcine', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('R', R, 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'labo', zone(*LABO), 'volcan', round(height(*VOLCAN[:2]), 1), zone(*VOLCAN[:2]), 'port', zone(*at_coast(PORT_A, .9)))
