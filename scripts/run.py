"""不用安裝就能執行：python scripts/run.py （也是 PyInstaller 打包的入口）"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ytdownloader.app import main  # noqa: E402

if __name__ == "__main__":
    main()
