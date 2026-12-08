"""RISK OP — rendu « Ultra » générique d'une île (Cycles GPU), sans modifier sa scène source.
Usage : blender -b --python ultra_ile.py -- <slug> [echantillons] [vues…]
  → art/out/<slug>/ultra/vue_<nom>.png (+ _post.jpg étalonnée)
Reprend la scène art/blender/islands/<slug>.blend telle quelle (mêmes modèles, mêmes couleurs peintes « Col ») et ajoute :
matériaux Ultra (biseau des arêtes, salissure des creux, grain, translucidité du feuillage), vraie mer (vagues, fond
graduel turquoise → bleu profond, écume côtière), ciel physique, soleil du jeu, AgX. Mêmes cadrages que render_vues_ile.py.
Toutes les valeurs de matériaux sont des choix artistiques [I]."""
import sys, os, re, math, time, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import rk_common as C
if not hasattr(C, 'principled'):
    def _principled(m):
        """nœud Principled du matériau (Blender ≥ 5.1 peut créer un matériau sans nœuds par défaut : on les ajoute)"""
        nt = m.node_tree
        b = nt.nodes.get('Principled BSDF') or next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
        if b is None: b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        b.name = 'Principled BSDF'
        out = nt.nodes.get('Material Output') or next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeOutputMaterial'), None)
        if out is None: out = nt.nodes.new('ShaderNodeOutputMaterial')
        out.name = 'Material Output'
        if not out.inputs['Surface'].is_linked: nt.links.new(b.outputs[0], out.inputs['Surface'])
        return b
    C.principled = _principled
import ultra_lib as U

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
slug = argv[0]
samples = int(argv[1]) if len(argv) > 1 and argv[1].isdigit() else 256
only = [a for a in argv[1:] if not a.isdigit()]
HERE = os.path.dirname(os.path.abspath(__file__))

