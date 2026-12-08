"""Sols Ultra du jeu rendus DANS le Blender ouvert de l'utilisateur, sous ses yeux : chaque île est chargée dans la scène,
la vue 3D montre l'île en aperçu matériaux, puis le rendu Cycles s'affiche dans la fenêtre de rendu.
Enchaînement par minuterie (l'appel MCP rend la main tout de suite ; l'interface reste utilisable entre deux étapes).
Reprenable : une île finie a art/out/<slug>/ultra/SOL_FINI. État : art/out/ultra_sol_etat.json ; journal : art/out/ultra_sol.log.
Usage (dans Blender) : import ultra_sol_gui as G; G.lancer(['alabasta', ...], ech=128, px=2048)   — G.arreter() pour stopper
Le fichier .blend de l'île est extrait du dépôt (git show) s'il manque (clone en extraction partielle)."""
import os, sys, json, time, subprocess, traceback
import bpy
from bpy.app.handlers import persistent
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
ART = os.path.abspath(os.path.join(HERE, '..')); SRC = os.path.dirname(ART)
ETAT = os.path.join(ART, 'out', 'ultra_sol_etat.json'); LOG = os.path.join(ART, 'out', 'ultra_sol.log')
G = {'file': [], 'etape': 'arret', 'slug': None, 'ext': None, 'HZ': None, 'rendu': None, 't': 0, 'S': 128, 'PX': 2048, 'stop': False}


def log(*a):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')


