"""影片下載器：貼上網址，選「影片 MP4」或「只要音訊」，按下載。支援 English / 繁體中文 / 简体中文。

預設不需要 FFmpeg；如果 ffmpeg.exe 放在這支程式旁邊（或已經裝在系統 PATH 裡），就會多出：
最高畫質（影音分離再合併）、MP3 轉檔。
介面：奶油底、橘色重點、粉圓體、沒有 Windows 標題列。
"""
import ctypes
import json
import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import filedialog, ttk

import yt_dlp
from PIL import Image, ImageTk
from yt_dlp.utils import DownloadCancelled

from .i18n import LANGS, detect_language, friendly_error, tr

FROZEN = getattr(sys, "frozen", False)
ASSETS = Path(__file__).resolve().parent / "assets"           # 圖示、字型（打包後會被解壓縮到暫存資料夾，路徑一樣用得到）
# 打包後的 exe：設定檔、ffmpeg.exe 都跟 exe 放一起；從原始碼執行：設定檔放在使用者資料夾、ffmpeg 找專案根目錄
APP_DIR = Path(sys.executable).parent if FROZEN else Path(__file__).resolve().parents[2]
CONFIG = APP_DIR / "downloader_config.json" if FROZEN else Path(os.environ.get("APPDATA", Path.home())) / "Ytdownloader" / "config.json"

VIDEO_QUALITIES = {"q_best": None, "q_1080": 1080, "q_720": 720, "q_480": 480, "q_360": 360}     # 文字 key → 最高畫質
AUDIO_FORMATS = ["a_m4a", "a_best", "a_mp3"]

# 顏色
C_BG, C_CARD, C_LINE = "#fbf6f0", "#ffffff", "#eadfd4"
C_TEXT, C_MUTED, C_ACCENT = "#3a2a25", "#9a8a80", "#e8763a"
C_SOFT, C_SOFT_HOVER, C_FIELD = "#f6eee6", "#ffe2cc", "#fffaf5"
CUTE_FONT = None                                             # 粉圓體載入成功才有值
CN_FONT = "Microsoft YaHei UI"


def load_cute_font(root):
    """粉圓體放在 fonts 資料夾裡，只給這個程式用，不會裝到系統；載入失敗就用微軟正黑體。"""
    global CUTE_FONT
    path = ASSETS / "fonts" / "jf-openhuninn-2.1.ttf"
    try:
        if path.exists() and ctypes.windll.gdi32.AddFontResourceExW(str(path), 0x10, 0):    # FR_PRIVATE
            CUTE_FONT = next((f for f in tkfont.families(root) if "粉圓" in f and not f.startswith("@")), None)
    except Exception:
        pass


def font_for(lang):
    """简体中文用微軟雅黑（粉圓體是繁體字型，簡體字會缺字）；其他用粉圓體。"""
    if lang == "zh-CN":
        return CN_FONT
    return CUTE_FONT or "Microsoft JhengHei UI"


def no_focus_ring(st):
    """按鈕、下拉選單點過以後不要出現虛線框：把版面裡的 focus 那一層拿掉（裡面的東西保留）。"""
    def strip(layout):
        out = []
        for name, opts in layout or []:
            kids = strip(opts.get("children"))
            if name.endswith(".focus"):
                for kn, ko in kids:
                    if "side" in opts and "side" not in ko:
                        ko = dict(ko, side=opts["side"])
                    out.append((kn, ko))
            else:
                o = dict(opts)
                if kids:
                    o["children"] = kids
                out.append((name, o))
        return out
    for style in ("TButton", "TCombobox"):
        try:
            st.layout(style, strip(st.layout(style)))
        except tk.TclError:
            pass


def desktop_path():
    home = Path.home()
    for p in (home / "Desktop", home / "OneDrive" / "Desktop", home / "OneDrive - Personal" / "Desktop"):
        if p.exists():
            return p
    p = home / "Desktop"
    p.mkdir(parents=True, exist_ok=True)
    return p