# cadrages : la fonction vues() de render_vues_ile.py (sans exécuter le reste du script)
src = open(os.path.join(HERE, 'render_vues_ile.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(HERE, 'render_vues_ile.py')}
exec(src[:src.index('\nV = vues(slug)')], ns)
try:
    V = ns['vues'](slug)
except Exception:   # île sans cadrages dédiés (Water 7) : vue générale + quatre côtés
    V = {'generale': ((0, 0, 3), (100, 40), 130, 45), 'est': ((0, 0, 2), (0, 30), 80, 45), 'sud': ((0, 0, 2), (-90, 30), 80, 45),
         'ouest': ((0, 0, 2), (180, 30), 80, 45), 'nord': ((0, 0, 2), (90, 30), 80, 45)}


# plan de l'île (module importé par build_<slug>.py)
b = open(os.path.join(HERE, 'build_%s.py' % slug), encoding='utf-8').read()
coast = zg = None
try:
    P = importlib.import_module(re.search(r'import (\w+_plan) as P', b).group(1))
    coast = P.K.coast_r if hasattr(P, 'K') else P.coast_r
    zg = P.height
except Exception as e:
    print('plan introuvable, côte estimée depuis le sol :', e)

bpy.ops.wm.open_mainfile(filepath=os.path.join(C.ART, 'blender', 'islands', {'water7': 'water_7'}.get(slug, slug) + '.blend'))   # build_water7.py enregistre water_7.blend
sc = bpy.context.scene

# GPU (HIP / CUDA / OptiX / Metal selon la machine)
cp = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
    try:
        cp.compute_device_type = t; cp.refresh_devices()
        if any(d.type == t for d in cp.devices): break
    except Exception: pass
for d in cp.devices: d.use = d.type != 'CPU'
U.cycles_ultra(samples, 1920, 1200)
sc.cycles.device = 'GPU' if any(d.use for d in cp.devices) else 'CPU'
print('périphérique', cp.compute_device_type, sc.cycles.device)

# matériaux Ultra
VEG = ('veget', 'arbre', 'foret', 'palm', 'jungle', 'tournesol', 'fleur', 'sapin', 'cactus', 'bambou', 'herbe')
EAU = ('_eau', 'lac', 'cascade', 'riviere', 'fleuve', 'canal')
MB = U.mat_bati(); MV = U.mat_vegetal(); ME = U.mat_eau_douce(); MS = U.mat_sol()
# bulles (Île des Hommes-Poissons, Sabaody, Nouveau Marineford) : film transparent, sinon la calotte devient opaque
MG = bpy.data.materials.new('UL_Bulle'); MG.use_nodes = True
_b = C.principled(MG)
_b.inputs['Base Color'].default_value = (.75, .95, 1.0, 1); _b.inputs['Roughness'].default_value = .0
_b.inputs['Alpha'].default_value = .05; _b.inputs['IOR'].default_value = 1.33
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name.startswith('UL_'): continue
    n = o.name.lower()
    if n.endswith('_sol'): mat = MS
    elif 'bulle' in n and 'anneau' not in n: mat = MG; o.visible_shadow = False
    elif any(k in n for k in EAU): mat = ME; o.visible_shadow = False
    elif any(k in n for k in VEG): mat = MV
    else: mat = MB
    o.data.materials.clear(); o.data.materials.append(mat)
    for p in o.data.polygons: p.material_index = 0
# couleurs vives du jeu : saturation remontée avant le BSDF (les ajouts Ultra ternissent un peu l'albédo peint)
for m in (MB, MV, MS):
    nt = m.node_tree; B = nt.nodes['Principled BSDF']; inp = B.inputs['Base Color']
    if inp.is_linked:
        src_ = inp.links[0].from_socket; hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 1.35; hs.inputs['Value'].default_value = 1.04
        nt.links.new(src_, hs.inputs['Color']); nt.links.new(hs.outputs['Color'], inp)

# mer
if coast is None:   # côte estimée : rayon du sol émergé
    pts = [o.matrix_world @ v.co for o in bpy.data.objects if o.type == 'MESH' and o.name.lower().endswith('_sol') for v in o.data.vertices]
    R0 = max((math.hypot(p.x, p.y) for p in pts if p.z > .05), default=30.0)
    coast = lambda th: R0
def shore_r(th):
    if zg is None: return coast(th)
    r = coast(th) * .8
    while r < coast(th) * 1.15 and zg(math.cos(th) * r, math.sin(th) * r) > .05: r += .05
    return r
# la partie immergée du sol peint (sombre, en marches) est retirée ; dessous, un fond de lagon plat (sable turquoise)
# couvre toute l'île et rejoint le talus du fond marin Ultra : lagons, canaux et archipels ont la même eau que le large
import bmesh
def interieur(p):
    """lit de lac ou de rivière à l'intérieur des terres (Whole Cake) : gardé, sinon on voit le fond marin par le trou"""
    return zg is not None and math.hypot(p.x, p.y) < coast(math.atan2(-p.y, p.x)) * .85
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.lower().endswith('_sol'):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world @ v.co).z < -.06 and not interieur(o.matrix_world @ v.co)], context='VERTS')
        bm.to_mesh(o.data); bm.free()
def fond(d, th, start=.05):
    """profondeur du fond marin : lagon turquoise sous l'île et ses passes (-1,0 → -1,4), puis talus vers le large"""
    c = coast(th); r = d + c * start; q = r / c
    if q < 1: return -1.0 - .4 * q
    return -1.4 - 6.6 * (1 - math.exp(-(r - c) / 8.0))
U.build_sea(coast, ext=170.0, seabed_fn=fond, shore_r=shore_r, start=.05)
e = bpy.data.objects.get('UL_Ecume')   # bande d'écume circulaire : fausse sur les archipels et les côtes découpées
if e: bpy.data.objects.remove(e)
U.sky_and_sun(strength=.8, sun_energy=3.6)
# couleurs peintes du jeu : rendu « Standard » (AgX délave les pastels), exposition un peu baissée
vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = -.2
for lk in ('Medium High Contrast', 'Medium Contrast'):
    try: vs.look = lk; break
    except Exception: pass

OUT = os.path.join(C.ART, 'out', slug, 'ultra'); os.makedirs(OUT, exist_ok=True)
for nm, (tg, ang, dist, foc) in V.items():
    if only and nm not in only: continue
    t0 = time.time()
    U.camera_view(tg, ang[0], ang[1], dist, foc, dof=(nm != 'generale'), fstop=8)
    f = os.path.join(OUT, 'vue_%s.png' % nm); sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
    try: U.post(f, f[:-4] + '_post.jpg')
    except Exception as e: print('post', e)
    print('ULTRA', nm, f, '%.0f s' % (time.time() - t0), flush=True)
print('ULTRA FINI', flush=True)
