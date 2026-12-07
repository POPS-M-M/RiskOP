"""Île de Karakuri — plan de masse et plan de production (île 43 de la production, 42e de la liste ; procédure art/PROCEDURE_ILE.md,
06/12/2026). Fiche canonique : art/data/fiches/ile_de_karakuri.json. Source (consultée le 06/12/2026) : Sportskeeda Wiki,
« Karakuri Island in One Piece ».
  [C] île de Paradise, dans le « pays du futur » Baldimore, spécialisé dans la technologie avancée (cyborgs, structures mécaniques) ;
      patrie de Vegapunk ; Tsukimi y a construit ses automates.
  [C] la plus haute montagne porte deux boulons géants plantés dedans, qui marquent le système de chauffage souterrain (clin d'œil
      au monstre de Frankenstein) ; le laboratoire de Vegapunk, plein d'expériences inachevées et d'inventions.
  [C?] île d'hiver enneigée (de mémoire).
  [I] emplacements, formes, couleurs ; l'île est montrée avant l'explosion du laboratoire (montagne et boulons intacts).
Exclus : personnages, animaux et cyborgs, emblèmes, inscriptions, navires identifiables.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Île de Karakuri'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

MONT = (9.0, -10.0, 8.5, 15.0)          # [C] plus haute montagne ; (x, y, r, h) [I]
BOULONS = [D(200), D(-10)]              # [C] deux boulons géants plantés de part et d'autre ; [I] directions depuis le sommet
LABO = (-9.0, -12.0)                    # [C] laboratoire de Vegapunk ; place [I]
VILLE = (-3.0, 7.0, 9.0)                # [C] Baldimore ; [I] ville mécanique
PORT_A = D(130)


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.3 + .45 * math.sin(x * .3 + .4) * math.cos(y * .27) + .25 * math.sin(x * .7 - y * .5)
    mx, my, mr, mh = MONT; d = math.hypot(x - mx, y - my)
    m = mh * (1 - ss(0, mr * (1 + .12 * math.sin(math.atan2(y - my, x - mx) * 4 + 1)), d)) ** 1.25
    h = max(h, 1.0 + m)
    if math.hypot(x - VILLE[0], y - VILLE[1]) < VILLE[2]: h = h * .3 + 1.3 * .7
    if math.hypot(x - LABO[0], y - LABO[1]) < 4: h = h * .3 + 1.4 * .7
    port = angd(th, PORT_A) < .25
    k = ss(.86, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .25 and q > .84: return 'port'
    mx, my, mr, mh = MONT; d = math.hypot(x - mx, y - my)
    if d < mr * .85: return 'montagne'
    if math.hypot(x - LABO[0], y - LABO[1]) < 4: return 'labo'
    if math.hypot(x - VILLE[0], y - VILLE[1]) < VILLE[2]: return 'ville'
    if q > .9: return 'rivage'
    return 'neige'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('ville', 'port', 'neige'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    return False


def batiments(seed=4343):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(15000):
        x, y = rnd.uniform(-28, 28), rnd.uniform(-28, 28); z_ = zone(x, y)
        if z_ == 'neige' and rnd.random() < .996: continue
        t = {'ville': 'meca', 'port': 'meca', 'neige': 'atelier'}.get(z_)
        if t is None: continue
        if z_ == 'ville' and rnd.random() < .1: t = 'usine'
        s = {'meca': .6, 'atelier': .7, 'usine': .95}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .3 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d = math.hypot(x - VILLE[0], y - VILLE[1])
        lv = 1 if d < 4 else (2 if z_ in ('ville', 'port') else 3)
        ang = round(math.atan2(VILLE[1] - y, VILLE[0] - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .5), niveau=lv, zone=z_))
    return out


def arbres(seed=4303):
    """[C?] hiver ; [I] sapins enneigés"""
    rnd = random.Random(seed); out = []; Bt = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-28, 28), rnd.uniform(-28, 28); z_ = zone(x, y)
        if z_ not in ('neige', 'montagne'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in Bt): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        if z_ == 'montagne' and height(x, y) > 7: continue
        if rnd.random() < (.07 if z_ == 'neige' else .05): out.append((x, y, .8 + .5 * rnd.random(), 'sapin', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    print(len(arbres()), 'arbres', 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'mont', zone(*MONT[:2]), round(height(*MONT[:2]), 1), 'labo', zone(*LABO))
