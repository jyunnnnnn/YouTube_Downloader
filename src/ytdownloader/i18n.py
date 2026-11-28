"""介面文字：English / 繁體中文 / 简体中文。新增語言只要在 LANGS 加一個代號，再補 TEXT 裡每一句。"""
import ctypes

LANGS = {"zh-TW": "繁中", "zh-CN": "简中", "en": "EN"}      # 代號 → 切換鈕上的字

TEXT = {
    "app_title": {"zh-TW": "影片下載器", "zh-CN": "视频下载器", "en": "Video Downloader"},
    "subtitle": {"zh-TW": "請只下載你自己有權下載的影片", "zh-CN": "请只下载你自己有权下载的视频",
                 "en": "Only download videos you have the right to download"},
    "url": {"zh-TW": "影片網址", "zh-CN": "视频网址", "en": "Video URL"},
    "paste": {"zh-TW": "貼上", "zh-CN": "粘贴", "en": "Paste"},
    "what": {"zh-TW": "要下載什麼", "zh-CN": "要下载什么", "en": "Download"},
    "mode_video": {"zh-TW": "影片（MP4）", "zh-CN": "视频（MP4）", "en": "Video (MP4)"},
    "mode_audio": {"zh-TW": "只要音訊", "zh-CN": "只要音频", "en": "Audio only"},
    "quality": {"zh-TW": "畫質", "zh-CN": "画质", "en": "Quality"},
    "format": {"zh-TW": "格式", "zh-CN": "格式", "en": "Format"},
    "q_best": {"zh-TW": "最佳可用", "zh-CN": "最佳可用", "en": "Best available"},
    "q_1080": {"zh-TW": "最高 1080p", "zh-CN": "最高 1080p", "en": "Up to 1080p"},
    "q_720": {"zh-TW": "最高 720p", "zh-CN": "最高 720p", "en": "Up to 720p"},
    "q_480": {"zh-TW": "最高 480p", "zh-CN": "最高 480p", "en": "Up to 480p"},
    "q_360": {"zh-TW": "最高 360p", "zh-CN": "最高 360p", "en": "Up to 360p"},
    "a_m4a": {"zh-TW": "M4A（相容性好）", "zh-CN": "M4A（兼容性好）", "en": "M4A (most compatible)"},
    "a_best": {"zh-TW": "原始最佳音質", "zh-CN": "原始最佳音质", "en": "Original best quality"},
    "a_mp3": {"zh-TW": "MP3（需要 FFmpeg）", "zh-CN": "MP3（需要 FFmpeg）", "en": "MP3 (needs FFmpeg)"},
    "hint_video": {"zh-TW": "畫質依影片提供的格式而定；想要更高畫質請看說明文件裡的 FFmpeg。",
                   "zh-CN": "画质取决于视频提供的格式；想要更高画质请看说明文档里的 FFmpeg。",
                   "en": "Quality depends on what the video offers. For higher quality, see FFmpeg in the README."},
    "hint_video_ff": {"zh-TW": "已找到 FFmpeg：可以下載更高畫質，會自動合併影像和聲音。",
                      "zh-CN": "已找到 FFmpeg：可以下载更高画质，会自动合并影像和声音。",
                      "en": "FFmpeg found: higher qualities are available, video and audio are merged automatically."},
    "hint_audio": {"zh-TW": "保留原始音質，不轉檔。想要 MP3 請看說明文件裡的 FFmpeg。",
                   "zh-CN": "保留原始音质，不转码。想要 MP3 请看说明文档里的 FFmpeg。",
                   "en": "Original audio is kept as is. For MP3, see FFmpeg in the README."},
    "hint_audio_ff": {"zh-TW": "已找到 FFmpeg：可以轉成 MP3。", "zh-CN": "已找到 FFmpeg：可以转成 MP3。",
                      "en": "FFmpeg found: you can convert to MP3."},
    "folder": {"zh-TW": "儲存位置", "zh-CN": "保存位置", "en": "Save to"},
    "change": {"zh-TW": "更改", "zh-CN": "更改", "en": "Change"},
    "btn_video": {"zh-TW": "開始下載影片", "zh-CN": "开始下载视频", "en": "Download video"},
    "btn_audio": {"zh-TW": "開始下載音訊", "zh-CN": "开始下载音频", "en": "Download audio"},
    "cancel": {"zh-TW": "取消", "zh-CN": "取消", "en": "Cancel"},
    "open_folder": {"zh-TW": "開啟資料夾", "zh-CN": "打开文件夹", "en": "Open folder"},
    "st_ready": {"zh-TW": "就緒，貼上網址就可以開始囉", "zh-CN": "就绪，粘贴网址就可以开始啦",
                 "en": "Ready — paste a URL to begin"},
    "st_prepare": {"zh-TW": "正在準備下載…", "zh-CN": "正在准备下载…", "en": "Getting ready…"},
    "st_down": {"zh-TW": "下載中", "zh-CN": "下载中", "en": "Downloading"},
    "st_left": {"zh-TW": "剩", "zh-CN": "剩", "en": "left"},
    "st_process": {"zh-TW": "下載完成，正在處理檔案…", "zh-CN": "下载完成，正在处理文件…", "en": "Finishing up…"},
    "st_done": {"zh-TW": "下載完成！", "zh-CN": "下载完成！", "en": "Done!"},
    "st_cancelling": {"zh-TW": "正在取消…", "zh-CN": "正在取消…", "en": "Cancelling…"},
    "st_cancelled": {"zh-TW": "已取消", "zh-CN": "已取消", "en": "Cancelled"},
    "st_failed": {"zh-TW": "下載失敗", "zh-CN": "下载失败", "en": "Download failed"},
    "need_url_t": {"zh-TW": "先貼上網址喔", "zh-CN": "先粘贴网址哦", "en": "Paste a URL first"},
    "need_url": {"zh-TW": "請先貼上影片網址～", "zh-CN": "请先粘贴视频网址～", "en": "Please paste a video URL."},
    "bad_url_t": {"zh-TW": "網址怪怪的", "zh-CN": "网址怪怪的", "en": "That URL looks wrong"},
    "bad_url": {"zh-TW": "請輸入完整的網址（要有 https://）。", "zh-CN": "请输入完整的网址（要有 https://）。",
                "en": "Please enter the full URL (starting with https://)."},
    "done_t": {"zh-TW": "下載好囉", "zh-CN": "下载好啦", "en": "All done"},
    "done_body": {"zh-TW": "已經存到：", "zh-CN": "已经保存到：", "en": "Saved to:"},
    "fail_t": {"zh-TW": "下載失敗", "zh-CN": "下载失败", "en": "Download failed"},
    "ok": {"zh-TW": "好的", "zh-CN": "好的", "en": "OK"},
    # 常見錯誤的白話說明（找不到對應的就顯示原始訊息）
    "e_private": {"zh-TW": "這支影片是私人的，需要登入才能下載。", "zh-CN": "这个视频是私人的，需要登录才能下载。",
                  "en": "This video is private and needs a sign-in."},
    "e_unavail": {"zh-TW": "找不到這支影片，可能已經被刪除或網址不對。", "zh-CN": "找不到这个视频，可能已被删除或网址不对。",
                  "en": "This video can't be found. It may have been removed, or the URL is wrong."},
    "e_signin": {"zh-TW": "這支影片需要登入或年齡驗證，目前沒辦法下載。", "zh-CN": "这个视频需要登录或年龄验证，目前无法下载。",
                 "en": "This video needs a sign-in or age check and can't be downloaded."},
    "e_net": {"zh-TW": "連不上網路，請檢查網路連線後再試一次。", "zh-CN": "连不上网络，请检查网络连接后再试一次。",
              "en": "Can't reach the network. Check your connection and try again."},
    "e_url": {"zh-TW": "這個網址不支援，請確認是影片網址。", "zh-CN": "这个网址不支持，请确认是视频网址。",
              "en": "This URL isn't supported. Make sure it's a video link."},
    "e_forbidden": {"zh-TW": "伺服器拒絕了下載（403），請稍後再試，或更新程式。", "zh-CN": "服务器拒绝了下载（403），请稍后再试，或更新程序。",
                    "en": "The server refused the download (403). Try again later, or update the app."},
    "e_ffmpeg": {"zh-TW": "這個選項需要 FFmpeg，請看說明文件。", "zh-CN": "这个选项需要 FFmpeg，请看说明文档。",
                 "en": "This option needs FFmpeg. See the README."},
}

