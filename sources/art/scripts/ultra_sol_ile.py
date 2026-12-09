"""Texture « sol Ultra » du jeu pour n'importe quelle île (généralise ultra_sol_jeu.py, écrit pour le pilote Alabasta).
La scène Ultra est préparée par ultra_ile.py (matériaux Ultra, fond de lagon, ciel, GPU), sans rendre ses vues ; puis
vue de dessus orthographique du sol seul (sans mer ni constructions des niveaux 2 à 4), éclairée par le soleil du jeu.
Canal alpha = hauteur du sol du jeu (le jeu n'applique la texture qu'aux faces posées sur ce sol).
Plus lisse que le pilote : 128 échantillons débruités (au lieu de 32, d'où le grain « pixelisé »), carte des hauteurs
calculée à mi-résolution puis agrandie en bilinéaire (pas de marches au bord des falaises), trous sous les bâtiments
remplis par la couleur voisine (pas de liseré noir au filtrage).
Deux usages :
  - ligne de commande : blender -b --factory-startup --python ultra_sol_ile.py -- <slug> [ech=128] [px=2048] [q=88]
  - Blender ouvert (avec interface) : ultra_sol_gui.py enchaîne preparer() → hauteurs() → rendu visible → finir()
Sortie : art/out/<slug>/sol_ultra.webp et entrée « ultra » du manifeste.
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import bpy


def preparer(slug, S=128, PX=2048):
    """ouvre l'île et prépare la scène Ultra (ultra_ile.py sans ses vues), puis la caméra de dessus ; rend le cadre ext"""
    argv0 = sys.argv
    sys.argv = [argv0[0], '--', {'water_7': 'water7'}.get(slug, slug), str(S), '__aucune_vue__']   # Water 7 : build_water7.py   # « __aucune_vue__ » : aucune vue d'ultra_ile n'est rendue
    try:
        p = os.path.join(HERE, 'ultra_ile.py')
        exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), {'__file__': p, '__name__': 'ultra_ile_sol'})
    finally:
        sys.argv = argv0
    return scene_sol(slug, S, PX)


def scene_sol(slug, S=128, PX=2048):
    """scène Ultra déjà prête : réglages du rendu de dessus, sol seul, caméra orthographique ; rend le cadre ext"""
    import rk_common as C, ultra_lib as U
    man = json.load(open(os.path.join(C.ART, 'out', slug, 'manifest.json'), encoding='utf-8')); ext = man['cadre']['ext']
    sc = bpy.context.scene
    U.cycles_ultra(S, PX, PX, transparent=True)
    sc.cycles.device = 'GPU' if any(d.use for d in bpy.context.preferences.addons['cycles'].preferences.devices) else 'CPU'
    vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = -.35   # même espace que le jeu (mesuré sur le pilote)
    # couleurs du jeu : la saturation remontée pour les vues Ultra (×1,35) est retirée ; la texture doit raccorder avec les murs
    for m in bpy.data.materials:
        if m.node_tree:
            for nd in m.node_tree.nodes:
                if nd.type == 'HUE_SAT': nd.inputs['Saturation'].default_value = 1.0; nd.inputs['Value'].default_value = 1.0
    col = bpy.data.collections.get('UL_MER')
    if col: col.hide_render = True
    for n in ('RK_VILLE_2', 'RK_VILLE_3', 'RK_VILLE_4'):
        if bpy.data.collections.get(n): bpy.data.collections[n].hide_render = True
    if bpy.data.collections.get('RK_DECOR'):
        for o in bpy.data.collections['RK_DECOR'].all_objects: o.visible_camera = False   # ombres portées gardées, objets invisibles
    cam = bpy.data.cameras.new('UL_CamSol'); cam.type = 'ORTHO'; cam.ortho_scale = 2 * ext; cam.clip_start = 1; cam.clip_end = 2000
    co = bpy.data.objects.new('UL_CamSol', cam); sc.collection.objects.link(co); co.location = (0, 0, 800); co.rotation_euler = (0, 0, 0); sc.camera = co
    sc.render.filepath = os.path.join(C.ART, 'out', slug, 'sol_ultra.png')
    return ext