def etat(**kw):
    d = {'etape': G['etape'], 'ile': G['slug'], 'reste': len(G['file']), 't': time.strftime('%H:%M:%S')}; d.update(kw)
    json.dump(d, open(ETAT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def _ouvrir(filepath, **_):
    """remplace bpy.ops.wm.open_mainfile : la scène de l'île est ajoutée au fichier ouvert (ouvrir un fichier couperait le
    serveur MCP et vide l'interface). Table rase d'abord : sinon les collections de l'île précédente gardent les noms
    (RK_SOL…) et celles de la nouvelle deviennent RK_SOL.001"""
    tmp = bpy.data.scenes.new('RK_vide')
    for w in bpy.context.window_manager.windows: w.scene = tmp
    for s_ in list(bpy.data.scenes):
        if s_ != tmp: bpy.data.scenes.remove(s_)
    for coll in (bpy.data.objects, bpy.data.collections, bpy.data.meshes, bpy.data.materials, bpy.data.node_groups, bpy.data.worlds,
                 bpy.data.cameras, bpy.data.lights, bpy.data.curves):
        for d in list(coll):
            try: coll.remove(d)
            except Exception: pass
    for im in list(bpy.data.images):
        if im.type == 'IMAGE':
            try: bpy.data.images.remove(im)
            except Exception: pass
    with bpy.data.libraries.load(filepath, link=False) as (src, dst):
        dst.scenes = src.scenes[:1]
    sc = dst.scenes[0]
    for w in bpy.context.window_manager.windows: w.scene = sc
    bpy.data.scenes.remove(tmp)


def _blend(slug):
    p = os.path.join(ART, 'blender', 'islands', {'water7': 'water_7'}.get(slug, slug) + '.blend')
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        rel = 'sources/art/blender/islands/' + os.path.basename(p)
        with open(p, 'wb') as f:
            subprocess.run(['git', 'show', 'HEAD:' + rel], cwd=SRC, stdout=f, check=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    return p


def _montrer():
    """vue 3D : l'île en aperçu matériaux, vue de dessus par la caméra du sol"""
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == 'VIEW_3D':
                sp = a.spaces.active; sp.shading.type = 'MATERIAL'
                try: sp.region_3d.view_perspective = 'CAMERA'
                except Exception: pass
                a.tag_redraw()


@persistent
def _fin_rendu(*_):
    G['rendu'] = 'fini'


@persistent
def _annule(*_):
    G['rendu'] = 'annule'


def _pas():
    import ultra_sol_ile as S
    try:
        if G['stop']:
            G['etape'] = 'arret'; etat(); log('ARRÊT demandé'); return None
        e = G['etape']
        if e == 'suivante':
            while G['file'] and os.path.exists(os.path.join(ART, 'out', G['file'][0], 'ultra', 'SOL_FINI')): G['file'].pop(0)
            if not G['file']:
                G['etape'] = 'fini'; etat(); log('TOUT FINI'); return None
            G['slug'] = G['file'][0]; G['etape'] = 'preparation'; etat(); return .3
        if e == 'preparation':
            slug = G['slug']; G['t'] = time.time(); _blend(slug)
            import ultra_lib as U
            p = os.path.join(HERE, 'ultra_ile.py'); src = open(p, encoding='utf-8').read().replace('bpy.ops.wm.open_mainfile(filepath=', '_ouvrir(filepath=')
            argv0 = sys.argv; sys.argv = [argv0[0], '--', {'water_7': 'water7'}.get(slug, slug), str(G['S']), '__aucune_vue__']   # Water 7 : build_water7.py
            try: exec(compile(src, p, 'exec'), {'__file__': p, '__name__': 'ultra_ile_sol', '_ouvrir': _ouvrir})
            finally: sys.argv = argv0
            G['ext'] = S.scene_sol(slug, G['S'], G['PX']); _montrer()
            G['etape'] = 'hauteurs'; etat(); log('préparée', slug); return .5
        if e == 'hauteurs':
            G['HZ'] = S.hauteurs(G['ext'], G['PX']); G['etape'] = 'rendu'; etat(); return .3
        if e == 'rendu':
            for hl, f in ((bpy.app.handlers.render_complete, _fin_rendu), (bpy.app.handlers.render_cancel, _annule)):
                if f not in hl: hl.append(f)
            G['rendu'] = 'en cours'; G['t_r'] = time.time()
            bpy.context.preferences.view.render_display_type = 'WINDOW'
            w = bpy.context.window_manager.windows[0]
            with bpy.context.temp_override(window=w, screen=w.screen):
                bpy.ops.render.render('INVOKE_DEFAULT')
            G['etape'] = 'attente'; etat(); return 2.0
        if e == 'attente':
            if G['rendu'] == 'en cours': return 2.0
            if G['rendu'] == 'annule':
                G['etape'] = 'arret'; etat(erreur='rendu annulé'); log('rendu annulé', G['slug']); return None
            slug = G['slug']; dt = time.time() - G['t_r']
            png = os.path.join(ART, 'out', slug, 'sol_ultra.png')
            bpy.data.images['Render Result'].save_render(png, scene=bpy.context.scene)
            S.finir(slug, G['ext'], G['HZ'], G['S'], G['PX'], 88, dt)
            os.makedirs(os.path.join(ART, 'out', slug, 'ultra'), exist_ok=True)
            open(os.path.join(ART, 'out', slug, 'ultra', 'SOL_FINI'), 'w').write('ok')
            log('OK', slug, 'rendu %.0f s, total %.0f s' % (dt, time.time() - G['t']))
            G['file'].pop(0); G['etape'] = 'suivante'; etat(); return 1.0
    except Exception as ex:
        log('ERREUR', G['slug'], ex, traceback.format_exc()[-1500:])
        etat(erreur=str(ex))
        if G['file']: G['file'].pop(0)
        G['etape'] = 'suivante'; return 1.0
    return None


def lancer(slugs, ech=128, px=2048):
    G.update(file=list(slugs), etape='suivante', S=ech, PX=px, stop=False)
    log('DÉBUT', len(slugs), 'îles', ech, 'éch.', px, 'px'); etat()
    if not bpy.app.timers.is_registered(_pas): bpy.app.timers.register(_pas, first_interval=.5, persistent=True)


def arreter():
    G['stop'] = True
