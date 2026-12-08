"""Zou — plan de masse et plan de production (refonte dans la DA actuelle, 08/12/2026, procédure art/PROCEDURE_ILE.md).
Remplace le prototype de novembre (corps lissé par remaillage, jungle générique) ; la scène source reste art/blender/islands/zou.blend.
Fiche canonique : art/data/fiches/zou.json. Source (consultée le 08/12/2026) : One Piece Wiki « Zou ».
  [C] Zou est le dos de Zunesha, éléphant géant qui marche dans la mer ; pattes très hautes (l'escalade est difficile) ; oreilles
      déchirées, yeux enfoncés, peau fragile ; il aspire l'eau de mer avec sa trompe et la projette sur son dos (« pluie d'éruption »,
      deux fois par jour) ; Porte d'entrée près du bord de la croupe, à côté de la queue, dans une muraille qui entoure le pays,
      avec des tours de guet et des cloches d'accueil ; Forêt de la Baleine près de la nuque, arbre central « la Baleine » au tronc
      en forme de baleine à fanons courbée vers le haut ; quartier des Gardiens à sa base ; Kurau au bord de la Forêt de la Baleine,
      près du centre du dos, conçue pour la pluie d'éruption (drains et aqueducs) ; bâtiments anciens encastrés dans la roche ;
      Forêt de la croupe droite ; Marais profond et sombre sur l'arrière-train ; arbres aux feuillages en boules d'écailles.
  [C?] (de mémoire) on monte par une patte avant.
  [I] Zunesha tourné vers le sud (comme le prototype, pour garder la lecture en jeu) ; proportions ; positions exactes ;
      escalier en colimaçon autour de la patte avant droite (côté du ponton du jeu) ; nombre de maisons ; Forteresse du flanc
      droit non montrée (sous le ventre, invisible de la caméra).
Exclus : personnages (Minks, Gardiens), inscriptions et emblèmes, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0). Zunesha regarde le sud : sa droite est à l'ouest.
"""
import math, random
import rk_ile as RI
from rk_ile import ss, D

