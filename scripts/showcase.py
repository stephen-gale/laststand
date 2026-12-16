# Showcase images: one per wild zone, every mob its camps can hold lined up in its idle pose on a quiet backdrop, as an
# asset marketplace shows a pack (showcase.html, src/showcase.ts). Renders the models in public/models as they are now,
# so re-run it whenever mobs change:
#   python3 -I scripts/showcase.py                  # every zone, into shots/showcase/
#   python3 -I scripts/showcase.py moonwood cave    # just these
#   OUT=/some/dir python3 -I scripts/showcase.py
# Starts Vite's dev server for the page (the game's own build is untouched). Images are 1600 x 900 at 2x (3200 x 1800).
import os, signal, socket, subprocess, sys, time
from playwright.sync_api import sync_playwright

ZONES = ['forest', 'plains', 'cave', 'swamp', 'desert', 'haunted', 'jungle', 'snow', 'peaks', 'cove', 'canyons', 'moonwood', 'crater', 'plague', 'hinterlands', 'barrens', 'felwood']
zones = sys.argv[1:] or ZONES
out = os.environ.get('OUT', 'shots/showcase')
os.makedirs(out, exist_ok=True)
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with socket.socket() as s:
    s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]
vite = subprocess.Popen(['npx', 'vite', '--port', str(port), '--strictPort', '--host', '127.0.0.1'], cwd=root,
                        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, start_new_session=True)
try:
    for _ in range(120):
        if vite.poll() is not None:
            sys.exit(f'vite did not start: {vite.stderr.read().decode()}')
        try:
            socket.create_connection(('127.0.0.1', port), 0.5).close(); break
        except OSError:
            time.sleep(0.5)
    chrome = os.environ.get('CHROME', '/usr/bin/google-chrome')
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        ctx = b.new_context(viewport={'width': 1600, 'height': 900}, device_scale_factor=2)
        for z in zones:
            pg = ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto(f'http://127.0.0.1:{port}/showcase.html?zone={z}')
            pg.wait_for_function('window.__ready || window.__error', timeout=180000)
            err = pg.evaluate('window.__error')
            if err or errors:
                print(f'{z}: failed: {err or errors}', file=sys.stderr)
            else:
                path = os.path.join(out, f'{z}.png')
                pg.screenshot(path=path)
                print(path)
            pg.close()
        b.close()
finally:
    os.killpg(vite.pid, signal.SIGTERM) # (npx and the vite under it)
