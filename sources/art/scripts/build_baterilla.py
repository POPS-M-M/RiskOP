"""Baterilla — scène Blender détaillée (île 53), plan bt_plan.py ; cabanes de rk_restaurant, maison blanche et buissons de rk_desert,
feuillus de rk_ruines, palmiers et fleurs de rk_lib ; paillotes construites ici.
Canon [C] / [I] : voir bt_plan.py et art/data/fiches/baterilla.json.
Exclus : personnages, emblèmes, inscriptions, navires identifiables.
Usage : python3 build_baterilla.py → art/blender/islands/baterilla.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_restaurant as RS, rk_desert as DS, rk_ruines as RU
from rk_port import Frame, box, prism_x, barque
import bt_plan as P

T0 = time.time(); rnd = random.Random(5353)
M, LV, B = RI.scene('BT'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('BT_vegetation', DECOR, M['peint'])
zg = P.height
G = C.g2b


def paillote(B, x, y, z, ang, w, d, rnd):
    """[C : cabanas] [I] paillote de plage : poteau, toit de palmes en cône, bancs"""
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + 1.3), .06, .06, 6); B.paint(vs, H('#8a6a44'), .04)
    vs = C.bm_cyl(B.bm, G(x, y, z + 1.0), G(x, y, z + 1.7), w * .9, .05, 10); B.paint(vs, H('#c8a860'), .05)
    F = Frame(x, y, z, ang)
    for s in (-1, 1): box(B, F, -.4, .4, s * .45 - .08, s * .45 + .08, .25, .32, H('#9a7a54'), .04)


def maison_colline(B, x, y, z, rnd):
    """[I] maison blanche isolée sur la colline, jardin clos, tonnelle"""
    DS.maison_blanche(B, x, y, z, math.pi / 2, 2.6, 1.9, 2, rnd)
    F = Frame(x, y + 2.3, z, 0)
    for k in range(9):
        a = k / 8 * math.pi; px, py = x + math.cos(a) * 2.6, y + 1.0 + math.sin(a) * 2.0
        vs = C.bm_cyl(B.bm, G(px, py, zg(px, py) - .1), G(px, py, zg(px, py) + .5), .05, .05, 4); B.paint(vs, H('#f4f0e6'), .03)
    for k in range(5):
        a = rnd.uniform(.3, 2.8); L.flower_patch(B, G(x + math.cos(a) * 1.8, y + 1.0 + math.sin(a) * 1.3, z), .5, [H('#f05a8a'), H('#f4e040'), H('#e83a3a')], rnd)


def couleur(x, y, h, z_, q):
    if z_ == 'lagon': return C.mix(H('#4ac0c8'), H('#6ad0d0'), .5)
    if z_ == 'plage': return C.mix(H('#f4e4b4'), H('#ead8a4'), .5 + .5 * math.sin(x * 1.8 + y))
    if z_ == 'colline': return C.mix(H('#5aa040'), H('#6aac48'), .5 + .5 * math.sin(x + y))
    return C.mix(H('#7cc050'), H('#94c860'), .5 + .5 * math.sin(x * .6 + y * .5))


RI.sol('BT_sol', P, couleur, 31.5)
mx, my = P.MAISON; maison_colline(B[4], mx, my, zg(mx, my), rnd)
RI.ruban(B[1], RI.dense([(mx + 1.5, my + 2.5), (-6, -4), (0, 2), P.VILLAGE]), .8, .04, H('#d8c8a0'), zg, lambda x, y: P.zone(x, y) != 'lagon')
lx, ly, lr = P.LAGON
for k in range(3):                                                         # pontons du lagon [I]
    a = -2.2 + k * .5; RS.ponton(B[2], (lx + math.cos(a) * (lr + 2.2), ly + math.sin(a) * (lr + 2.2)), (lx + math.cos(a) * (lr - 1.5), ly + math.sin(a) * (lr - 1.5)))
for k in range(5): barque(B[2], lx + rnd.uniform(-4, 4), ly + rnd.uniform(-3, 3), .1, rnd.uniform(0, 6.28), 1.1, H('#3d64b8'))
C.mark('PONTON', lx + math.cos(-2.2) * (lr - 1.5), ly + math.sin(-2.2) * (lr - 1.5), 0); C.mark('DRAPEAU_maison', mx, my, zg(mx, my) + 4)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'paillote': paillote(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    elif t == 'hangar': RS.reserve(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: RS.cabane(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres():
    z = zg(x, y)
    if kind == 'palmier': L.palm(BV, G(x, y, z - .1), s * .5, C.mix(H('#3f9a3a'), H('#5aaa40'), rnd.random()), rnd)
    elif kind == 'feuillu': RU.feuillu(BV, x, y, z, s, rnd)
    else: L.flower_patch(BV, G(x, y, z), s, [H('#f05a8a'), H('#f4e040'), H('#e83a3a'), H('#f8f4f0')], rnd)
RI.finir('baterilla', list(B.values()) + [BV], 'BATERILLA', nb, cnt, T0)
