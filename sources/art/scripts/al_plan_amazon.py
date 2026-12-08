"""Amazon Lily — plan de masse et plan de production (île 32 de la production, 29e de la liste ; procédure art/PROCEDURE_ILE.md, 06/12/2026).
Fiche canonique : art/data/fiches/amazon_lily.json. Source (consultée le 06/12/2026) : ONE Esports, « One Piece locations based on
real-life places ».
  [C] île de la Calm Belt, patrie d'un équipage pirate entièrement féminin ; architecture et décors qui ressemblent à la Chine
      ancienne, d'après l'auteur ; le château ressemble au Temple suspendu de Hunyuan (Shanxi), bâti à flanc de falaise.
  [C?] (de mémoire) le village est enfermé dans un anneau de hautes falaises ; arène de combat dans le village ; jungle épaisse
      autour ; port.
  [I] disposition, tailles, couleurs (colonnes rouges, toits de tuiles vernissées vert et jaune), tour de guet au niveau 4.
Exclus : personnages, serpents et autres animaux, emblèmes, inscriptions, navires identifiables, copie de tout décor officiel.
Repère du jeu : x vers l'est, y vers le sud, z vers le haut ; centre de l'île = (0, 0).
"""
import math, random
import rk_ile as RI
from rk_ile import ss, angd, TAU, D

K = RI.Contour('Amazon Lily'); R = K.R; BADGE3D, BADGE25 = K.BADGE3D, K.BADGE25
pol, at_coast = K.pol, K.at

VILLAGE = (-11.0, 3.0)                # [C? village dans un anneau de falaises] [position I]
RI_, RE_, H_FAL = 10.0, 12.8, 11.0     # rayon intérieur et extérieur de l'anneau, hauteur des falaises [I]
CHATEAU_A = D(-90)                    # [C : château à flanc de falaise] sur la face intérieure nord [I]
PORTE_A = D(180)                      # [C? ; I] brèche vers le port ouest
ARENE = (-8.0, 6.0, 2.6)              # [C? arène] [I]
GUET_A = D(10)                        # [I] tour de guet (niveau 4) à l'est


def d_vil(x, y): return math.hypot(x - VILLAGE[0], y - VILLAGE[1])


def breche(x, y):
    a = math.atan2(y - VILLAGE[1], x - VILLAGE[0]); return angd(a, PORTE_A) < .16


def height(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return -1.8
    h = 1.4 + .5 * math.sin(x * .24 + .3) * math.cos(y * .2) + .3 * math.sin(x * .6 - y * .45)
    d = d_vil(x, y); a = math.atan2(y - VILLAGE[1], x - VILLAGE[0])
    hf = H_FAL * (1 + .15 * math.sin(a * 5 + 1) + .08 * math.sin(a * 11)) * (.4 + .6 * max(0.0, -math.sin(a)))
    if RI_ - .3 < d < RE_ + 2.5 and not breche(x, y):
        k = ss(RI_ - .3, RI_ + .4, d) * (1 - ss(RE_, RE_ + 2.5, d)); h = max(h, h + hf * k)
    if d < RI_ - .3: h = 1.5
    port = angd(th, PORTE_A) < .22
    k = ss(.87, .975, q) if not port else ss(.92, .99, q); edge = .3 if port else -.3
    if q < .99: return h * (1 - k) + edge * k
    return edge + (-1.8 - edge) * ss(.99, 1, q)


def zone(x, y):
    r, th, q = pol(x, y)
    if q >= 1: return 'mer'
    if angd(th, PORTE_A) < .22 and q > .84: return 'port'
    d = d_vil(x, y)
    if d < RI_ - .3:
        if math.hypot(x - ARENE[0], y - ARENE[1]) < ARENE[2]: return 'arene'
        return 'village'
    if d < RE_ + 1.2 and not breche(x, y): return 'falaise'
    if breche(x, y) and d < RE_ + 1.2: return 'breche'
    if q > .9: return 'plage'
    return 'jungle'


def obstacle(x, y):
    z_ = zone(x, y)
    if z_ not in ('village', 'port'): return True
    if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.8 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: return True
    if math.hypot(x - ARENE[0], y - ARENE[1]) < ARENE[2] + .8: return True
    cx, cy = VILLAGE[0] + math.cos(CHATEAU_A) * (RI_ - 1.2), VILLAGE[1] + math.sin(CHATEAU_A) * (RI_ - 1.2)
    if math.hypot(x - cx, y - cy) < 2.6: return True
    if abs(y - VILLAGE[1]) < .6 and x < VILLAGE[0]: return True                          # rue vers la brèche
    return False


def batiments(seed=3232):
    rnd = random.Random(seed); out = []; pris = []
    for essai in range(15000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33); z_ = zone(x, y)
        if z_ not in ('village', 'port'): continue
        t = 'maison' if z_ == 'village' else 'entrepot'
        s = .55 if t == 'maison' else .8
        if obstacle(x, y) or any(obstacle(x + math.cos(b) * s, y + math.sin(b) * s) for b in (0, 1.57, 3.14, 4.71)): continue
        if any(math.hypot(x - px, y - py) < s + ps + .25 for px, py, ps in pris): continue
        pris.append((x, y, s))
        d = d_vil(x, y)
        lv = 1 if (d < 5.5 or z_ == "port") else (2 if d < 7.8 else 3)
        ang = round(math.atan2(VILLAGE[1] - y, VILLAGE[0] - x) / (math.pi / 2)) * (math.pi / 2)
        out.append(dict(x=x, y=y, ang=ang, w=2 * s * .95, d=2 * s * .75, type=t, etages=1 + (rnd.random() < .45), niveau=lv, zone=z_))
    return out


def arbres(seed=3223):
    """[C? jungle épaisse] jungle tropicale à l'est, palmiers des plages, arbres sur les falaises"""
    rnd = random.Random(seed); out = []; B = batiments()
    for k in range(14000):
        x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33); z_ = zone(x, y)
        if z_ not in ('jungle', 'plage', 'falaise', 'village'): continue
        if any(math.hypot(x - b['x'], y - b['y']) < max(b['w'], b['d']) * .6 + .3 for b in B): continue
        if math.hypot(x - BADGE3D[0], y - BADGE3D[1]) < 2.6 or math.hypot(x - BADGE25[0], y - BADGE25[1]) < 2.3: continue
        p = {"jungle": .09, 'plage': .02, 'falaise': .03, 'village': .008}[z_]
        if rnd.random() < p: out.append((x, y, .9 + .6 * rnd.random(), 'palmier' if z_ == 'plage' else 'jungle', 1))
    return out


if __name__ == '__main__':
    from collections import Counter
    B = batiments(); print(len(B), 'bâtiments', dict(Counter(b['type'] for b in B)), 'niveaux', dict(Counter(b['niveau'] for b in B)))
    A = arbres(); print(len(A), 'arbres')
    print('badge3d', zone(*BADGE3D), 'badge25', zone(*BADGE25), 'village', zone(*VILLAGE), 'guet', zone(*at_coast(GUET_A, .9)), 'falaise h', round(height(VILLAGE[0], VILLAGE[1] - 10), 1))
