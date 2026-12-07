"""Île de Karakuri — scène Blender détaillée (île 43), plan kr_plan.py, kit rk_karakuri.py ; sapins enneigés de rk_wano.
Canon [C] / [I] : voir kr_plan.py et art/data/fiches/ile_de_karakuri.json.
Exclus : personnages, animaux et cyborgs, emblèmes, inscriptions, navires identifiables.
Usage : python3 build_ile_de_karakuri.py → art/blender/islands/ile_de_karakuri.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_karakuri as KA, rk_wano as WA, rk_anglais as A
from rk_port import barque
import kr_plan as P

T0 = time.time(); rnd = random.Random(4343)
M, LV, B = RI.scene('KR'); H = C.hexc; DECOR = LV[1]
BS = L.Batch('KR_boulons', DECOR, M['peint'], False); BV = L.Batch('KR_vegetation', DECOR, M['peint']); BR = L.Batch('KR_chemins', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'montagne':
        return H('#f2f4f8') if h > 9 else C.mix(H('#8a8a92'), H('#e8ecf2'), .5 + .5 * math.sin(h * 1.6 + x))
    if z_ in ('ville', 'port', 'labo'): return C.mix(H('#d8dce2'), H('#c4c8d0'), .5 + .5 * math.sin(x * 2 + y))
    if z_ == 'rivage': return C.mix(H('#e8ecf2'), H('#9a9ca4'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#f4f6fa'), H('#e4e8f0'), .5 + .5 * math.sin(x * .6 + y * .5))


RI.sol('KR_sol', P, couleur, 31.0)
mx, my, mr, mh = P.MONT
for a in P.BOULONS:                                                       # [C] deux boulons géants
    d = mr * .42; x, y = mx + math.cos(a) * d, my + math.sin(a) * d
    KA.boulon(BS, x, y, zg(x, y) + 1.6, a, 3.2, 1.0)
lx, ly = P.LABO; top = KA.labo(B[4], lx, ly, zg(lx, ly), math.atan2(P.VILLE[1] - ly, P.VILLE[0] - lx), rnd)
vx, vy, vr = P.VILLE
RI.ruban(BR, RI.dense([(vx, vy), (lx + 2, ly + 3)]), 1.0, .06, H('#b8bcc4'), zg)
RI.ruban(BR, RI.dense([(vx, vy), P.at_coast(P.PORT_A, .9)]), 1.0, .06, H('#b8bcc4'), zg)
for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .12; x, y = P.at_coast(a, .93); A.jetee(B[2], x, y, a, 3.0)
for k in range(3):
    a = P.PORT_A + (k - 1) * .08; x, y = P.at_coast(a, 1.04); barque(B[2], x, y, .1, a + math.pi / 2, 1.3)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0); C.mark('DRAPEAU_labo', lx, ly, zg(lx, ly) + top + .5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'meca': KA.maison(lv, x, y, z, b['ang'], b['w'], b['d'], rnd, b['etages'])
    elif t == 'usine': KA.usine(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: KA.atelier(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): WA.pin_neige(BV, x, y, zg(x, y), s * 1.3)
RI.finir('ile_de_karakuri', list(B.values()) + [BS, BV, BR], 'ILE DE KARAKURI', nb, cnt, T0)
