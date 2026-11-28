# Third-party software and assets

## Bundled in YtDownloader.exe

| Software | License | Link |
|---|---|---|
| yt-dlp | The Unlicense | https://github.com/yt-dlp/yt-dlp |
| Python | Python Software Foundation License | https://docs.python.org/3/license.html |
| Pillow | MIT-CMU (HPND) | https://github.com/python-pillow/Pillow/blob/main/LICENSE |
| Tcl/Tk (tkinter) | Tcl/Tk License (BSD-style) | https://www.tcl.tk/software/tcltk/license.html |
| PyInstaller bootloader | GPL 2.0 with an exception that allows distributing the built program | https://github.com/pyinstaller/pyinstaller/blob/develop/COPYING.txt |

yt-dlp also pulls in a few small helper libraries (for example `certifi`, `brotli`, `mutagen`, `pycryptodomex`); each keeps its own license.

## Assets

| Asset | Source | License |
|---|---|---|
| Interface font "jf open 粉圓" 2.1 (`src/ytdownloader/assets/fonts/`) | [justfont/open-huninn-font](https://github.com/justfont/open-huninn-font); the Han characters derive from Kosugi Maru | SIL Open Font License 1.1 (Han part: Apache-2.0). Full text: `src/ytdownloader/assets/fonts/jf-openhuninn-LICENSE.txt` |
| App icon (`src/ytdownloader/assets/`) | Drawn for this project by `scripts/make_icon.py` | MIT, same as the code |

## Not included

FFmpeg is **not** bundled. If you add it yourself, it is covered by its own license (LGPL / GPL, depending on the build): https://ffmpeg.org/legal.html