def find_ffmpeg():
    """回傳 ffmpeg 所在的資料夾（程式旁邊優先，其次系統 PATH）；找不到就是 None。"""
    local = APP_DIR / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    if local.exists():
        return str(APP_DIR)
    found = shutil.which("ffmpeg")
    return str(Path(found).parent) if found else None


def video_options(max_h, ffmpeg):
    """影片的 yt-dlp 設定。沒有 FFmpeg 時只選「影像＋聲音已經在同一個檔」的串流，不用合併。"""
    h = f"[height<={max_h}]" if max_h else ""
    if ffmpeg:
        return {"format": f"bv*{h}[ext=mp4]+ba[ext=m4a]/bv*{h}+ba/b{h}/b", "merge_output_format": "mp4"}
    return {"format": f"b[ext=mp4]{h}/b{h}/b"}


def audio_options(choice, ffmpeg):
    if choice == "a_mp3":
        return {"format": "bestaudio/best",
                "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}]}
    if choice == "a_best":
        return {"format": "bestaudio/best"}
    return {"format": "bestaudio[ext=m4a]/bestaudio/best"}


def fmt_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1024


class Chrome:
    """自己畫的視窗外框：沒有 Windows 的標題列。右邊「－」縮到工作列、「✕」關掉，按住標題那一排拖著走。"""

    def __init__(self, top, bar, on_close, font):
        self.top, self.minimized, self.saved = top, False, None
        top.configure(highlightthickness=1, highlightbackground=C_LINE, highlightcolor=C_LINE)
        bs = dict(bg=bar["bg"], font=(font, 11, "bold"), cursor="hand2", padx=7, pady=0)
        x = tk.Label(bar, text="✕", fg="#c0533d", **bs)
        m = tk.Label(bar, text="－", fg=C_MUTED, **bs)
        for b, cmd, hover in ((x, on_close, "#fde3dc"), (m, self.minimize, "#f3e9df")):
            b.pack(side="right")
            b.bind("<Button-1>", lambda e, c=cmd: c())
            b.bind("<Enter>", lambda e, b=b, h=hover: b.config(bg=h))
            b.bind("<Leave>", lambda e, b=b: b.config(bg=bar["bg"]))
        self.buttons = (x, m)
        for wdg in [bar] + [c for c in bar.winfo_children() if c not in (x, m)]:
            wdg.bind("<ButtonPress-1>", self.move_start)
            wdg.bind("<B1-Motion>", self.move_drag)
        top.bind("<Map>", self.on_map, add="+")
        self.borderless()

    def show_in_taskbar(self):
        """沒有標題列的視窗預設不會出現在工作列：把「工具視窗」樣式拿掉、加上「應用程式視窗」，一打開就會在工作列上。"""
        try:
            u = ctypes.windll.user32
            hwnd = u.GetParent(self.top.winfo_id()) or self.top.winfo_id()
            ex = u.GetWindowLongW(hwnd, -20)
            u.SetWindowLongW(hwnd, -20, (ex & ~0x80) | 0x40000)         # 去掉 WS_EX_TOOLWINDOW、加上 WS_EX_APPWINDOW
        except Exception:
            pass

    def ensure_taskbar(self):
        """視窗剛顯示出來時樣式有時會被 Tk 蓋回去：檢查一次，不對就重設並重新顯示一次，讓工作列出現圖示。"""
        try:
            u = ctypes.windll.user32
            hwnd = u.GetParent(self.top.winfo_id()) or self.top.winfo_id()
            if not u.GetWindowLongW(hwnd, -20) & 0x40000 or u.GetWindowLongW(hwnd, -20) & 0x80:
                self.top.withdraw()
                self.show_in_taskbar()
                self.top.deiconify()
        except Exception:
            pass

    def borderless(self):
        try:
            if not self.top.overrideredirect():
                vis = self.top.state() != "withdrawn"
                self.top.withdraw()
                self.top.overrideredirect(True)
                self.top.update_idletasks()
                self.show_in_taskbar()
                if self.saved:
                    self.top.geometry(self.saved)
                if vis:
                    self.top.deiconify()
                    self.top.after(60, self.ensure_taskbar)
        except tk.TclError:
            pass

    def minimize(self):
        """縮到工作列：暫時變回一般視窗才縮得下去；從工作列叫回來時再變回沒有標題列。"""
        t = self.top
        self.saved = f"{t.winfo_width()}x{t.winfo_height()}+{t.winfo_x()}+{t.winfo_y()}"
        self.minimized = True
        t.withdraw()
        t.overrideredirect(False)
        t.update_idletasks()
        t.iconify()

    def on_map(self, e):
        if self.minimized and e.widget is self.top:
            self.minimized = False
            self.top.after(30, self.borderless)

    def move_start(self, e):
        self.grab = (e.x_root - self.top.winfo_x(), e.y_root - self.top.winfo_y())

    def move_drag(self, e):
        dx, dy = getattr(self, "grab", (0, 0))
        self.top.geometry(f"+{e.x_root - dx}+{e.y_root - dy}")


def note(parent, title, text, kind="info", lang="en"):
    """自己畫的小對話框（不用 Windows 的 messagebox）。kind：info 橘色、warn 淡黃、error 紅色。"""
    color = {"info": C_ACCENT, "warn": "#d9a02b", "error": "#e0533d"}.get(kind, C_ACCENT)
    font = font_for(lang)
    top = tk.Toplevel(parent)
    top.configure(bg=C_BG)
    top.transient(parent)
    top.overrideredirect(True)
    top.attributes("-topmost", True)
    top.configure(highlightthickness=1, highlightbackground=color, highlightcolor=color)
    tk.Label(top, text=title, bg=C_BG, fg=color, font=(font, 12, "bold")).pack(anchor="w", padx=18, pady=(14, 4))
    tk.Label(top, text=text, bg=C_BG, fg=C_TEXT, font=(font, 10), justify="left", wraplength=380).pack(anchor="w", padx=18)
    b = ttk.Button(top, text=tr(lang, "ok"), style="MiniAccent.TButton", width=8, command=top.destroy)
    b.pack(pady=14, ipady=3)
    top.update_idletasks()
    w, h = max(300, top.winfo_reqwidth()), top.winfo_reqheight()
    x = parent.winfo_x() + (parent.winfo_width() - w) // 2
    y = parent.winfo_y() + (parent.winfo_height() - h) // 2
    top.geometry(f"{w}x{h}+{max(0, x)}+{max(0, y)}")
    top.bind("<Return>", lambda e: top.destroy())
    top.bind("<Escape>", lambda e: top.destroy())
    top.deiconify()
    top.lift()
    top.attributes("-topmost", True)                   # 重新設一次，才會浮在視窗上面（不然有時候會被主視窗蓋住）
    top.focus_force()
    b.focus_set()
    return top


class App:
    def __init__(self, root):
        self.root = root
        load_cute_font(root)
        root.configure(bg=C_BG)
        try:                                                        # 視窗、工作列的圖示（不設的話會是 Tk 預設的藍色羽毛）
            root.iconbitmap(default=str(ASSETS / "app.ico"))
        except tk.TclError:
            pass
        root.geometry("560x540")
        root.resizable(False, False)
        self.cfg = self.load_config()
        self.lang = self.cfg.get("lang") if self.cfg.get("lang") in LANGS else detect_language()
        self.ffmpeg = find_ffmpeg()
        self.busy = False
        self.cancel = False
        self.last_file = None
        self.status_key = "st_ready"
        self.output_dir = Path(self.cfg.get("folder") or desktop_path())
        if not self.output_dir.exists():
            self.output_dir = desktop_path()
        self.texts = []            # (元件, 文字 key)：切換語言時一起換
        self.fonts = []            # (元件, 字級, 粗體)：切換語言時一起換字型
        self.setup_style()

        head = tk.Frame(root, bg=C_BG)
        head.pack(fill="x", padx=14, pady=(10, 0))
        try:
            self.icon_img = ImageTk.PhotoImage(Image.open(ASSETS / "icon.png").resize((30, 30), Image.LANCZOS))
            tk.Label(head, image=self.icon_img, bg=C_BG).pack(side="left", padx=(0, 6))
        except Exception:
            pass
        self.title_lbl = self.label(head, "app_title", 14, True, fg=C_ACCENT, bg=C_BG)
        self.title_lbl.pack(side="left")
        self.chrome = Chrome(root, head, self.on_close, font_for(self.lang))

        sub = tk.Frame(root, bg=C_BG)
        sub.pack(fill="x", padx=16)
        self.label(sub, "subtitle", 9, False, fg=C_MUTED, bg=C_BG).pack(side="left")
        self.lang_btns = {}
        for code in reversed(list(LANGS)):                          # 右上角：語言切換
            b = tk.Label(sub, text=LANGS[code], padx=8, pady=1, cursor="hand2")
            b.pack(side="right", padx=(3, 0))
            b.bind("<Button-1>", lambda e, c=code: self.set_lang(c))
            self.lang_btns[code] = b
            self.fonts.append((b, 8, False))

        card = tk.Frame(root, bg=C_CARD, highlightthickness=1, highlightbackground=C_LINE)
        card.pack(fill="x", padx=14, pady=(10, 6))
        self.label(card, "url", 10, True, bg=C_CARD).pack(anchor="w", padx=14, pady=(12, 2))
        row = tk.Frame(card, bg=C_CARD)
        row.pack(fill="x", padx=14, pady=(0, 10))
        self.url_var = tk.StringVar()
        self.url_entry = tk.Entry(row, textvariable=self.url_var, bg=C_FIELD, fg=C_TEXT, relief="flat",
                                  highlightthickness=1, highlightbackground=C_LINE, highlightcolor=C_ACCENT,
                                  insertbackground=C_TEXT)
        self.fonts.append((self.url_entry, 10, False))
        self.url_entry.pack(side="left", fill="x", expand=True, ipady=5)
        self.paste_btn = ttk.Button(row, style="Mini.TButton", width=6, command=self.paste)
        self.texts.append((self.paste_btn, "paste"))
        self.paste_btn.pack(side="left", padx=(6, 0))
        self.url_entry.focus_set()

        self.label(card, "what", 10, True, bg=C_CARD).pack(anchor="w", padx=14, pady=(2, 4))
        seg = tk.Frame(card, bg=C_CARD)
        seg.pack(anchor="w", padx=14)
        self.mode = self.cfg.get("mode", "video")
        self.mode_btns = {}
        for val, key in (("video", "mode_video"), ("audio", "mode_audio")):
            b = tk.Label(seg, padx=16, pady=5, cursor="hand2")
            b.pack(side="left", padx=(0, 6))
            b.bind("<Button-1>", lambda e, v=val: self.set_mode(v))
            self.mode_btns[val] = b
            self.texts.append((b, key))
            self.fonts.append((b, 10, False))

        opt = tk.Frame(card, bg=C_CARD)
        opt.pack(fill="x", padx=14, pady=(10, 2))
        self.opt_label = self.label(opt, "quality", 10, True, bg=C_CARD)
        self.opt_label.pack(side="left")
        self.opt_var = tk.StringVar()
        self.opt_box = ttk.Combobox(opt, textvariable=self.opt_var, state="readonly", width=26)
        self.opt_box.pack(side="left", padx=(8, 0))
        self.opt_box.bind("<<ComboboxSelected>>", lambda e: self.remember_option())
        self.ff_label = tk.Label(card, bg=C_CARD, fg=C_MUTED, anchor="w", justify="left", wraplength=500)
        self.fonts.append((self.ff_label, 8, False))
        self.ff_label.pack(fill="x", padx=14, pady=(4, 12))

        folder = tk.Frame(root, bg=C_BG)
        folder.pack(fill="x", padx=16, pady=(4, 0))
        self.label(folder, "folder", 9, False, fg=C_MUTED, bg=C_BG).pack(side="left")
        self.folder_label = tk.Label(folder, text=self.short_path(), anchor="w", bg=C_BG, fg=C_TEXT)
        self.fonts.append((self.folder_label, 9, False))
        self.folder_label.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.change_btn = ttk.Button(folder, style="Mini.TButton", width=6, command=self.choose_folder)
        self.texts.append((self.change_btn, "change"))
        self.change_btn.pack(side="right")

        self.progress = ttk.Progressbar(root, length=520, mode="determinate", style="Cute.Horizontal.TProgressbar")
        self.progress.pack(padx=16, pady=(14, 4))
        self.status_lbl = tk.Label(root, bg=C_BG, fg=C_TEXT)
        self.fonts.append((self.status_lbl, 9, False))
        self.status_lbl.pack()

        btns = tk.Frame(root, bg=C_BG)
        btns.pack(pady=(14, 6))
        self.download_btn = ttk.Button(btns, style="MiniAccent.TButton", width=16, command=self.start_download)
        self.download_btn.pack(side="left", padx=4, ipady=6)
        self.cancel_btn = ttk.Button(btns, style="Mini.TButton", width=7, command=self.cancel_download)
        self.cancel_btn.pack(side="left", padx=4, ipady=6)
        self.cancel_btn.state(["disabled"])
        self.open_btn = ttk.Button(btns, style="Mini.TButton", width=11, command=self.open_folder)
        self.open_btn.pack(side="left", padx=4, ipady=6)
        self.texts += [(self.cancel_btn, "cancel"), (self.open_btn, "open_folder")]

        root.bind("<Return>", lambda _e: self.start_download())
        root.bind_class("TButton", "<ButtonRelease-1>", self.settle, add="+")
        root.bind_class("TCombobox", "<<ComboboxSelected>>", self.settle, add="+")
        self.apply_language()

    # ---------- 文字、字型 ----------
    def label(self, parent, key, size, bold, fg=C_TEXT, bg=C_BG):
        lbl = tk.Label(parent, fg=fg, bg=bg)
        self.texts.append((lbl, key))
        self.fonts.append((lbl, size, bold))
        return lbl

    def t(self, key):
        return tr(self.lang, key)

    def apply_language(self):
        """換語言：所有文字、字型、下拉選單內容一起更新。"""
        fam = font_for(self.lang)
        self.root.title(self.t("app_title"))
        for w, key in self.texts:
            w.config(text=self.t(key))
        for w, size, bold in self.fonts:
            w.config(font=(fam, size, "bold") if bold else (fam, size))
        for code, b in self.lang_btns.items():
            on = code == self.lang
            b.config(bg=C_ACCENT if on else C_SOFT, fg="#ffffff" if on else C_MUTED)
        for b in self.chrome.buttons:
            b.config(font=(fam, 11, "bold"))
        st = ttk.Style(self.root)
        st.configure("Mini.TButton", font=(fam, 10))
        st.configure("MiniAccent.TButton", font=(fam, 11, "bold"))
        st.configure("TCombobox", font=(fam, 10))
        self.root.option_add("*TCombobox*Listbox.font", (fam, 10))
        self.refresh_options()
        self.show_status(self.status_key)

    def set_lang(self, code):
        if code == self.lang:
            return
        self.lang = code
        self.cfg["lang"] = code
        self.apply_language()
        self.save_config()

    def show_status(self, key, extra=""):
        self.status_key = key
        self.status_lbl.config(text=self.t(key) + extra)

    def setup_style(self):
        st = ttk.Style(self.root)
        try:
            st.theme_use("clam")
        except tk.TclError:
            pass
        st.configure("Mini.TButton", padding=(8, 3), background=C_SOFT, foreground=C_TEXT, borderwidth=0)
        st.map("Mini.TButton", background=[("active", C_SOFT_HOVER), ("disabled", "#f3eee9")],
               foreground=[("disabled", "#c9bcb1")])
        st.configure("MiniAccent.TButton", padding=(8, 3), background=C_ACCENT, foreground="#ffffff", borderwidth=0)
        st.map("MiniAccent.TButton", background=[("active", "#f08c55"), ("disabled", "#f2cdb8")])
        st.configure("TCombobox", fieldbackground=C_FIELD, background=C_SOFT, foreground=C_TEXT, arrowcolor=C_ACCENT,
                     bordercolor=C_LINE, lightcolor=C_LINE, darkcolor=C_LINE, padding=4)
        st.map("TCombobox", fieldbackground=[("readonly", C_FIELD), ("disabled", "#f7f3ef")],
               foreground=[("readonly", C_TEXT)], selectbackground=[("readonly", C_FIELD)],
               selectforeground=[("readonly", C_TEXT)])
        st.configure("Cute.Horizontal.TProgressbar", troughcolor=C_LINE, background=C_ACCENT, bordercolor=C_BG,
                     lightcolor=C_ACCENT, darkcolor=C_ACCENT, thickness=12)
        for opt, val in (("background", C_FIELD), ("foreground", C_TEXT), ("selectBackground", "#ffd9bf"),
                         ("selectForeground", C_TEXT)):
            self.root.option_add(f"*TCombobox*Listbox.{opt}", val)
        no_focus_ring(st)

    def settle(self, e):
        """用完的按鈕、下拉選單把焦點和反白收掉，不要留下「剛剛點過」的樣子。"""
        w = e.widget
        try:
            if isinstance(w, ttk.Combobox):
                w.selection_clear()
            if w.focus_get() is w:
                w.winfo_toplevel().focus_set()
        except tk.TclError:
            pass

    # ---------- 設定 ----------
    def load_config(self):
        try:
            return json.loads(CONFIG.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def save_config(self):
        self.cfg.update(mode=self.mode, folder=str(self.output_dir), lang=self.lang)
        try:
            CONFIG.parent.mkdir(parents=True, exist_ok=True)
            CONFIG.write_text(json.dumps(self.cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass

    def remember_option(self):
        key = "video_quality" if self.mode == "video" else "audio_format"
        self.cfg[key] = self.opt_keys[self.opt_box.current()] if 0 <= self.opt_box.current() < len(self.opt_keys) else None

    # ---------- 介面 ----------
    def short_path(self):
        s = str(self.output_dir)
        return s if len(s) <= 46 else s[:20] + "…" + s[-24:]

    def set_mode(self, mode):
        if self.busy:
            return
        self.mode = mode
        self.refresh_options()

    def refresh_options(self):
        if self.mode == "video":
            keys = list(VIDEO_QUALITIES)
            saved = self.cfg.get("video_quality")
            self.opt_label.config(text=self.t("quality"))
            self.ff_label.config(text=self.t("hint_video_ff" if self.ffmpeg else "hint_video"))
            self.download_btn.config(text=self.t("btn_video"))
        else:
            keys = [k for k in AUDIO_FORMATS if self.ffmpeg or k != "a_mp3"]
            saved = self.cfg.get("audio_format")
            self.opt_label.config(text=self.t("format"))
            self.ff_label.config(text=self.t("hint_audio_ff" if self.ffmpeg else "hint_audio"))
            self.download_btn.config(text=self.t("btn_audio"))
        self.opt_keys = keys
        self.opt_box.config(values=[self.t(k) for k in keys])
        self.opt_box.current(keys.index(saved) if saved in keys else 0)
        for val, b in self.mode_btns.items():                       # 選到的是橘色膠囊，沒選的是淡淡的
            on = val == self.mode
            b.config(bg=C_ACCENT if on else C_SOFT, fg="#ffffff" if on else C_TEXT)

    def paste(self):
        try:
            self.url_var.set(self.root.clipboard_get().strip())
        except tk.TclError:
            pass

    def choose_folder(self):
        sel = filedialog.askdirectory(initialdir=str(self.output_dir))
        if sel:
            self.output_dir = Path(sel)
            self.folder_label.config(text=self.short_path())
            self.save_config()

    def open_folder(self):
        try:
            if self.last_file and Path(self.last_file).exists():
                subprocess.Popen(["explorer", "/select,", str(Path(self.last_file))])
            else:
                os.startfile(str(self.output_dir))
        except Exception:
            pass

    def set_progress(self, pct):
        self.root.after(0, lambda: self.progress.configure(value=pct))

    def post_status(self, key, extra=""):
        self.root.after(0, lambda: self.show_status(key, extra))

    def set_busy(self, busy):
        self.busy = busy
        self.download_btn.state(["disabled"] if busy else ["!disabled"])
        self.cancel_btn.state(["!disabled"] if busy else ["disabled"])
        self.opt_box.config(state="disabled" if busy else "readonly")

    def on_close(self):
        self.save_config()
        self.cancel = True
        self.root.destroy()

    # ---------- 下載 ----------
    def progress_hook(self, d):
        if self.cancel:
            raise DownloadCancelled("cancelled")
        st = d.get("status")
        if st == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            done = d.get("downloaded_bytes", 0)
            speed, eta = d.get("speed"), d.get("eta")
            extra = ""
            if speed:
                extra += f"　{fmt_size(speed)}/s"
            if eta is not None:
                extra += f"　{self.t('st_left')} {int(eta) // 60}:{int(eta) % 60:02d}"
            if total:
                pct = max(0, min(100, done * 100 / total))
                self.set_progress(pct)
                self.post_status("st_down", f"… {pct:.1f}%（{fmt_size(done)} / {fmt_size(total)}）{extra}")
            else:
                self.post_status("st_down", f"… {fmt_size(done)}{extra}")
        elif st == "finished":
            self.set_progress(100)
            self.post_status("st_process")

    def start_download(self):
        if self.busy:
            return
        url = self.url_var.get().strip()
        if not url:
            note(self.root, self.t("need_url_t"), self.t("need_url"), "warn", self.lang)
            return
        if not url.startswith(("https://", "http://")):
            note(self.root, self.t("bad_url_t"), self.t("bad_url"), "warn", self.lang)
            return
        self.cancel = False
        self.last_file = None
        self.remember_option()
        self.save_config()
        self.set_busy(True)
        self.progress.configure(value=0)
        self.show_status("st_prepare")
        choice = self.opt_keys[self.opt_box.current()]
        threading.Thread(target=self.worker, args=(url, self.mode, choice), daemon=True).start()

    def cancel_download(self):
        self.cancel = True
        self.show_status("st_cancelling")

    def worker(self, url, mode, choice):
        opts = {
            "outtmpl": str(self.output_dir / "%(title).180B [%(id)s].%(ext)s"),
            "noplaylist": True,
            "progress_hooks": [self.progress_hook],
            "quiet": True,
            "no_warnings": True,
            "windowsfilenames": True,
            "overwrites": False,
        }
        if self.ffmpeg:
            opts["ffmpeg_location"] = self.ffmpeg
        opts.update(video_options(VIDEO_QUALITIES.get(choice), self.ffmpeg) if mode == "video"
                    else audio_options(choice, self.ffmpeg))
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
            rd = (info or {}).get("requested_downloads") or []
            self.last_file = rd[0].get("filepath") if rd else None
            self.set_progress(100)
            self.post_status("st_done")
            name = Path(self.last_file).name if self.last_file else ""
            self.root.after(0, lambda: note(self.root, self.t("done_t"), f"{self.t('done_body')}\n{self.output_dir}\n\n{name}",
                                            "info", self.lang))
        except DownloadCancelled:
            self.set_progress(0)
            self.post_status("st_cancelled")
        except Exception as exc:
            if self.cancel:
                self.set_progress(0)
                self.post_status("st_cancelled")
            else:
                msg = str(exc)
                self.post_status("st_failed")
                self.root.after(0, lambda m=msg: note(self.root, self.t("fail_t"), friendly_error(self.lang, m),
                                                      "error", self.lang))
        finally:
            self.root.after(0, lambda: self.set_busy(False))


def main():
    try:                                                            # 讓工作列把它當成獨立的程式（圖示、分組才正確）
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Ytdownloader.VideoDownloader")
    except Exception:
        pass
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
