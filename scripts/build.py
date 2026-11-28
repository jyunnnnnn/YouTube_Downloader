"""打包成 exe：python scripts/build.py

會先安裝／更新 yt-dlp 和 PyInstaller，成品是 dist/YtDownloader.exe。
需要 Python 3.10 以上（安裝時勾選 Add Python to PATH）。網站改版後下載失敗，重新執行一次就會更新 yt-dlp。
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
ASSETS = SRC / "ytdownloader" / "assets"
WORK = Path(tempfile.gettempdir()) / "YtDownloader_build"


def run(cmd):
    print("\n>", " ".join(map(str, cmd)))
    subprocess.check_call(cmd, cwd=ROOT)


def main():
    run([sys.executable, "-m", "pip", "install", "--upgrade", "-r", "requirements.txt"])
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed",
         "--name", "YtDownloader", "--icon", str(ASSETS / "app.ico"),
         "--distpath", str(ROOT / "dist"), "--workpath", str(WORK), "--specpath", str(WORK),
         "--paths", str(SRC), "--collect-all", "yt_dlp",
         "--add-data", f"{ASSETS};ytdownloader/assets",
         str(ROOT / "scripts" / "run.py")])
    exe = ROOT / "dist" / "YtDownloader.exe"
    if not exe.exists():
        raise RuntimeError("Build finished but dist/YtDownloader.exe was not found.")
    print("\nDone:", exe)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("\nBuild failed:", exc)
        input("Press Enter to exit…")
        raise
    else:
        input("\nPress Enter to exit…")
