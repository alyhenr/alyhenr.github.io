"""Fetches the CC0 assets the key frames are rendered from into a cache folder (never the repo).
Poly Haven (models, textures, HDRIs) and Blender Studio's human base meshes, all CC0.
  python3 design/tools/fetch-assets.py <cache> [--res 1k|2k|4k] <asset-id> ... [human]
Models land in <cache>/<id>/<id>.blend with their textures; textures as <cache>/<id>/*.jpg|exr|png; HDRIs as <cache>/<id>.exr."""
import json, sys, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = {'User-Agent': 'render-fetch/1.0'}
HUMAN = 'https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip'

def get(url, to=None):
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
    if to is None:
        return data
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_bytes(data)

def fetch(cache, name, res):
    if name == 'human':
        to = cache / 'human'
        if not to.exists():
            get(HUMAN, cache / 'human.zip')
            zipfile.ZipFile(cache / 'human.zip').extractall(to)
        return f'human: {[str(p) for p in to.rglob("*.blend")]}'
    files = json.loads(get(f'https://api.polyhaven.com/files/{name}'))
    if 'hdri' in files:
        to = cache / f'{name}.exr'
        if not to.exists():
            get(files['hdri'][res]['exr']['url'], to)
        return f'{name}: {to}'
    blend = files['blend'][res]['blend']
    to = cache / name
    main = to / f'{name}.blend'
    if not main.exists():
        for rel, f in blend.get('include', {}).items():
            path = (to / rel).resolve()
            if to.resolve() not in path.parents:
                raise SystemExit(f'{name}: refuses the path {rel}')
            get(f['url'], path)
        get(blend['url'], main)
    return f'{name}: {main}'

if __name__ == '__main__':
    args = sys.argv[1:]
    res = '2k'
    if '--res' in args:
        i = args.index('--res'); res = args[i + 1]; del args[i:i + 2]
    cache = Path(args[0]).resolve()
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(lambda n: fetch(cache, n, res), args[1:]):
            print(line)
