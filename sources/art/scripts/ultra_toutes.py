"""Rendus Ultra de toutes les îles, l'une après l'autre (reprenable : une île terminée a art/out/<slug>/ultra/FINI).
Usage : blender -b --python ultra_toutes.py -- [echantillons]   (journal : art/out/ultra_toutes.log)"""
import sys, os, subprocess, glob, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(os.path.dirname(HERE)); ART = os.path.join(SRC, 'art')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ech = argv[0] if argv else '256'
BIN = sys.executable if sys.executable.lower().endswith('blender.exe') else __import__('bpy').app.binary_path
slugs = sorted(os.path.basename(f)[6:-3] for f in glob.glob(os.path.join(HERE, 'build_*.py')))
slugs = [s for s in slugs if not s.endswith('_maquette')]
LOG = open(os.path.join(ART, 'out', 'ultra_toutes.log'), 'a', encoding='utf-8')
def log(*a):
    LOG.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n'); LOG.flush()
log('DEBUT', len(slugs), 'îles', ech, 'échantillons')
for s in slugs:
    fini = os.path.join(ART, 'out', s, 'ultra', 'FINI')
    if os.path.exists(fini): continue
    blend = os.path.join(ART, 'blender', 'islands', s + '.blend')
    t0 = time.time()
    if not os.path.exists(blend):
        with open(os.path.join(ART, 'out', 'ultra_build_%s.log' % s), 'w', encoding='utf-8', errors='replace') as lf:
            subprocess.run([BIN, '-b', '--factory-startup', '--python', os.path.join(HERE, 'build_%s.py' % s)], cwd=SRC, stdout=lf, stderr=subprocess.STDOUT)
        if not os.path.exists(blend):
            log('ECHEC construction', s); continue
    os.makedirs(os.path.join(ART, 'out', s, 'ultra'), exist_ok=True)
    lp = os.path.join(ART, 'out', s, 'ultra', 'rendu.log')
    with open(lp, 'w', encoding='utf-8', errors='replace') as lf:
        subprocess.run([BIN, '-b', '--factory-startup', '--python', os.path.join(HERE, 'ultra_ile.py'), '--', s, ech], cwd=SRC, stdout=lf, stderr=subprocess.STDOUT)
    ok = 'ULTRA FINI' in open(lp, encoding='utf-8', errors='replace').read()
    if ok: open(fini, 'w').write('ok')
    log('OK' if ok else 'ECHEC rendu', s, '%.0f s' % (time.time() - t0))
log('FIN')
