"""Île de Sphinx — scène Blender détaillée (île 35), plan sp_plan.py ; maisons et fermes de rk_toscane, cabinet de rk_bali,
murs brisés et cascade de rk_ruines.
Canon [C] / [I] : voir sp_plan.py et art/data/fiches/ile_de_sphinx.json.
Exclus : personnages, animaux identifiables (aucun sphinx), emblèmes, inscriptions, tombes de personnages, navires identifiables.
Usage : python3 build_ile_de_sphinx.py → art/blender/islands/ile_de_sphinx.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_anglais as A, rk_toscane as T, rk_bali as BA, rk_ruines as RU, rk_aimant as AI, rk_goa as GO
from rk_port import Frame, barque
import sp_plan as P

T0 = time.time(); rnd = random.Random(3535)
M, LV, B = RI.scene('SP'); H = C.hexc; DECOR = LV[1]
BS = L.Batch('SP_structures', DECOR, M['peint'], False); BV = L.Batch('SP_vegetation', DECOR, M['peint']); BR = L.Batch('SP_chemins', DECOR, M['peint'], False)
BE = L.Batch('SP_cascade', DECOR, M['peint'], False)
zg = P.height
ROC, ROC2 = H('#a08a70'), H('#8a7660')


def couleur(x, y, h, z_, q):
    if z_ == 'falaise': return C.mix(ROC, ROC2, .5 + .5 * math.sin(h * 2.2 + x))
    if z_ == 'plateau': return C.mix(H('#7c9a4e'), H('#8e9c5a'), .5 + .5 * math.sin(x * .5 + y * .4))
    if z_ == 'eau': return H('#7a8a6a')
    if z_ in ('village', 'port'): return C.mix(H('#d0bc94'), H('#c4ae86'), .5 + .5 * math.sin(x * 2 + y))
    if z_ == 'ruines': return C.mix(H('#a89a7c'), H('#8e8a68'), .5 + .5 * math.sin(x * 1.7 + y * 1.3))
    if z_ == 'rivage': return C.mix(H('#e0cc9c'), H('#b8ac88'), .5 + .5 * math.sin(x * 2 + y))
    # [I] champs en lanières (prospérité retrouvée)
    k = int((x * .8 + y * .35) // 2.2) % 4
    return [H('#9ab05a'), H('#c4b45c'), H('#7e9e4a'), H('#b0a860')][k]


RI.sol('SP_sol', P, couleur, 33.0)
# cascade [C] : rideau d'eau de la falaise à la vasque
cx, cy = P.CASCADE; bx, by, br = P.BASSIN
yc = P._bord(cx) + .75
for k, w_ in enumerate((2.4, 1.6)): RU.cascade(BE, (cx - 1, yc + .15 * k), (cx, yc + .15 * k), w_, zg(cx, P._bord(cx) - 1.2) + .1 - k * .3, .05)
RI.disque(BE, bx, by, br * .9, .06, H('#5aa8c0'), 24)
for k in range(5):
    vs = C.bm_ico(BE.bm, C.g2b(bx + rnd.uniform(-1, 1), by + rnd.uniform(-.6, .6), .15), .4, 1, (1.3, 1, .4)); BE.paint(vs, H('#f4fafc'), .03)
# rochers au pied de la falaise [I]
for k in range(26):
    x = rnd.uniform(-26, 26); y = P._bord(x) + rnd.uniform(.8, 2.2)
    if P.zone(x, y) in ('village', 'champs', 'rivage') and math.hypot(x - bx, y - by) > br + 1:
        vs = C.bm_ico(BS.bm, C.g2b(x, y, zg(x, y) + .2), .5 + .5 * rnd.random(), 1, (1, .9, .8), .25, k); BS.paint(vs, ROC2, .05)
# chemins : village → port, village → ruines, sentier en lacets vers le plateau [I]
vx, vy, vr = P.VILLAGE
RI.ruban(BR, RI.dense([(vx, vy), (0, 8), (-6, 13), P.at_coast(P.PORT_A, .9)]), 1.0, .06, H('#d8c8a0'), zg, lambda x, y: P.zone(x, y) != 'eau')
RI.ruban(BR, RI.dense([(vx + 3, vy + 1), (11.5, 7.5), (P.RUINES[0] - 2, P.RUINES[1])]), .9, .06, H('#d8c8a0'), zg)
for k in range(3):                                                          # passerelles sur la rivière [I]
    x, y = P.RIVIERE[2 + k]; F = Frame(x, y, .55, math.atan2(P.RIVIERE[3 + k][1] - y, P.RIVIERE[3 + k][0] - x))
    from rk_port import box; box(BS, F, -1.3, 1.3, -.45, .45, 0, .12, H('#8a6a48'), .04)
for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .12; x, y = P.at_coast(a, .93); A.jetee(B[1], x, y, a, 3.0)
for k in range(4):
    a = P.PORT_A + (k - 1.5) * .07; x, y = P.at_coast(a, 1.04); barque(B[1], x, y, .1, a + math.pi / 2, 1.3)
hx, hy = P.at_coast(P.PHARE_A, .9); T.phare(B[4], hx, hy, zg(hx, hy))
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0); C.mark('DRAPEAU_village', vx, vy, zg(vx, vy) + .5)


def ruine(Bl, x, y, z, ang, w, d):
    """[C] constructions en ruine ; [I] maison sans toit aux murs brisés"""
    F = Frame(x, y, z, ang); col = RU.PIERRE[rnd.randrange(4)]
    RU.mur_brise(Bl, F, -w / 2, w / 2, d / 2 - .12, d / 2, 0, 1.4, rnd, col)
    RU.mur_brise(Bl, F, -w / 2, w / 2, -d / 2, -d / 2 + .12, 0, 1.1, rnd, col)
    for s in (-1, 1):
        G = Frame(*(lambda u: (x + u * F.t[0], y + u * F.t[1]))(s * (w / 2 - .06)), z, ang + math.pi / 2)
        RU.mur_brise(Bl, G, -d / 2, d / 2, -.06, .06, 0, 1.2, rnd, col)
    RU.gravats(Bl, F, 4, -w / 2, w / 2, -d / 2, d / 2, 0, rnd)


nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'clinique': BA.clinique(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    elif t == 'maison':
        mur = T.MURS[rnd.choice(('creme', 'paille', 'ocre', 'rose'))]
        T.casa(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], mur, T.TUILES[rnd.randrange(len(T.TUILES))], rnd, T.PERSIENNES[rnd.randrange(len(T.PERSIENNES))])
    elif t == 'ferme': T.ferme(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: ruine(lv, x, y, z, b['ang'], b['w'], b['d'])
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): {'verger': T.olivier, 'pin': AI.pin, 'feuillu': GO.feuillu}[kind](BV, x, y, zg(x, y), s, rnd)
RI.finir('ile_de_sphinx', list(B.values()) + [BS, BV, BR, BE], 'ILE DE SPHINX', nb, cnt, T0)
