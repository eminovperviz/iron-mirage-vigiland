"""python build.py <model> [...] [--preview]  - builds assets/models/<model>.bin from models/<model>.py (needs `pip install bpy pillow numpy`).
--quick: lod0 only, nothing written. --preview: Cycles contact sheet of VIEWS into $SHOTS/<model>.jpg; VIEW=0,2 picks views."""
import importlib, sys, os, time
sys.path[:0] = [os.path.dirname(__file__), os.path.join(os.path.dirname(__file__), 'models')]
import lib
names = [a for a in sys.argv[1:] if not a.startswith('-')]; prev = '--preview' in sys.argv; quick = '--quick' in sys.argv
for n in names:
    t = time.time(); mod = importlib.import_module(n); lods = []
    for lod in ((0,) if quick else (0, 1)): lib.reset(); lods.append(mod.make(lod))
    lib.write(n + ('_quick' if quick else ''), lods, getattr(mod, 'EXTRA', None)) if not quick else print({k: len(v['pos']) // 3 for k, v in lods[0].items()})
    if prev:
        d = os.environ.get('SHOTS', '/tmp'); lib.preview({k: v for k, v in lods[0].items() if k not in ('wf', 'wr', 'col')} | (mod.placed(lods[0]) if hasattr(mod, 'placed') else {}), f'{d}/{n}.jpg', [mod.VIEWS[int(i)] for i in os.environ['VIEW'].split(',')] if os.environ.get('VIEW') else mod.VIEWS)
    print(n, round(time.time() - t, 1), 's')