K = RI.Contour('Zou'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

# ------------------------------------------------------------------ Zunesha [C] (dimensions I)
DOS = (0.0, -2.0, 15.5, 21.0)        # ellipse du dos : centre x, y, demi-axes
Z_DOS = 19.0                          # hauteur du dos (bord) ; bosse du garrot vers l'avant
VENTRE = 8.5                          # bas des flancs
PATTES = [(-11.0, 11.5), (11.0, 11.5), (-11.0, -14.5), (11.0, -14.5)]   # avant droite (ouest), avant gauche, arrière droite, arrière gauche
R_PATTE = 3.6
TETE = (0.0, 22.5, 17.0)
# ------------------------------------------------------------------ le pays sur le dos [C] (positions I)
BALEINE = (-3.5, 10.5)               # [C : Forêt de la Baleine près de la nuque, arbre « la Baleine »]
GARDIENS = (3.5, 11.5, 3.6)          # [C : quartier des Gardiens à la base de la Baleine]
KURAU = (1.5, -0.5, 6.8)             # [C : Kurau près du centre du dos, au bord de la Forêt de la Baleine]
FORET_D = (-9.0, -12.0, 5.5)         # [C : Forêt de la croupe droite] (droite de Zunesha = ouest)
MARAIS = (6.5, -14.5, 4.6)           # [C : Marais profond et sombre sur l'arrière-train]
PORTE = (0.0, -22.2)                 # [C : Porte d'entrée près du bord de la croupe, à côté de la queue]
AQUEDUCS = [[(1.5, -0.5), (1.0, 6.5), (-2.0, 9.0)], [(1.5, -0.5), (9.0, -4.0), (11.5, -9.0)], [(1.5, -0.5), (-7.0, -3.5), (-11.0, -6.0)]]


def e_dos(x, y):
    return ((x - DOS[0]) / DOS[2]) ** 2 + ((y - DOS[1]) / DOS[3]) ** 2


def height(x, y):
    """dessus du dos de Zunesha (plateau doucement bombé, garrot plus haut que la croupe) ; mer ailleurs"""
    e = e_dos(x, y)
    if e >= 1.0: return -1.8
    t = (y - DOS[1]) / DOS[3]
    h = Z_DOS + 2.2 * (1 - e) + .9 * t + .25 * math.sin(x * .4 + 1) * math.cos(y * .33)
    dk = math.hypot(x - KURAU[0], y - KURAU[1]); h -= .6 * (1 - ss(2, KURAU[2], dk))                # Kurau dans une légère cuvette (drains)
    dm = math.hypot(x - MARAIS[0], y - MARAIS[1]); h -= .7 * (1 - ss(1, MARAIS[2], dm))
    return h - 1.6 * ss(.82, 1.0, e)                                                                  # le dos s'arrondit vers les flancs


def zone(x, y):
    e = e_dos(x, y)
    if e >= 1.0: return 'mer'
    if e > .9: return 'muraille'
    if math.hypot(x - PORTE[0], y - PORTE[1]) < 3.2: return 'porte'
    if math.hypot(x - MARAIS[0], y - MARAIS[1]) < MARAIS[2]: return 'marais'
    if math.hypot(x - BALEINE[0], y - BALEINE[1]) < 3.6: return 'baleine'
    if math.hypot(x - GARDIENS[0], y - GARDIENS[1]) < GARDIENS[2]: return 'gardiens'
    if math.hypot(x - KURAU[0], y - KURAU[1]) < KURAU[2]: return 'kurau'
    if math.hypot(x - FORET_D[0], y - FORET_D[1]) < FORET_D[2]: return 'foret_droite'
    if y > 4.5 and e < .9: return 'foret_baleine'
    return 'foret'


def aqueduc_d(x, y):
    best = 99
    for pts in AQUEDUCS:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('kurau', 'gardiens', 'foret', 'foret_baleine'): return True
    if aqueduc_d(x, y) < .9 or math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.8: return True
    if math.hypot(x - KURAU[0], y - KURAU[1]) < 1.8: return True                                   # place centrale de Kurau
    return False


def batiments(seed=1912):
    """[C : maisons anciennes encastrées dans la roche, Kurau ; Gardiens à la base de la Baleine] niveau 1 = cœur de Kurau et Gardiens"""
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(14000):
        x, y = rnd.uniform(-15, 15), rnd.uniform(-22, 18); z_ = zone(x, y)
        if z_ in ('foret', 'foret_baleine') and (aqueduc_d(x, y) > 2.7 or rnd.random() < .35): continue      # hors Kurau : maisons le long des aqueducs
        s = .62 + .25 * rnd.random()
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .45 for px, py, ps in pris): continue
        pris.append((x, y, s))
        dk = math.hypot(x - KURAU[0], y - KURAU[1])
        if z_ == 'gardiens': t, lv = 'hutte', 1
        elif z_ == 'kurau': t, lv = 'roc', (1 if dk < 5.0 else 2)
        else: t, lv = ('hutte' if y > 4 else 'roc'), (3 if dk < 10.5 else 4)
        ang = math.atan2(KURAU[1] - y, KURAU[0] - x) + math.pi + rnd.uniform(-.25, .25) if t == 'roc' else rnd.uniform(0, 6.28)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .9, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .35), niveau=lv, zone=z_))
    return out


def arbres(seed=191):
    """[C : arbres aux feuillages en boules d'écailles ; forêts de la Baleine et de la croupe droite ; marais]"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(9000):
        x, y = rnd.uniform(-16, 16), rnd.uniform(-23, 19); z_ = zone(x, y)
        if z_ not in ('foret', 'foret_droite', 'foret_baleine', 'marais', 'kurau', 'gardiens'): continue
        if aqueduc_d(x, y) < 1.0 or math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.8: continue
        if math.hypot(x - BALEINE[0], y - BALEINE[1]) < 4.2: continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .4 for b in B): continue
        if any(math.hypot(x - a, y - b) < .95 for a, b, *_ in out): continue
        p = {'foret': .4, 'foret_droite': .85, 'foret_baleine': .6, 'marais': .25, 'kurau': .04, 'gardiens': .12}[z_]
        if rnd.random() < p: out.append((x, y, .75 + .45 * rnd.random(), 'saule' if z_ == 'marais' else 'boule', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres', dict(Counter(a[3] for a in A)))
    print('R', R, 'badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'baleine', zone(*BALEINE), 'porte', zone(*PORTE), 'ponton', K.isl.get('ponton'))
