"""Launch the local FS32 transport cartridge with a loopback-only file server."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import subprocess
from urllib.parse import unquote, urlsplit
import webbrowser


HERE = Path(__file__).resolve().parent
FILES = {f'/{name}': HERE / name for name in (
    'index.html', 'openttd.html', 'adapter.js', 'openttd.js', 'openttd-fs32.wasm', 'openttd.data',
)}
FILES['/'] = FILES['/index.html']


class PlayerHandler(SimpleHTTPRequestHandler):
    def send_head(self):
        target = FILES.get(unquote(urlsplit(self.path).path))
        if target is None:
            self.send_error(404)
            return None
        self.target = target
        return super().send_head()

    def translate_path(self, path):
        return str(self.target)


def open_player(url):
    for folder in (os.environ.get('ProgramFiles'), os.environ.get('ProgramFiles(x86)')):
        if folder:
            firefox = Path(folder) / 'Mozilla Firefox' / 'firefox.exe'
            if firefox.is_file():
                subprocess.Popen([str(firefox), '-new-tab', url])
                return
    webbrowser.open_new_tab(url)


if __name__ == '__main__':
    with ThreadingHTTPServer(('127.0.0.1', 0), PlayerHandler) as server:
        url = f'http://127.0.0.1:{server.server_port}/index.html'
        print(f'{url}\nKeep this window open while playing. Press Ctrl+C to close the player server.', flush=True)
        open_player(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