ERROR_PATTERNS = [            # (比對的小寫關鍵字, 對應的文字 key)
    (("private video",), "e_private"),
    (("video unavailable", "has been removed", "no longer available", "does not exist", "not available"), "e_unavail"),
    (("sign in", "confirm you", "age-restricted", "not a bot"), "e_signin"),
    (("getaddrinfo", "unable to download webpage", "timed out", "network is unreachable", "connection"), "e_net"),
    (("unsupported url", "is not a valid url"), "e_url"),
    (("http error 403", "forbidden"), "e_forbidden"),
    (("ffmpeg", "ffprobe"), "e_ffmpeg"),
]


def detect_language():
    """第一次開啟時，依 Windows 的顯示語言挑一個。"""
    try:
        lid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
    except Exception:
        return "en"
    if lid & 0x3FF == 0x04:                       # 中文
        return "zh-CN" if lid in (0x0804, 0x1004) else "zh-TW"
    return "en"


def tr(lang, key):
    return TEXT[key].get(lang) or TEXT[key]["en"]


def friendly_error(lang, message):
    low = message.lower()
    for words, key in ERROR_PATTERNS:
        if any(w in low for w in words):
            return tr(lang, key)
    # 沒有對應的：去掉「ERROR: [youtube] xxx:」這種前綴，只留重點
    msg = message.strip().splitlines()[-1] if message.strip() else message
    for p in ("ERROR:",):
        if msg.startswith(p):
            msg = msg[len(p):].strip()
    if msg.startswith("[") and "]" in msg:
        msg = msg.split("]", 1)[1].strip()
    return msg[:300]
