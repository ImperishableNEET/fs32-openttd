"""Prepare a local OpenTTD player from the pinned upstream web build."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
REVISION = '6bfe1bb331e2a61f0261474f2d6ee1123f6b0e89'
UPSTREAM = f'https://raw.githubusercontent.com/pelya/openttd-touch-webapp/{REVISION}/'
DIGESTS = {
    'openttd.html': 'b3296a2f3294d7cfd4db4d8e7e0800bbae2ed410cd295f8da011df6644e4d5bb',
    'openttd.js': 'e2f01c7274d5e831762dd1eb6992d949678b00e69c754ac6d1363e1f3657f1a1',
    'openttd.wasm': '0e3940ebdb711504de3cdb56600d3bc551b9a5399c4fb37eadc940ba92983f2f',
    'openttd.data': 'bd5503d1fcc0b6a492a242c7eb5f60621186f98b9ca418fbebf18ce79b5757d3',
}


def upstream_file(name, directory):
    if directory:
        data = (directory / name).read_bytes()
    else:
        print(f'Fetching {name} from the pinned upstream checkout.', flush=True)
        with urlopen(UPSTREAM + name, timeout=90) as resource:
            data = resource.read()
    if sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError(f'Unexpected upstream file digest for {name}')
    return data


def substitute(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f'Unexpected upstream player markup near {before}')
    return text.replace(before, after)


def prepare(directory):
    assets = {name: upstream_file(name, directory) for name in DIGESTS}
    html = assets['openttd.html'].decode('utf-8')
    html = substitute(html, '<head>', '<head><meta http-equiv="Content-Security-Policy" content="connect-src \'self\'">')
    html = substitute(html, '<link href=openttd.webapp rel=manifest><link href=openttd.256.png rel=icon>', '')
    html, counters = re.subn(r'<a href=https://hits\.seeyoufarm\.com><img [^>]+></a>', '', html)
    if counters != 1:
        raise ValueError('Unexpected upstream page counter markup')
    html = substitute(html, '<script async src=openttd.js>',
                      '<script src="adapter.js"></script><script async src=openttd.js>')
    glue = assets['openttd.js'].decode('utf-8')
    glue = substitute(glue, 'function createWasm(){var info=',
                      'function createWasm(){asmLibraryArg.fs32Viewport=Module.fs32Viewport;var info=')
    assets['openttd.html'] = html.encode('utf-8')
    assets['openttd.js'] = glue.encode('utf-8')
    for name, data in assets.items():
        (HERE / name).write_bytes(data)
    subprocess.run([sys.executable, '-B', str(HERE / 'build-viewport.py')], check=True)
    print('Local player prepared. Run python serve.py to play.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-dir', type=Path, help='Read the pinned files from an existing upstream checkout')
    prepare(parser.parse_args().from_dir)
