'use strict';
// The bundled engine probes a legacy socket at startup. This player is offline.
window.WebSocket = undefined;
Module.arguments = ['-c', '/fs32.cfg', '-g', '-G', '3201984', '-r', '640x480'];
Module.preRun.push(() => FS.writeFile('/fs32.cfg',
  '[game_creation]\nmap_x = 6\nmap_y = 6\nnumber_towns = 2\nindustry_density = 2\n[gui]\nzoom_min = 0\n'));

let fs32Enabled = false;
Module.fs32Viewport = (dpi, x, y) => {
  if (!fs32Enabled) return;
  const memory = Module.asm.ag.buffer;
  const words = new Uint32Array(memory);
  const dp = dpi >>> 2;
  const first = words[dp] >>> 2;
  const width = words[dp + 3];
  const height = words[dp + 4];
  const pitch = words[dp + 5];
  if (width > pitch || !width || !height || first + (height - 1) * pitch + width > words.length) return;

  const screenWidth = Module.canvas.width;
  const screenHeight = Module.canvas.height;
  if (screenWidth < 320 || screenHeight < 240) return;
  for (let row = 0; row < height;) {
    const gridY = Math.floor((y + row) * 240 / screenHeight);
    const nextRow = Math.min(height, Math.ceil((gridY + 1) * screenHeight / 240) - y);
    const sourceRow = first + row * pitch;
    for (let col = 0; col < width;) {
      const gridX = Math.floor((x + col) * 320 / screenWidth);
      const nextCol = Math.min(width, Math.ceil((gridX + 1) * screenWidth / 320) - x);
      const pixel = words[sourceRow + col];
      const upper = pixel & 0x00f8f8f8;
      const color = (pixel & 0xff000000) | upper | (upper >>> 5 & 0x00070707);
      for (let dest = row; dest < nextRow; ++dest) {
        const offset = first + dest * pitch;
        words.fill(color, offset + col, offset + nextCol);
      }
      col = nextCol;
    }
    row = nextRow;
  }
};

Module.locateFile = (name, directory) =>
  directory + (name === 'openttd.wasm' ? 'openttd-fs32.wasm' : name);

function setScanout(enabled) {
  fs32Enabled = enabled;
  if (Module.calledRun && Module.asm?.fs32Dirty) {
    Module.asm.fs32Dirty(0, 0, Module.canvas.width, Module.canvas.height);
  }
  window.dispatchEvent(new Event('displaychange'));
}
function isScanoutEnabled() {
  return fs32Enabled;
}
window.addEventListener('keydown', event => {
  if (event.code !== 'F8') return;
  event.preventDefault();
  event.stopImmediatePropagation();
  if (!event.repeat) setScanout(!fs32Enabled);
}, true);
