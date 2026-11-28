# Video Downloader

**English** · [繁體中文](README.zh-TW.md) · [简体中文](README.zh-CN.md)

A small, friendly Windows app for downloading **your own videos** (or any video you have permission to download) as MP4 or audio. Paste a link, pick video or audio, press download. No account, no ads, no tracking.

![screenshot](docs/screenshot-en.png)

## Features

- 🎬 **Video (MP4)** or 🎵 **audio only**
- Pick the quality: best available, up to 1080p / 720p / 480p / 360p
- Audio as M4A (most compatible), original best quality, or MP3 (needs FFmpeg)
- Progress, speed and time left; **Cancel** any time; **Open folder** jumps straight to the file
- Interface in **English, 繁體中文 and 简体中文** — switch in the top-right corner (the first launch follows your Windows language)
- Remembers your folder, mode, quality and language
- Works without FFmpeg. Single playlist items only — it never downloads a whole playlist by accident

## Download and use

1. Get `YtDownloader.exe` from the [Releases](../../releases) page.
2. Open it, paste the video link, choose **Video** or **Audio only**, and press the download button.
3. Files are saved to your Desktop by default. Click **Change** to pick another folder.

Windows 10 / 11. If SmartScreen warns about an unknown publisher, that is because the app is not code-signed; you can also [build it yourself](#build-from-source).

### About FFmpeg (optional)

Without FFmpeg the app only picks files where video and sound are already together, which on YouTube usually means up to 720p. If you want more:

1. Download an FFmpeg build for Windows (for example from [ffmpeg.org](https://ffmpeg.org/download.html)).
2. Put `ffmpeg.exe` **next to** `YtDownloader.exe` (or install it so it is on your `PATH`).
3. Restart the app. It will say *FFmpeg found*: higher qualities are merged automatically and the **MP3** option appears.

FFmpeg is not included in this project.

## Build from source

You need Python 3.10 or newer (tick *Add Python to PATH* when installing).

```bash
git clone https://github.com/jyunnnnnn/YouTube_Downloader.git
cd YouTube_Downloader
pip install -r requirements.txt
python scripts/run.py      # run it directly
python scripts/build.py   # or build dist/YtDownloader.exe
```

If downloads suddenly fail, the site probably changed. Update the downloader engine and try again:

```bash
pip install -U yt-dlp
```

(or run `python scripts/build.py` again — it updates it for you).

Project layout:

```
src/ytdownloader/
    app.py        the window and download logic
    i18n.py       all interface texts (English / 繁體中文 / 简体中文)
    assets/       app icon and the rounded font
scripts/
    run.py        run without installing
    build.py      build dist/YtDownloader.exe with PyInstaller
    make_icon.py  draws the app icon
tests/            unit tests (no network needed)
docs/             screenshots
```

Run the tests with `python -m unittest discover -s tests`.

To add a language, add its code to `LANGS` in `src/ytdownloader/i18n.py` and translate every entry in `TEXT` (the tests check that nothing is missing).

## Disclaimer

**Please read this before using the software.**

- This software is intended **only for downloading content that you own or have explicit permission to download**, such as videos you uploaded yourself.
- **You are solely responsible** for how you use it. You must follow the terms of service of the websites you use, copyright law, and all laws that apply to you. Downloading content without permission may be illegal.
- The author and contributors **do not encourage, support or take responsibility for any illegal or unauthorized use**, and are not liable for any claim, damage, loss or legal consequence that comes from using or misusing this software.
- It does not bypass paywalls, DRM or private content, and is not meant to.
- This project is **not affiliated with, endorsed by or sponsored by** YouTube, Google or any other website. Their names and trademarks belong to their owners.
- The software is provided **"as is", without warranty of any kind** (see the [LICENSE](LICENSE)).

## Credits and license

- Code: [MIT License](LICENSE).
- Downloading is powered by [yt-dlp](https://github.com/yt-dlp/yt-dlp) (The Unlicense).
- Interface font "jf open 粉圓" (SIL Open Font License 1.1). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for everything that is bundled.
