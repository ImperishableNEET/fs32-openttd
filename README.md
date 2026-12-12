# OpenTTD on the Field Station 32 display

This integration adds an FS32 map mode to the pinned OpenTTD web build. It starts a 64 × 64 temperate map with seed 3201984. OpenTTD draws terrain and sprites into the viewport. FS32 reduces that area to an RGB555 palette and a 320 × 240 sampling grid. The engine then draws labels, windows, menus and tooltips at the original resolution. Both views use the same pointer coordinates.

## Prepare a local player

Install Python 3 and Binaryen 118. Set `BINARYEN_BIN` to the directory containing `wasm-dis` and `wasm-as`. Run:

```sh
python prepare.py
python serve.py
```

The first command downloads four digest-checked files directly from the upstream checkout and builds the local viewport patch. For an offline preparation, use `python prepare.py --from-dir /path/to/pinned/checkout`. The second command opens a browser and serves only the player files at a loopback address. Keep its window open while playing.

Right-drag to pan. Use the right toolbar for road and rail construction and select **OK** to confirm construction. The map effect is on by default. **FS32 scanout** or **F8** toggles it. **Fullscreen** or **Alt+Enter** fills the display. Reloading starts a new map.

## Source and license

The FS32 launcher, viewport hook, and preparation and serving scripts are distributed under the [MIT license](LICENSE). This repository contains the integration source. Preparing it locally uses the byte-for-byte stock engine and data from [pelya/openttd-touch-webapp](https://github.com/pelya/openttd-touch-webapp/tree/6bfe1bb331e2a61f0261474f2d6ee1123f6b0e89) before applying the small viewport patch. The pinned webapp identifies [Android fork branch 12](https://github.com/pelya/openttd-android/tree/12) and Emscripten 3.0.0 as its build sources. Its README leaves the exact engine source revision unspecified.

The downloaded payload retains the upstream licenses and credits. It includes OpenGFX 7.1 and OpenMSX 0.4.2 under GPLv2 and OpenSFX 1.0.3 sounds under CC BY-SA 3.0. OpenSFX describes GPLv2-or-later and CDDL 1.1 terms for its other files.
