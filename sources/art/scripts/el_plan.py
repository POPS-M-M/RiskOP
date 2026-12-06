"""Enies Lobby — plan de masse et plan de production (île 21, procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/enies_lobby.json. Source (consultée le 06/12/2026) : One Piece Wiki « Enies Lobby ».
  [C] « île du jour sans nuit » : il n'y fait jamais nuit ; une grande cascade coule sous l'île vers un immense vide noir ; hormis
      un pont de terre vers la mer, l'île flotte au-dessus de ce trou dans l'océan ; gare du train des mers (Day Station) devant
      la porte principale ; porte principale puis porte de l'île principale ; ville centrale de bâtiments bruns comme en argile,
      de hauteurs variées ; bâtiments judiciaires et QG du CP9 en marbre blanc à carrés vert jade et fins liserés d'or ; tribunal
      au coin sud-est ; derrière lui un pont-levis, commandé depuis deux tours voisines, mène à la tour de la Justice, la plus haute
      construction ; passage souterrain jusqu'au pont de l'Hésitation, puis Portes de la Justice, immenses, bâties haut dans les airs.
  [I] échelle, formes, position des Portes de la Justice sur le bord du trou (niveau 4), quartiers de la ville par niveau.
Exclus : personnages, emblèmes et inscriptions (Gouvernement, Marine, CP9), navires et train identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Enies Lobby'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

ILE = (0.0, -2.0, 15.5)              # [C : île au-dessus du trou] disque central (centre, rayon) [I]
TROU = .9                            # bord intérieur de l'anneau d'océan (fraction du contour) [I]
PONT = (-.18, .18)                   # [C : pont de terre vers la mer] demi-largeur en x, au sud [I]
GARE = (0.0, 25.0)                   # [C : gare devant la porte principale] [I]
PORTE = (0.0, 19.0)                  # [C : porte principale] sur le pont de terre [I]
PORTE_ILE = (0.0, 12.6)              # [C : porte de l'île principale] [I]
JUSTICE = (-4.5, -13.0)              # [C : bâtiments judiciaires en marbre blanc] [I]
TRIBUNAL = (8.0, 6.0)                # [C : tribunal au coin sud-est] [I]
TOUR = (20.5, 1.5)                   # [C : tour de la Justice derrière le tribunal, sur son rocher] [I]
PORTES_J = at_coast(D(-55), .95)       # [C : Portes de la Justice] (niveau 4) [position I : sur l'anneau d'océan, au nord-est]
VOID_Z = .04                         # le vide est peint en noir au ras de l'eau (une surface sous 0 serait cachée par la mer du jeu)
RIM_Z = 1.0                          # [I] l'anneau d'océan est figuré en léger relief pour que la cascade se lise


def ile_d(x, y): return math.hypot(x - ILE[0], y - ILE[1]) / (ILE[2] * (1 + .06 * math.sin(math.atan2(y - ILE[1], x - ILE[0]) * 4)))
def tour_d(x, y): return math.hypot(x - TOUR[0], y - TOUR[1]) / 3.4
def pont_ok(x, y): return abs(x) < 3.4 and y > ILE[1] + ILE[2] * .8


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    if ile_d(x, y) < 1: return 2.6 + .5 * (1 - ile_d(x, y)) + .25 * math.sin(x * .4) * math.cos(y * .35)   # île au-dessus du vide
    if tour_d(x, y) < 1: return 3.0
    if pont_ok(x, y): return 2.2 - .9 * ss(.75, .97, q)                                                # pont de terre
    if q > TROU: return RIM_Z + (-1.8 - RIM_Z) * ss(.97, 1, q)                                             # anneau d'océan
    return VOID_Z


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if ile_d(x, y) < 1:
        if math.hypot(x - JUSTICE[0], y - JUSTICE[1]) < 4.6: return 'justice'
        if math.hypot(x - TRIBUNAL[0], y - TRIBUNAL[1]) < 4.2: return 'tribunal'
        return 'ville'
    if tour_d(x, y) < 1: return 'tour'
    if pont_ok(x, y): return 'pont'
    if q > TROU: return 'ocean'
    return 'vide'


def rue_d(x, y):
    """[I] grande rue de la porte au palais de justice, rue transversale vers le tribunal"""
    a = abs(x) if JUSTICE[1] + 3 < y < PORTE_ILE[1] + 1 else 9
    b = abs(y - 2.0) if -12 < x < 9 else 9
    return min(a, b)


def obstacle(x, y):
    if zone(x, y) not in ('ville',): return True
    if ile_d(x, y) > .93 or rue_d(x, y) < 1.0 or math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6: return True
    if math.hypot(x - PORTE_ILE[0], y - PORTE_ILE[1]) < 2.6: return True
    return False


def batiments(seed=2121):
    """[C : ville centrale de bâtiments bruns comme en argile, de hauteurs variées]"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(12000):
        x, y = rnd.uniform(-17, 17), rnd.uniform(-19, 15); s = .55 + .25 * rnd.random()
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .2 for px, py, ps in pris): continue
        pris.append((x, y, s)); d = ile_d(x, y)
        lv = 1 if d < .62 else (2 if d < .8 else 3)
        ang = math.pi / 2 if rue_d(x, y) == abs(x) or y > 2 else (0 if x < 0 else math.pi)
        out.append(dict(x=x, y=y, ang=round(math.atan2(-y, -x) / (math.pi / 2)) * (math.pi / 2) + math.pi, w=2 * s * .85, d=2 * s * .8, type='argile',
                        etages=1 + rnd.randrange(4), niveau=lv, zone='ville'))
    return out


def arbres(seed=212):
    """[I] rares arbres taillés le long des rues"""
    rnd = random.Random(seed); out = []
    for y in range(-8, 12, 2):
        for sx in (-1.3, 1.3):
            if zone(sx, y) == 'ville' and math.hypot(sx - BADGE3D[0], y - BADGE3D[1]) > 2.8: out.append((sx, y, .55, 'taille', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['niveau'] for b in B)))
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'gare', zone(*GARE), 'porte', zone(*PORTE), 'tour', zone(*TOUR), 'portesJ', zone(*PORTES_J), pol(*PORTES_J)[2])
