"""Lance la chaîne Ultra DANS un Blender déjà ouvert (session avec interface, ex. Blender de l'utilisateur piloté par MCP).
Différences avec la ligne de commande : pas de remise à zéro des préférences (le serveur MCP doit rester actif), rendu GPU,
exécution par minuterie (l'appel MCP rend la main tout de suite) et avancement écrit dans ultra_etat.json.
Usage (dans Blender) : import ultra_remote; ultra_remote.lancer(vues=[...], echantillons=512, largeur=1920)"""
import os, sys, json, time, traceback, math
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
ETAT = os.path.join(HERE, '..', 'out', 'ultra_etat.json')


def _etat(**kw):
    d = {}
    if os.path.exists(ETAT):
        try: d = json.load(open(ETAT))
        except Exception: d = {}
    d.update(kw); d['t'] = time.strftime('%H:%M:%S')
    os.makedirs(os.path.dirname(ETAT), exist_ok=True); json.dump(d, open(ETAT, 'w'), indent=1)


def _gpu():
    cp = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
        try:
            cp.compute_device_type = t; cp.refresh_devices()
            if any(d.type == t for d in cp.devices):
                for d in cp.devices: d.use = d.type == t
                return t
        except Exception: pass
    return None


def _patch():
    if HERE not in sys.path: sys.path.insert(0, HERE)
    import rk_common as C, ultra_lib as U
    def new_scene():
        sc = bpy.data.scenes.new('RK_Ultra')
        for win in bpy.context.window_manager.windows: win.scene = sc
        for s in list(bpy.data.scenes):
            if s != sc: bpy.data.scenes.remove(s)
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
        for c in list(bpy.data.collections): bpy.data.collections.remove(c)
        for n in ['RK_SOL', 'RK_DECOR', 'RK_VILLE_2', 'RK_VILLE_3', 'RK_VILLE_4', 'RK_REPERES']:
            c = bpy.data.collections.new(n); sc.collection.children.link(c)
        sc.unit_settings.system = 'NONE'
        w = bpy.data.worlds.new('RK_Ciel'); sc.world = w
        return sc
    C.new_scene = new_scene
    cu0 = U.cycles_ultra
    def cycles_ultra(*a, **k):
        sc = cu0(*a, **k); dev = _gpu(); sc.cycles.device = 'GPU' if dev else 'CPU'; return sc
    U.cycles_ultra = cycles_ultra
    return C, U


def lancer(vues=None, echantillons=512, largeur=1920, construire=True):
    _etat(etape='démarrage', fini=False, erreur=None, rendus=[])
    def run():
        try:
            C, U = _patch()
            t0 = time.time()
            if construire:
                _etat(etape='construction de la scène Ultra')
                src = open(os.path.join(HERE, 'ultra_alabasta.py'), encoding='utf-8').read()
                exec(compile(src, 'ultra_alabasta.py', 'exec'), {'__name__': '__ultra__', '__file__': os.path.join(HERE, 'ultra_alabasta.py')})
                _etat(etape='scène construite', construction_s=round(time.time() - t0))
            import ultra_render_vues as RV
            V = RV.vues('alabasta')
            sc = U.cycles_ultra(echantillons, largeur, int(largeur * 10 / 16))
            out = os.path.join(HERE, '..', 'out', 'alabasta', 'ultra'); os.makedirs(out, exist_ok=True)
            faits = []
            for nm in (vues or list(V)):
                tg, (az, el), dist, foc, fs = V[nm]
                U.camera_view(tg, az, el, dist, foc, dof=fs > 0, fstop=fs or 8)
                png = os.path.join(out, 'ultra_%s.png' % nm); sc.render.filepath = png
                _etat(etape='rendu ' + nm); t = time.time()
                bpy.ops.render.render(write_still=True)
                im = bpy.data.images.load(png); im.file_format = 'JPEG'
                sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
                im.save_render(png[:-4] + '.jpg', scene=sc); bpy.data.images.remove(im)
                sc.render.image_settings.file_format = 'PNG'
                faits.append([nm, round(time.time() - t)]); _etat(rendus=faits)
            _etat(etape='fini', fini=True, total_s=round(time.time() - t0))
        except Exception:
            _etat(etape='erreur', fini=True, erreur=traceback.format_exc()[-3000:])
        return None
    bpy.app.timers.register(run, first_interval=.2)
    return 'lancé'
