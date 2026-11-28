# 影片下載器

[English](README.md) · **繁體中文** · [简体中文](README.zh-CN.md)

一個簡單可愛的 Windows 小程式，用來下載**你自己的影片**（或你有權下載的影片），可以存成 MP4 影片或只存音訊。貼上網址、選影片或音訊、按下載就好。不用登入、沒有廣告、不追蹤。

![截圖](docs/screenshot-zh-TW.png)

## 功能

- 🎬 **影片（MP4）** 或 🎵 **只要音訊**
- 可選畫質：最佳可用、最高 1080p / 720p / 480p / 360p
- 音訊可選 M4A（相容性最好）、原始最佳音質，或 MP3（需要 FFmpeg）
- 顯示進度、速度、剩餘時間；隨時可以**取消**；**開啟資料夾**會直接選中下載好的檔案
- 介面有 **English、繁體中文、简体中文**，在右上角切換（第一次開啟會跟著 Windows 的語言）
- 會記住你的資料夾、模式、畫質和語言
- 沒有 FFmpeg 也能用；只會下載單一影片，不會不小心把整個播放清單抓下來

## 下載與使用

1. 到 [Releases](../../releases) 頁面下載 `YtDownloader.exe`。
2. 開啟後貼上影片網址，選擇**影片**或**只要音訊**，按下載按鈕。
3. 檔案預設存到桌面，按「更改」可以換資料夾。

適用 Windows 10 / 11。如果 SmartScreen 跳出「未知的發行者」，是因為程式沒有做數位簽章；你也可以[自己打包](#從原始碼執行與打包)。

### 關於 FFmpeg（選用）

沒有 FFmpeg 的時候，程式只會挑「影像和聲音已經在一起」的檔案，在 YouTube 上通常最高到 720p。想要更多的話：

1. 下載 Windows 版的 FFmpeg（例如到 [ffmpeg.org](https://ffmpeg.org/download.html)）。
2. 把 `ffmpeg.exe` 放在 `YtDownloader.exe` **旁邊**（或是安裝好讓它在系統 `PATH` 裡）。
3. 重新開啟程式，畫面會顯示「已找到 FFmpeg」：高畫質會自動合併影像和聲音，也會多出 **MP3** 選項。

本專案不包含 FFmpeg。

## 從原始碼執行與打包

需要 Python 3.10 以上（安裝時請勾選 *Add Python to PATH*）。

```bash
git clone https://github.com/jyunnnnnn/YouTube_Downloader.git
cd YouTube_Downloader
pip install -r requirements.txt
python scripts/run.py      # 直接執行
python scripts/build.py   # 或是打包成 dist/YtDownloader.exe
```

如果突然下載失敗，通常是網站改版了。更新下載核心再試一次：

```bash
pip install -U yt-dlp
```

（或再執行一次 `python scripts/build.py`，它會自動更新。）

專案結構：

```
src/ytdownloader/
    app.py        視窗和下載邏輯
    i18n.py       所有介面文字（English / 繁體中文 / 简体中文）
    assets/       程式圖示和圓體字型
scripts/
    run.py        不用安裝直接執行
    build.py      用 PyInstaller 打包 dist/YtDownloader.exe
    make_icon.py  畫程式圖示
tests/            單元測試（不需要網路）
docs/             截圖
```

執行測試：`python -m unittest discover -s tests`。

要新增語言：在 `src/ytdownloader/i18n.py` 的 `LANGS` 加上語言代號，再把 `TEXT` 裡每一句翻譯好就可以了（測試會檢查有沒有漏掉）。

## 免責聲明

**使用前請先閱讀。**

- 本軟體**只適合用來下載你自己擁有、或已取得明確授權的內容**，例如你自己上傳的影片。
- **使用方式由你自行負責。** 你必須遵守所使用網站的服務條款、著作權法，以及你所在地區的所有法律。未經授權下載內容可能違法。
- 作者與貢獻者**不鼓勵、不支持，也不為任何違法或未經授權的使用負責**；對於使用或誤用本軟體所產生的任何求償、損害、損失或法律後果，一概不負責任。
- 本軟體不會、也不打算繞過付費牆、DRM 或私人內容的限制。
- 本專案與 YouTube、Google 或任何其他網站**沒有任何關係，也未獲其認可或贊助**，相關名稱與商標屬於各自的擁有者。
- 本軟體依「現況」提供，**不附帶任何形式的保證**（見 [LICENSE](LICENSE)）。

## 致謝與授權

- 程式碼：[MIT 授權](LICENSE)。
- 下載核心使用 [yt-dlp](https://github.com/yt-dlp/yt-dlp)（The Unlicense）。
- 介面字體「jf open 粉圓」（SIL Open Font License 1.1）。打包進程式的所有第三方內容請見 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
