"""Nouveau Marineford — plan de masse et plan de production (île 20, procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/nouveau_marineford.json. Source (consultée le 06/12/2026) : One Piece Wiki « Marine Headquarters ».
  [C] nouveau QG de la Marine dans le Nouveau Monde, à l'emplacement de l'ancienne base G-1, tout près de la Red Line ; beaucoup plus
      grand que l'ancien ; forteresse circulaire à trois étages sous le bâtiment principal, avec plus de canons ; arches
      immenses qui montent le long des flancs jusqu'au sommet, chacune portant un petit bâtiment ; bâtiment principal entre les deux
      arches, tour de style pagode comme l'ancien QG ; entrée très proche de la côte ; air rempli de bulles comme à Sabaody
      (réapparition au chap. 700).
  [C] rien d'autre n'a été montré de l'île hors du QG.
  [I] tout le reste : île rocheuse, port militaire, casernes, champs de manœuvre, phare, chantier naval (niveau 4).
Exclus : personnages, emblème et inscriptions de la Marine, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Nouveau Marineford'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

FORT = (0.0, -20.0)                      # [C : forteresse circulaire à trois étages] [position I : au nord, près de la côte]
TIERS = [(8.0, 2.4), (6.1, 2.4), (4.3, 2.4)]   # (rayon, hauteur) des trois étages [I]
ENTREE_A = D(-90)                        # [C : entrée près de la côte] face à la mer, au nord [I]
PORT_A = D(90)                           # [I] port militaire au sud
MANOEUVRE = (14.0, 4.0, 4.2)             # [I] champ de manœuvre est
CHANTIER = (-17.0, 8.0)                  # [I] chantier naval (niveau 4)
PHARE = (D(30), .9)


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.2 + .35 * math.sin(x * .2 + 1.3) * math.cos(y * .23) + .2 * math.sin(x * .5 + y * .3)
    df = math.hypot(x - FORT[0], y - FORT[1])
    h += 1.0 * (1 - ss(8.5, 12, df))                                              # socle rocheux de la forteresse
    if df < 9.0: h = 2.2
    dm = math.hypot(x - MANOEUVRE[0], y - MANOEUVRE[1])
    if dm < MANOEUVRE[2] + 1: h = h * ss(MANOEUVRE[2], MANOEUVRE[2] + 1, dm) + 1.25 * (1 - ss(MANOEUVRE[2], MANOEUVRE[2] + 1, dm))
    port = angd(th, PORT_A) < .3 or angd(th, ENTREE_A) < .22
    k = ss(.86, .985, q) if not port else ss(.92, .99, q); edge = .3 if port else -.4
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORT_A) < .3 and q > .82: return 'port'
    df = math.hypot(x - FORT[0], y - FORT[1])
    if df < 9.0: return 'fort'
    if angd(th, ENTREE_A) < .22 and q > .82: return 'quai_nord'
    if q > .9: return 'roche'
    if df < 10.8: return 'glacis'
    if math.hypot(x - MANOEUVRE[0], y - MANOEUVRE[1]) < MANOEUVRE[2]: return 'manoeuvre'
    if math.hypot(x - CHANTIER[0], y - CHANTIER[1]) < 4.0: return 'chantier'
    if y > -8 and abs(x) < 24: return 'ville'
    return 'lande'


def route_d(x, y):
    """[I] grande avenue du port à la forteresse, rocade"""
    m = abs(x) if -8 < y < at_coast(PORT_A, .84)[1] else 9
    m = min(m, abs(math.hypot(x, y - 6) - 14.5) if y > -4 else 9)
    return m


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('ville', 'lande', 'port', 'chantier'): return True
    if route_d(x, y) < 1.0 or math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8: return True
    if math.hypot(x - CHANTIER[0], y - CHANTIER[1]) < 3.6: return True
    return False


def batiments(seed=2020):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(14000):
        x, y = rnd.uniform(-32, 32), rnd.uniform(-32, 32); z_ = zone(x, y)
        if z_ == 'lande' and rnd.random() < .92: continue
        t = 'caserne' if rnd.random() < .55 else 'bloc'
        if z_ == 'port': t = 'entrepot'
        s = {'caserne': 1.05, 'bloc': .75, 'entrepot': 1.0}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .55 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d0 = math.hypot(x, y - 6)
        lv = 1 if (z_ in ('ville', 'port') and d0 < 12) else (2 if z_ in ('ville', 'port') else 3)
        ang = (math.pi / 2 if abs(x) < 3 else (0 if x < 0 else math.pi)) if z_ != 'port' else math.atan2(y, x)
        ang = round((math.atan2(6 - y, -x) + math.pi) / (math.pi / 2)) * (math.pi / 2) if z_ == 'ville' else ang
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .6, type=t, etages=2 + (rnd.random() < .4), niveau=lv, zone=z_))
    return out


def arbres(seed=2002):
    """[I] pins et buissons sur la lande, alignements le long de l'avenue"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(7000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33); z_ = zone(x, y)
        if z_ not in ('lande', 'ville', 'glacis') or route_d(x, y) < 1.0: continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .4 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6: continue
        p = {'lande': .12, 'ville': .01, 'glacis': .03}[z_]
        if rnd.random() < p: out.append((x, y, .7 + .4 * rnd.random(), 'pin' if rnd.random() < .6 else 'rond', 1))
    for y in range(-6, 24, 2):
        for sx in (-1.6, 1.6):
            if zone(sx, y) == 'ville' and math.hypot(sx - BADGE3D[0], y - BADGE3D[1]) > 2.8: out.append((sx, y, .7, 'rond', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'fort', zone(*FORT), round(height(*FORT), 2), 'nord', round(K.coast_r(-math.pi / 2), 1))
