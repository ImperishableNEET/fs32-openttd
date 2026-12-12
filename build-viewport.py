from pathlib import Path
import hashlib
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'openttd.wasm'
EXPECTED = '0e3940ebdb711504de3cdb56600d3bc551b9a5399c4fb37eadc940ba92983f2f'
BINARYEN = Path(os.environ['BINARYEN_BIN'])

# Binaryen symbol names and scratch offsets are specific to the pinned binary.
# ViewportDoDraw has populated the unzoomed DrawPixelInfo at stack + 16.
# label 208 starts the overlay handling, before ViewportDrawStrings.
SITE = '          (block $label$208\n'
HOOK = '''          (call $fs32Viewport
           (i32.add (local.get $6) (i32.const 16))
           (local.get $24)
           (local.get $25)
          )
'''

if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != EXPECTED:
    raise ValueError('Unexpected OpenTTD source binary')

with tempfile.TemporaryDirectory() as temp:
    assembly = Path(temp) / 'openttd.wat'
    subprocess.run([BINARYEN / 'wasm-dis', SOURCE, '-o', assembly], check=True)
    text = assembly.read_text(encoding='utf-8')
    start = text.index('\n (func $2722 ')
    end = text.index('\n (func ', start + 1)
    viewport = text[start:end]
    if viewport.count(SITE) != 1:
        raise ValueError('Viewport overlay boundary could not be identified')
    text = text[:start] + viewport.replace(SITE, HOOK + SITE) + text[end:]
    exports = text.index('\n (export ')
    text = text[:exports] + '\n (export "fs32Dirty" (func $522))' + text[exports:]
    imports = text.index('\n (import ')
    text = text[:imports] + '\n (import "a" "fs32Viewport" (func $fs32Viewport (param i32 i32 i32)))' + text[imports:]
    assembly.write_text(text, encoding='utf-8')
    subprocess.run([BINARYEN / 'wasm-as', assembly, '--all-features', '-o', ROOT / 'openttd-fs32.wasm'], check=True)
