"""Île de Dawn — plan de masse et plan de production (île 26 de la production, 23e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/ile_de_dawn.json. Sources (consultées le 06/12/2026) : Sportskeeda Wiki « Dawn Island in One Piece » ;
les pages du One Piece Wiki (« Dawn Island », « Goa Kingdom ») n'ont pas pu être lues.
  [C] île d'East Blue ; royaume de Goa, surtout des terres agricoles ; la capitale est grande, une ville entourée de montagnes
      vertes ; le mont Colubo, grande montagne verte derrière le village de Fuchsia ; la forêt du milieu entre le Gray Terminal et
      le mont Colubo ; le Gray Terminal, traité comme une décharge ; des vaches aux abords du village.
  [C?] (de mémoire) capitale en deux villes : la Haute Ville noble autour du château, la ville basse (Edge Town) ; un mur sépare la
      ville du Gray Terminal ; village de Fuchsia : port, moulin à vent, maisons basses ; cabane de la famille Dadan dans la montagne.
  [I] disposition, tailles, cabane dans un arbre générique, port de la capitale au niveau 4.
Exclus : personnages, Jolly Roger, navires identifiables, emblème du royaume, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Île de Dawn'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

GOA = (17.0, -14.0)                    # [C : capitale] [position I : nord-est]
MUR_R, HAUTE_R = 11.5, 5.5             # [C? mur de la capitale ; Haute Ville au centre]
COLUBO = (-15.0, -6.0, 11.0, 18.0)     # [C : mont Colubo, derrière Fuchsia] (x, y, rayon, hauteur) [I]
GRAY = (1.5, -25.0, 7.0)               # [C : Gray Terminal, décharge ; C? hors du mur] [I]
FUCHSIA = (-15.0, 20.0, 6.5)           # [C : village de Fuchsia] au sud-ouest [I]
FUCHSIA_PORT = D(122)
GOA_PORT = D(-20)                      # [I] port de la capitale (niveau 4)
CHAMPS = (13.0, 12.0, 13.0)            # [C : terres agricoles] sud-est [I]
DADAN = (-19.0, -10.0)                 # [C? cabane dans la montagne]
CABANE_ARBRE = (-6.0, -14.0)           # [I] cabane perchée générique dans la forêt du milieu


def d_goa(x, y): return math.hypot(x - GOA[0], y - GOA[1])
def colubo_u(x, y):
    a = math.atan2(y - COLUBO[1], x - COLUBO[0]); return math.hypot(x - COLUBO[0], y - COLUBO[1]) / (COLUBO[2] * (1 + .12 * math.sin(a * 3 + .5)))


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.2 + .4 * math.sin(x * .17 + .5) * math.cos(y * .21) + .2 * math.sin(x * .45 - y * .3)
    u = colubo_u(x, y)
    if u < 1.5: h += COLUBO[3] * (1 - ss(0, 1.2, u)) ** 1.5 * (1 + .1 * math.sin(x * 1.3 + y))
    dg = d_goa(x, y)
    if dg < MUR_R + 1: h = max(h, 2.2 + 1.6 * (1 - ss(0, HAUTE_R + 1, dg)))           # colline de la capitale
    if math.hypot(x - GRAY[0], y - GRAY[1]) < GRAY[2]: h = 1.3
    port = angd(th, FUCHSIA_PORT) < .2 or angd(th, GOA_PORT) < .18
    k = ss(.88, .985, q) if not port else ss(.93, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, FUCHSIA_PORT) < .2 and q > .86: return 'port_fuchsia'
    if angd(th, GOA_PORT) < .18 and q > .86: return 'port_goa'
    dg = d_goa(x, y)
    if dg < HAUTE_R: return 'haute_ville'
    if dg < MUR_R - .6: return 'ville_basse'
    if dg < MUR_R + .6: return 'mur'
    if q > .92: return 'rivage'
    if math.hypot(x - GRAY[0], y - GRAY[1]) < GRAY[2]: return 'gray'
    if math.hypot(x - FUCHSIA[0], y - FUCHSIA[1]) < FUCHSIA[2]: return 'fuchsia'
    if colubo_u(x, y) < 1.0: return 'colubo'
    if math.hypot(x - CHAMPS[0], y - CHAMPS[1]) < CHAMPS[2]: return 'champs'
    if x < 6 and y < 4: return 'foret'
    return 'prairie'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('haute_ville', 'ville_basse', 'fuchsia', 'champs', 'port_fuchsia', 'port_goa', 'prairie'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.4: return True
    if d_goa(x, y) < 2.6: return True                                                   # château
    if abs(x - GOA[0]) < .7 and y > GOA[1] and d_goa(x, y) < MUR_R + 1: return True      # grand-rue vers la porte sud
    if math.hypot(x - FUCHSIA[0] - 3.5, y - FUCHSIA[1] + 2.5) < 1.5: return True        # moulin
    return False


def batiments(seed=2626):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(22000):
        x, y = rnd.uniform(-38, 38), rnd.uniform(-38, 38); z_ = zone(x, y)
        if z_ == 'prairie' and rnd.random() < .985: continue
        if z_ == 'champs' and rnd.random() < .95: continue
        t = {'haute_ville': 'noble', 'ville_basse': 'basse', 'fuchsia': 'village', 'port_fuchsia': 'village', 'port_goa': 'entrepot'}.get(z_, 'ferme')
        s = {'noble': .7, 'basse': .5, 'village': .6, 'entrepot': .9, 'ferme': .75}[t]
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + (.25 if t == 'basse' else .35) for px, py, ps in pris): continue
        pris.append((x, y, s))
        lv = {'noble': 1, 'village': 1, 'basse': 2, 'ferme': 3, 'entrepot': 4}[t]
        if t == 'basse' and d_goa(x, y) > 8.8: lv = 3
        cx, cy = (GOA if t in ('noble', 'basse') else FUCHSIA[:2] if t == 'village' else (x + 1, y))
        ang = round(math.atan2(cy - y, cx - x) / (math.pi / 4)) * (math.pi / 4)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (t in ('noble', 'basse') and rnd.random() < .6) + (t == 'noble' and rnd.random() < .4), niveau=lv, zone=z_))
    return out


def arbres(seed=2662):
    """[C : mont Colubo et forêt du milieu, verts] forêt dense ; haies et arbres isolés dans les champs [I]"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(16000):
        x, y = rnd.uniform(-38, 38), rnd.uniform(-38, 38); z_ = zone(x, y)
        if z_ not in ('foret', 'colubo', 'prairie', 'champs'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.4: continue
        if math.hypot(x - DADAN[0], y - DADAN[1]) < 1.6 or math.hypot(x - CABANE_ARBRE[0], y - CABANE_ARBRE[1]) < 1.6: continue
        p = {'foret': .17, 'colubo': .15, 'prairie': .03, 'champs': .008}[z_]
        if rnd.random() < p: out.append((x, y, .8 + .6 * rnd.random(), 'feuillu' if rnd.random() < .7 else 'pin', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('R', R, 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), BADGE25, 'goa', zone(*GOA), 'gray', zone(*GRAY[:2]), 'dadan', zone(*DADAN), 'cabane', zone(*CABANE_ARBRE), 'colubo', round(height(*COLUBO[:2]), 1))
