"""Alabasta — version « Ultra » (détail graphique maximal, Cycles), construite PAR-DESSUS la scène validée alabasta.blend.
Rien n'est retiré ni déplacé : mêmes bâtiments, monuments, fleuve, contour de côte et positions (plan al_plan.py).
Ajouts [I] (choix artistiques, aucun élément canon nouveau) :
  - sol refait 3,3 fois plus fin (pas de 0,15 u au lieu de 0,5) avec micro-relief et masques de matière
    (sable ondulé, herbe des rives, roche en strates du rocher d'Alubarna et des mesas, dallage d'Alubarna, sol mouillé) ;
  - matériaux : biseau des arêtes, salissure des creux, enduit irrégulier, coulures, translucidité des palmes ;
  - mer : océan à vagues, fond marin graduel (turquoise → bleu profond), écume côtière ;
  - dispersion : cailloux, rochers, buissons secs, touffes d'herbe, roseaux du Sandora (vraie géométrie instanciée) ;
  - ciel physique (diffusion multiple) avec le soleil du jeu.
Usage : python3.11 ultra_alabasta.py → art/blender/islands_ultra/alabasta_ultra.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy, bmesh
from mathutils import Vector, noise
from mathutils.kdtree import KDTree
import rk_common as C, ultra_lib as U
import al_plan as P

T0 = time.time(); rnd = random.Random(2026)
# la scène validée est reconstruite par SON script (build_alabasta.py), avec le kit désert Ultra branché à la place des pièces
# simples : même suite de tirages, mêmes emprises et couleurs ; le .blend validé n'est jamais réécrit (chemin redirigé).
import rk_desert as D_, rk_desert_ultra as DU
DU.install(D_)
_src = open(os.path.join(os.path.dirname(__file__), 'build_alabasta.py'), encoding='utf-8').read()
_dst = "os.path.join(C.ART, 'blender', 'islands', 'alabasta.blend')"
assert _src.count(_dst) == 1
os.makedirs(U.ULTRA_DIR, exist_ok=True)
_src = _src.replace(_dst, repr(os.path.join(U.ULTRA_DIR, '_alabasta_base_ultra.blend')))
exec(compile(_src, 'build_alabasta.py (kit Ultra)', 'exec'), {'__name__': '__ultra__', '__file__': os.path.join(os.path.dirname(__file__), 'build_alabasta.py')})
H = C.hexc; G = C.g2b; zg = P.height
sc = bpy.context.scene

# ------------------------------------------------------------------ 1. sol Ultra (pas 0,15 u) + masques
CHAMPS = P.champs()
BAT = P.batiments()
kd = KDTree(len(BAT) + 16)
for k, b in enumerate(BAT): kd.insert((b['x'], b['y'], 0), k)
kd.balance()


def near_building(x, y, m=.25):
    for (co, k, d) in kd.find_range((x, y, 0), 2.2):
        b = BAT[k]
        if d < max(b['w'], b['d']) * .62 + m: return True
    return False


def in_champ(x, y):
    return any(abs(x - cx) < w / 2 and abs(y - cy) < d / 2 for cx, cy, a, w, d in CHAMPS)


def ground_color(x, y, h, z_, i, j):
    du = P.dunes(x, y); c = C.mix(H('#e8cf96'), H('#d6b273'), .5 + .5 * math.tanh(du * 2))
    if z_ == 'rive':
        fd = P.fleuve_d(x, y); c = C.mix(H('#7aa64a'), H('#a8b86a'), min(1, max(0, (fd - P.FLEUVE_L / 2) / P.RIVE_L)))
    elif z_ in ('oasis', 'tombeau'): c = C.mix(H('#7aa64a'), H('#cfc07a'), .3 + .3 * math.sin(x * 2 + y))
    elif z_ == 'rocher': c = C.mix(H('#c79a6a'), H('#b0845a'), .5 + .5 * math.sin(h * 7.0))
    elif z_ == 'alubarna': c = H('#efe2c6')
    elif z_ in ('nanohana', 'katorea', 'port_sud'): c = H('#e6d4ae')
    elif z_ == 'rainbase': c = H('#e2cfa2')
    elif z_ in ('yuba', 'suiren', 'erumalu'): c = C.mix(H('#d8bc84'), H('#c6a670'), .5 + .5 * math.sin(x * 1.7))
    elif z_ == 'plage': c = H('#f0dcaa')
    if P.piste_at(x, y) and z_ in ('desert', 'rive', 'oasis'): c = H('#cdb07a')
    if in_champ(x, y): c = C.mix(H('#6a9a3a'), H('#a8b050'), ((int(x * 2) + int(y * 6)) % 3) / 2)
    if P.water_at(x, y) is not None: c = H('#5f8a98')
    return c


def masks(x, y, h, z_):
    s = hb = r = pv = wet = 0.0
    if z_ in ('desert', 'plage', 'yuba', 'suiren', 'erumalu'): s = 1.0
    elif z_ in ('nanohana', 'katorea', 'port_sud', 'rainbase'): s = .7
    elif z_ == 'rive':
        fd = P.fleuve_d(x, y); t = min(1, max(0, (fd - P.FLEUVE_L / 2) / P.RIVE_L)); hb = 1 - t * .6; s = t * .6
    elif z_ in ('oasis', 'tombeau'): hb = 1.0
    elif z_ == 'rocher': r = 1.0
    elif z_ == 'alubarna': pv = 1.0
    for cx, cy, rr, hh in P.MESAS:
        d = math.hypot(x - cx, y - cy) / rr
        if d < 1.15: r = max(r, P.ss(1.15, .85, d)); s *= 1 - r
    if in_champ(x, y): hb = 1.0; s = 0.0
    if P.piste_at(x, y): s = max(s, .4); hb *= .3
    fd = P.fleuve_d(x, y)
    wet = max(P.ss(P.FLEUVE_L / 2 + .9, P.FLEUVE_L / 2 + .1, fd), max((P.ss(rr + .7, rr - .1, math.hypot(x - cx, y - cy)) for cx, cy, rr in P.OASIS)))
    q = P.dcoast(x, y); wet = max(wet, P.ss(.95, 1.0, q) * .8)
    return s, hb, r, pv, wet


def micro(x, y, z_, s):
    """micro-relief Ultra (≤ 6 cm à l'échelle du jeu) : seulement dans le sable libre, jamais sous un bâtiment"""
    if s < .5 or z_ not in ('desert', 'yuba', 'suiren', 'erumalu'): return 0.0
    v = Vector((x * .9, y * .9, 0)); return .06 * noise.noise(v) + .025 * noise.noise(v * 3.3)


t1 = time.time()
import math as _m
# la grille couvre tout le talus (q ≤ 1,32) : sinon ses bords droits restent visibles sous l'eau
ext = max(37.5, _m.ceil(1.32 * max(P.coast_r(t * _m.tau / 720) for t in range(720)) + .5))
step = .15; n = int(2 * ext / step) + 1
bm = bmesh.new(); colL = bm.verts.layers.float_color.new('Col')
ML = {k: bm.verts.layers.float.new(k) for k in ('m_sable', 'm_herbe', 'm_roche', 'm_pave', 'm_humide')}
grid = {}
for j in range(n):
    for i in range(n):
        x = -ext + i * step; y = -ext + j * step; r, th, q = P.pol(x, y)
        if q > 1.32: continue
        h = zg(x, y); z_ = P.zone(x, y)
        if q > 1.0: h = min(h, -.05 - 1.3 * P.ss(1, 1.1, q) - 4.0 * max(0.0, q - 1.08))   # talus sous-marin continu (raccord au fond)
        s, hb, rr, pv, wet = masks(x, y, h, z_)
        if s > .5 and not near_building(x, y, .6) and not P.piste_at(x, y): h += micro(x, y, z_, s)
        v = bm.verts.new(G(x, y, h)); grid[(i, j)] = v
        v[colL] = ground_color(x, y, h, z_, i, j)
        for k, val in zip(('m_sable', 'm_herbe', 'm_roche', 'm_pave', 'm_humide'), (s, hb, rr, pv, wet)): v[ML[k]] = val
for (i, j), v in grid.items():
    qd = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
    if all(k in grid for k in qd): bm.faces.new([grid[k] for k in qd])
me = bpy.data.meshes.new('UL_sol'); bm.to_mesh(me); bm.free()
# les couches flottantes de bmesh deviennent des attributs de sommets ; « Col » : couleur de sommets
for p in me.polygons: p.use_smooth = True
sol = bpy.data.objects.new('UL_sol', me); C.coll('RK_SOL').objects.link(sol); C.normals_up(sol)
if 'Col' in me.color_attributes: me.color_attributes.active_color = me.color_attributes['Col']
old = bpy.data.objects['AR_sol']; old.hide_render = True; old.hide_viewport = True
sol.data.materials.append(U.mat_sol())
print('sol Ultra : %d sommets, %d faces, %.1f s' % (len(me.vertices), len(me.polygons), time.time() - t1))

# ------------------------------------------------------------------ 2. matériaux Ultra sur la scène validée
MB = U.mat_bati(); MV = U.mat_vegetal(); ME = U.mat_eau_douce()
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name.startswith('UL_'): continue
    if o.name.startswith('AR_vegetation'): mat = MV
    elif o.name == 'AR_eau': mat = ME; o.visible_shadow = False
    elif o.name == 'AR_sol': continue
    else: mat = MB
    o.data.materials.clear(); o.data.materials.append(mat)
    for p in o.data.polygons: p.material_index = 0

# ------------------------------------------------------------------ 3. mer
def shore_r(th):
    """rayon de la ligne d'eau (sol à 5 cm) dans la direction th (repère jeu)"""
    r = P.coast_r(th) * .8
    while r < P.coast_r(th) * 1.15 and zg(math.cos(th) * r, math.sin(th) * r) > .05: r += .05
    return r
U.build_sea(lambda th: P.coast_r(th), ext=170.0, shore_r=shore_r, start=1.25, z0=-2.0)

# ------------------------------------------------------------------ 4. dispersion
AC = U._asset_coll()
SC = bpy.data.collections.get('UL_DISPERSION') or bpy.data.collections.new('UL_DISPERSION'); sc.collection.children.link(SC)
m_caillou = U._asset_mat('UL_m_caillou', H('#b48c62'), .35, .9)
m_roc = U._asset_mat('UL_m_roc', H('#a9805a'), .3, .92, bump=.8)
m_herbe = U._asset_mat('UL_m_herbe', H('#5f8f34'), .35, .7, sss=.15)
m_sec = U._asset_mat('UL_m_sec', H('#9c8358'), .3, .85)
m_roseau = U._asset_mat('UL_m_roseau', H('#7d9a44'), .25, .65, sss=.12)
cailloux = [U.asset_rock('UL_a_caillou_%d' % k, m_caillou, AC, 10 + k, 1.0, .55, 1, .4) for k in range(4)]
rocs = [U.asset_rock('UL_a_roc_%d' % k, m_roc, AC, 40 + k, 1.0, .62, 3, .34) for k in range(4)]
touffes = [U.asset_tuft('UL_a_touffe_%d' % k, m_herbe, AC, 70 + k, 16, .12, .07, .3, .01) for k in range(3)]
roseaux = [U.asset_tuft('UL_a_roseau_%d' % k, m_roseau, AC, 90 + k, 16, .4, .06, .18, .01) for k in range(2)]
secs = [U.asset_shrub('UL_a_sec_%d' % k, m_sec, AC, 110 + k, .2) for k in range(3)]


def tilt(): return rnd.uniform(-.25, .25)


def free_ground(x, y, zones, slope=1.1):
    z_ = P.zone(x, y)
    if z_ not in zones or P.water_at(x, y) is not None or P.oasis_at(x, y, .2) or P.piste_at(x, y): return None
    if P.fleuve_d(x, y) < P.FLEUVE_L / 2 + .25: return None
    if near_building(x, y) or P.pente(x, y) > slope: return None
    if math.hypot(x - P.CASINO[0], y - P.CASINO[1]) < 2.6: return None
    return z_


t1 = time.time(); pts_c, pts_r, pts_t, pts_s, pts_re = [], [], [], [], []
DES = ('desert', 'plage', 'yuba', 'suiren', 'erumalu')
while len(pts_c) < 60000:                                     # cailloux du désert
    x, y = rnd.uniform(-34, 34), rnd.uniform(-34, 34)
    if P.dcoast(x, y) > .97 or not free_ground(x, y, DES): continue
    pts_c.append((x, -y, zg(x, y) - .01, rnd.uniform(0, 6.28), rnd.uniform(.012, .035) * (2.2 if rnd.random() < .06 else 1), rnd.randrange(4), tilt(), tilt()))
for cx, cy, rr, hh in P.MESAS + [(P.ALUBARNA[0], P.ALUBARNA[1], P.ALUBARNA[2], P.ALUBARNA[3])]:   # éboulis au pied des rochers
    for k in range(int(rr * 70)):
        a = rnd.uniform(0, 6.28); d = rr * rnd.uniform(1.02, 1.55) * (1.25 if hh > 5 else 1.05); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        if P.dcoast(x, y) > .95 or P.water_at(x, y) is not None or near_building(x, y, .1) or P.piste_at(x, y): continue
        if P.fleuve_d(x, y) < P.FLEUVE_L / 2 + .3: continue
        s = rnd.uniform(.05, .24) * (1.0 if rnd.random() > .1 else 1.9)
        pts_r.append((x, -y, zg(x, y) - s * .18, rnd.uniform(0, 6.28), s, rnd.randrange(4), tilt(), tilt()))
while len(pts_r) < 2600:                                      # rochers épars
    x, y = rnd.uniform(-33, 33), rnd.uniform(-33, 33)
    if P.dcoast(x, y) > .93 or not free_ground(x, y, DES): continue
    s = rnd.uniform(.04, .16); pts_r.append((x, -y, zg(x, y) - s * .2, rnd.uniform(0, 6.28), s, rnd.randrange(4), tilt(), tilt()))
while len(pts_s) < 2200:                                      # buissons secs
    x, y = rnd.uniform(-34, 34), rnd.uniform(-34, 34)
    if P.dcoast(x, y) > .93 or not free_ground(x, y, DES + ('rive',)): continue
    pts_s.append((x, -y, zg(x, y) - .03, rnd.uniform(0, 6.28), rnd.uniform(.35, .8), rnd.randrange(3)))
tries = 0
while len(pts_t) < 60000 and tries < 1200000:                  # herbe des rives, oasis, champs, tombeau
    tries += 1; x, y = rnd.uniform(-34, 34), rnd.uniform(-36, 36)
    z_ = free_ground(x, y, ('rive', 'oasis', 'tombeau'), 1.4)
    if not z_: continue
    if z_ == 'rive' and rnd.random() > 1 - min(1, max(0, (P.fleuve_d(x, y) - P.FLEUVE_L / 2) / P.RIVE_L)) * .7: continue
    pts_t.append((x, -y, zg(x, y) - .02, rnd.uniform(0, 6.28), rnd.uniform(.6, 1.35), rnd.randrange(3), tilt() * .5, tilt() * .5))
for (ax, ay), (bx, by) in zip(P.FLEUVE, P.FLEUVE[1:]):       # roseaux le long du Sandora
    L_ = math.hypot(bx - ax, by - ay); nx_, ny_ = -(by - ay) / L_, (bx - ax) / L_
    for k in range(int(L_ * 70)):
        t = rnd.random(); side = rnd.choice((-1, 1)); off = P.FLEUVE_L / 2 + rnd.uniform(-.15, .45)
        x, y = ax + (bx - ax) * t + nx_ * off * side, ay + (by - ay) * t + ny_ * off * side
        if P.dcoast(x, y) > .9 or near_building(x, y, .1): continue
        pts_re.append((x, -y, max(zg(x, y), P.Z_EAU * (1 - P.ss(.75, 1.0, P.dcoast(x, y))) + .02) - .05, rnd.uniform(0, 6.28), rnd.uniform(.6, 1.3), rnd.randrange(2), tilt() * .6, tilt() * .6))
for cx, cy, rr in P.OASIS:                                    # roseaux des oasis
    for k in range(int(rr * 90)):
        a = rnd.uniform(0, 6.28); d = rr * rnd.uniform(.85, 1.2); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        pts_re.append((x, -y, zg(x, y) - .05, rnd.uniform(0, 6.28), rnd.uniform(.5, 1.1), rnd.randrange(2), tilt() * .6, tilt() * .6))
U.scatter_object('UL_cailloux', pts_c, cailloux, SC)
U.scatter_object('UL_rochers', pts_r, rocs, SC)
U.scatter_object('UL_buissons_secs', pts_s, secs, SC)
U.scatter_object('UL_herbe', pts_t, touffes, SC)
U.scatter_object('UL_roseaux', pts_re, roseaux, SC)
print('dispersion : cailloux %d, rochers %d, buissons %d, touffes %d, roseaux %d (%.1f s)' % (len(pts_c), len(pts_r), len(pts_s), len(pts_t), len(pts_re), time.time() - t1))

# ------------------------------------------------------------------ 5. ciel, soleil, réglages ; enregistrement à part
U.sky_and_sun()
U.cycles_ultra()
os.makedirs(U.ULTRA_DIR, exist_ok=True)
path = os.path.join(U.ULTRA_DIR, 'alabasta_ultra.blend')
bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
tri = 0
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.hide_render and o.name not in ('UL_Mer',) and not o.users_collection[0].name.startswith('UL_a') :
        tri += sum(len(p.vertices) - 2 for p in o.data.polygons)
print('ULTRA ok alabasta %.1f s · triangles (hors instances et océan) %d → %s' % (time.time() - T0, tri, path))