def hauteurs(ext, PX=2048):
    """hauteur du sol du jeu (tous les maillages de RK_SOL) à mi-résolution ; ligne 0 = nord"""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V, F = [], []
    for o in bpy.data.collections['RK_SOL'].all_objects:
        if o.type != 'MESH' or o.name.startswith('UL_'): continue
        mw = o.matrix_world; b0 = len(V)
        V += [mw @ v.co for v in o.data.vertices]; F += [tuple(b0 + i for i in p.vertices) for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(V, F)
    # emprise des constructions et du décor du niveau 1 (invisibles à la caméra, mais leur ombre de contact noircit le sol
    # juste dessous) : ces pixels sont traités comme des trous et remplis par la couleur voisine
    V2, F2 = [], []
    dg = bpy.context.evaluated_depsgraph_get()
    if bpy.data.collections.get('RK_DECOR'):
        for o in bpy.data.collections['RK_DECOR'].all_objects:
            if o.type != 'MESH': continue
            if any(k in o.name.lower() for k in ('bulle', 'verre')): continue   # dômes de verre : ils couvraient toute l'île (sol des Hommes-Poissons noir)
            me = o.evaluated_get(dg).to_mesh(); mw = o.matrix_world; b0 = len(V2)
            V2 += [mw @ v.co for v in me.vertices]; F2 += [tuple(b0 + i for i in p.vertices) for p in me.polygons]
            o.evaluated_get(dg).to_mesh_clear()
    bvd = BVHTree.FromPolygons(V2, F2) if F2 else None
    H = PX // 2; HZ = np.full((H, H), -3.0, np.float32); DM = np.zeros((H, H), np.float32); pu = 2 * ext / H; t0 = time.time()
    for j in range(H):
        yb = ext - (j + .5) * pu
        for i in range(H):
            o_ = Vector((-ext + (i + .5) * pu, yb, 500.0))
            hit = bvh.ray_cast(o_, Vector((0, 0, -1)))
            if hit[0] is not None: HZ[j, i] = hit[0].z
            if bvd is not None:
                hd = bvd.ray_cast(o_, Vector((0, 0, -1)))
                if hd[0] is not None and hd[0].z > HZ[j, i] + .05: DM[j, i] = 1
    print('hauteurs du sol : %.2f → %.2f, emprise du décor %.1f %%, %.0f s' % (float(HZ.min()), float(HZ.max()), DM.mean() * 100, time.time() - t0), flush=True)
    return HZ, DM


def _flou(x, r):
    """flou ≈ gaussien de rayon r (trois flous en boîte séparables, numpy seul : le Python de Blender n'a pas PIL)"""
    import numpy as np
    k = max(1, int(round(r * .9)))
    for _ in range(3):
        for ax in (0, 1):
            pad = [(0, 0)] * x.ndim; pad[ax] = (k + 1, k)
            c = np.cumsum(np.pad(x, pad, mode='edge'), axis=ax, dtype=np.float64)
            n = x.shape[ax]
            x = ((np.take(c, range(2 * k + 1, 2 * k + 1 + n), axis=ax) - np.take(c, range(0, n), axis=ax)) / (2 * k + 1)).astype(np.float32)
    return x


def _agrandir(x, n):
    """agrandissement bilinéaire (numpy) d'une image carrée"""
    import numpy as np
    m = x.shape[0]; c = (np.arange(n) + .5) * m / n - .5; c = np.clip(c, 0, m - 1)
    i0 = np.floor(c).astype(int); i1 = np.minimum(i0 + 1, m - 1); f = (c - i0).astype(np.float32)
    r = x[i0] * (1 - f)[:, None] + x[i1] * f[:, None]
    return r[:, i0] * (1 - f)[None, :] + r[:, i1] * f[None, :]


def finir(slug, ext, HZ, S, PX, Q=88, dt=0.0, img=None):
    """image rendue (fichier PNG, ou img = image Blender « Render Result ») + hauteurs → sol_ultra.webp (trous remplis) et manifeste"""
    import numpy as np
    import rk_common as C
    out = os.path.join(C.ART, 'out', slug); man_p = os.path.join(out, 'manifest.json'); png = os.path.join(out, 'sol_ultra.png')
    HZ, DM = HZ
    Z0, Z1 = float(HZ.min()), float(HZ.max()) + .01
    im = bpy.data.images.load(png, check_existing=False)
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[::-1].copy()   # Blender : ligne 0 en bas → ligne 0 en haut (nord)
    bpy.data.images.remove(im)
    cov = ((a[..., 3] > .03) & (_agrandir(DM, PX) < .25)).astype(np.float32); rgb = a[..., :3] * cov[..., None]
    acc = np.zeros_like(rgb); done = np.zeros(cov.shape, bool)
    for r in (2, 6, 16, 40, 100):   # push-pull : flous de plus en plus larges, normalisés par la couverture
        bc = _flou(cov, r); br = np.stack([_flou(rgb[..., k], r) for k in range(3)], -1)
        take = (~done) & (bc > .02)
        acc[take] = br[take] / bc[take][:, None]; done |= take
    a[..., :3] = np.where(cov[..., None] > 0, a[..., :3], acc)
    a[..., 3] = np.clip(_agrandir((HZ - Z0) / (Z1 - Z0), PX), 0, 1)
    webp = os.path.join(out, 'sol_ultra.webp')
    o = bpy.data.images.new('UL_SolUltra', PX, PX, alpha=True); o.alpha_mode = 'STRAIGHT'
    o.pixels.foreach_set(np.ascontiguousarray(a[::-1]).ravel())
    o.filepath_raw = webp; o.file_format = 'WEBP'
    sc = bpy.context.scene; ims = sc.render.image_settings
    ims.file_format = 'WEBP'; ims.color_mode = 'RGBA'; ims.quality = Q
    o.save_render(webp, scene=sc); bpy.data.images.remove(o)
    ims.file_format = 'PNG'
    os.remove(png)
    man = json.load(open(man_p, encoding='utf-8'))
    man['ultra'] = {'sol': {'fichier': 'sol_ultra.webp', 'ext': ext, 'px': PX, 'h': [round(Z0, 4), round(Z1, 4)], 'octets': os.path.getsize(webp), 'rendu_s': round(dt, 1),
                            'echantillons': S, 'note': 'RVB : vue de dessus Cycles du sol Ultra (sans mer ni constructions) ; A : hauteur du sol entre h[0] et h[1] ; ligne 0 = nord (y jeu = -ext)'}}
    json.dump(man, open(man_p, 'w', encoding='utf-8'), ensure_ascii=False)
    print('SOL ULTRA FINI', slug, PX, 'px', round(dt), 's', os.path.getsize(webp), 'octets', flush=True)
    return webp


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    slug = argv[0]
    S = next((int(a[4:]) for a in argv if a.startswith('ech=')), 128)
    PX = next((int(a[3:]) for a in argv if a.startswith('px=')), 2048)
    Q = next((int(a[2:]) for a in argv if a.startswith('q=')), 88)
    ext = preparer(slug, S, PX); HZ = hauteurs(ext, PX)
    t = time.time(); bpy.ops.render.render(write_still=True)
    finir(slug, ext, HZ, S, PX, Q, time.time() - t)
