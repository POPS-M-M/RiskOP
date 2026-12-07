"""Punk Hazard — scène Blender détaillée (île 28), kit rk_hazard.py (+ icebergs de rk_retrofutur), plan ph_plan.py.
Canon [C] / [I] : voir ph_plan.py et art/data/fiches/punk_hazard.json.
Exclus : personnages, dragon, emblèmes, inscriptions, navires identifiables, copie de tout décor officiel.
Usage : python3 build_punk_hazard.py → art/blender/islands/punk_hazard.blend   (puis export_island.py punk_hazard)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_hazard as Q, rk_retrofutur as RF
import ph_plan as P

T0 = time.time(); rnd = random.Random(2828)
M, LV, B = RI.scene('PH'); H = C.hexc; DECOR = LV[1]
BL = L.Batch('PH_labo', DECOR, M['peint']); BF = L.Batch('PH_lave', DECOR, M['peint'], False); BG = L.Batch('PH_glace', DECOR, M['peint'], False)
BC = L.Batch('PH_cloture', DECOR, M['peint'], False); BV = L.Batch('PH_arbres', DECOR, M['peint'])
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'lac': return H('#2a4a5a')
    if z_ in ('feu', 'rivage_feu', 'base_fondue'):
        v = math.sin(x * 1.7 + y * 1.1) + .6 * math.sin(x * .5 - y * 1.9)
        return C.mix(H('#4a2e24'), H('#c8501e'), .8) if v > 1.25 else C.mix(H('#5a3a2c'), H('#7a4a30'), .5 + .5 * math.sin(x * .9 + y))
    if z_ == 'volcan': return C.mix(H('#3a2a24'), H('#e8601a'), .6) if h > 9.5 and math.sin(x * 3 + y * 2) > .3 else H('#3e2e28')
    if z_ == 'labo': return H('#c8ccd0')
    if z_ == 'montagne_glace': return C.mix(H('#ffffff'), H('#a8d4ec'), .5 + .5 * math.sin(x * 1.4 + y * .9 + h))
    if z_ == 'port': return H('#dce8f0')
    return C.mix(H('#f2f6fa'), H('#d4e4f0'), .5 + .5 * math.sin(x * .8 + y * .6))


RI.sol('PH_sol', P, couleur, 35.0)
lx, ly = P.LABO; top = Q.labo(BL, lx, ly, zg(lx, ly), rnd); C.mark('DRAPEAU_labo', lx, ly, top + .2)
vx, vy, vr, vh = P.VOLCAN; Q.volcan_lave(BF, vx, vy, zg(vx, vy) + .3, 2.4, rnd)
# coulées de lave [I] et mer de feu le long du rivage est [C : mer de feu ; rendu I]
for a0 in (2.3, 3.4):
    pts = [(vx + math.cos(a0 + .15 * math.sin(t)) * (2.4 + t * .6), vy + math.sin(a0 + .15 * math.sin(t)) * (2.4 + t * .6)) for t in range(16)]
    RI.ruban(BF, pts, .7, .06, H('#ff7a20'), zg, ok=lambda x, y: P.zone(x, y) in ('volcan', 'feu'))
pts = [P.at_coast(a, 1.06) for a in [math.radians(-95 + k * 2) for k in range(96)]]
RI.ruban(BF, [p for p in pts if P.feu(*p)], 3.2, 0, H('#ff8a2a'), lambda x, y: .05)
# icebergs côté glace [C : icebergs] et navires capturés au port [C]
for k in range(10):
    a = math.radians(100 + k * 17); x, y = P.at_coast(a, 1.12 + .08 * (k % 2)); RF.iceberg(BG, x, y, .6 + .3 * rnd.random(), rnd)
for kk in (-1.2, 0, 1.2):
    a = P.PORT_A + kk * .12; x, y = P.at_coast(a, 1.0); Q.navire_pris(B[4], x, y, a + math.pi / 2, 3.4, rnd)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0)
# clôture de la base [C] et panneau d'entrée [C]
cl = [(lx + math.cos(a) * 9.0, ly + math.sin(a) * 9.0) for a in [k / 64 * 2 * math.pi for k in range(65)]]
Q.cloture(BC, cl, zg, ok=lambda x, y: P.zone(x, y) in ('glace', 'labo') and math.hypot(x - P.BADGE3D[0], y - P.BADGE3D[1]) > 2.8 and abs(math.atan2(y - ly, x - lx) - math.pi) > .25)
ex, ey = lx - 9.0, ly; Q.panneau_danger(BC, ex, ey, zg(ex, ey), math.pi)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t in ('labo', 'caserne'): Q.caserne(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd, True)
    elif t == 'fondu': Q.fondu(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    else: Q.hangar(lv, x, y, z, b['ang'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): (Q.sapin_givre if kind == 'givre' else Q.tronc_calcine)(BV, x, y, zg(x, y), s, rnd)
RI.finir('punk_hazard', list(B.values()) + [BL, BF, BG, BC, BV], 'PUNK HAZARD', nb, cnt, T0)
