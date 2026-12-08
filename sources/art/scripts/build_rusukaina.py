"""Rusukaina — scène Blender détaillée (île 47), plan ru_plan.py ; ruines, tentes et rochers de rk_ruines, arbres de saison de
rk_wano et rk_lib ; arbre-refuge construit ici.
Canon [C] / [I] : voir ru_plan.py et art/data/fiches/rusukaina.json.
Exclus : personnages, animaux (aucune bête), emblèmes, inscriptions.
Usage : python3 build_rusukaina.py → art/blender/islands/rusukaina.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_ruines as RU, rk_wano as WA
import ru_plan as P

T0 = time.time(); rnd = random.Random(4747)
M, LV, B = RI.scene('RU'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('RU_vegetation', DECOR, M['peint']); BR = L.Batch('RU_rochers', DECOR, M['peint'])
zg = P.height
SOL = {'hiver': (H('#eef2f6'), H('#d8e2ea')), 'automne': (H('#c8a050'), H('#b07a3a')), 'ete': (H('#5aa83a'), H('#3e9030')),
       'printemps': (H('#8cc860'), H('#b4d880'))}


def couleur(x, y, h, z_, q):
    s = P.saison(x, y); a, b = SOL[s]; c = C.mix(a, b, .5 + .5 * math.sin(x * .7 + y * .6))
    if z_ == 'sommet' or h > 8.5: return C.mix(H('#f4f6f8'), H('#dfe6ee'), .5 + .5 * math.sin(x + y))
    if h > 4.5: c = C.mix(c, H('#8a8078'), RI.ss(4.5, 7.5, h) * .8)                 # flancs rocheux
    if z_ == 'plage': return C.mix(H('#e8d8a8'), H('#d8c490'), .5 + .5 * math.sin(x * 2))
    if z_ == 'roche': return C.mix(H('#7a746c'), H('#9a948a'), .5 + .5 * math.sin(x * 1.3 + y))
    if z_ == 'clairiere': return C.mix(H('#9ac868'), H('#b0d47c'), .5 + .5 * math.sin(x * 2 + y))
    if z_ == 'ruines': return C.mix(c, H('#a89a84'), .35)
    return c


def arbre_refuge(B, x, y, z, rnd):
    """[C] l'arbre que tous les animaux évitent ; [I] très grand arbre isolé au tronc clair et torsadé, racines aériennes,
    couronne en dôme étagé vert bleuté"""
    h = 10.5
    vs = C.bm_tube(B.bm, [C.g2b(x, y, z - .3), C.g2b(x + .3, y - .2, z + h * .35), C.g2b(x - .25, y + .2, z + h * .7), C.g2b(x, y, z + h)], lambda t: 1.0 - .55 * t, 10)
    B.paint(vs, H('#b8a890'), .06)
    for k in range(7):                                                              # racines-contreforts
        a = k / 7 * 2 * math.pi + rnd.random() * .3
        vs = C.bm_tube(B.bm, [C.g2b(x + math.cos(a) * .5, y + math.sin(a) * .5, z + 2.0), C.g2b(x + math.cos(a) * 1.6, y + math.sin(a) * 1.6, z + .6), C.g2b(x + math.cos(a) * 2.4, y + math.sin(a) * 2.4, z - .3)], lambda t: .3 - .15 * t, 6)
        B.paint(vs, H('#a89880'), .06)
    for k in range(5):                                                              # maîtresses branches
        a = k / 5 * 2 * math.pi + .5; zb = z + h * (.55 + .08 * (k % 2))
        vs = C.bm_tube(B.bm, [C.g2b(x, y, zb), C.g2b(x + math.cos(a) * 2.6, y + math.sin(a) * 2.6, zb + 1.4), C.g2b(x + math.cos(a) * 4.0, y + math.sin(a) * 4.0, zb + 1.8)], lambda t: .35 - .2 * t, 6)
        B.paint(vs, H('#a89880'), .05)
    for k, (rr, zz, sc) in enumerate(((5.0, h - .2, .45), (3.8, h + 1.3, .5), (2.4, h + 2.5, .55))):
        vs = C.bm_ico(B.bm, C.g2b(x, y, z + zz), rr, 2, (1, 1, sc), .18, rnd.random() * 9); B.paint(vs, C.mix(H('#2e6a5a'), H('#4a8a6a'), k * .4), .08)


RI.sol('RU_sol', P, couleur, 29.5)
ax, ay = P.ARBRE; arbre_refuge(B[4], ax, ay, zg(ax, ay), rnd)
RU.feu_de_camp(B[1], P.CAMP[0] - 1.0, P.CAMP[1] - 1.5, zg(P.CAMP[0] - 1.0, P.CAMP[1] - 1.5))
RU.gravats_sol(B[2], P.RUINES[0], P.RUINES[1], 5.0, 40, zg, rnd)
RU.chaussee(B[3], RI.dense([(P.RUINES[0] + 3, P.RUINES[1] - 2), (-4, 3), (0, 2), (ax - 3.2, ay - 1)]), zg)
C.mark('DRAPEAU_arbre', ax, ay, zg(ax, ay) + 13.5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'tente': RU.tente(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    elif t == 'tour_ruine': RU.tour_brisee(lv, x, y, z, rnd)
    else: RU.coquille(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
JG = [H('#2f7a2a'), H('#3e8a30'), H('#4f9a38')]
for x, y, s, kind, lv in P.arbres():
    z = zg(x, y)
    if kind == 'sapin': WA.pin_neige(BV, x, y, z, s * 1.2)
    elif kind == 'erable': WA.erable(BV, x, y, z, s, rnd)
    elif kind == 'cerisier': WA.sakura(BV, x, y, z, s, rnd)
    elif kind == 'feuillu': RU.feuillu(BV, x, y, z, s * .9, rnd)
    elif kind == 'palmier': L.palm(BV, C.g2b(x, y, z - .1), s * .5, H('#3f9a3a'), rnd)
    elif kind == 'jungle': L.jungle_tree(BV, C.g2b(x, y, z - .1), s * .38, JG, rnd=rnd)
    else: RU.rocher(BR, x, y, z, s * .7, rnd)
RI.finir('rusukaina', list(B.values()) + [BV, BR], 'RUSUKAINA', nb, cnt, T0)
