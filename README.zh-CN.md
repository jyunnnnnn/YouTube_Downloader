# 视频下载器

[English](README.md) · [繁體中文](README.zh-TW.md) · **简体中文**

一个简单可爱的 Windows 小程序，用来下载**你自己的视频**（或你有权下载的视频），可以保存为 MP4 视频或只保存音频。粘贴网址、选视频或音频、点下载就好。不用登录、没有广告、不追踪。

![截图](docs/screenshot-zh-CN.png)

## 功能

- 🎬 **视频（MP4）** 或 🎵 **只要音频**
- 可选画质：最佳可用、最高 1080p / 720p / 480p / 360p
- 音频可选 M4A（兼容性最好）、原始最佳音质，或 MP3（需要 FFmpeg）
- 显示进度、速度、剩余时间；随时可以**取消**；**打开文件夹**会直接选中下载好的文件
- 界面有 **English、繁體中文、简体中文**，在右上角切换（第一次打开会跟随 Windows 的语言）
- 会记住你的文件夹、模式、画质和语言
- 没有 FFmpeg 也能用；只会下载单个视频，不会不小心把整个播放列表下载下来

## 下载与使用

1. 到 [Releases](../../releases) 页面下载 `YtDownloader.exe`。
2. 打开后粘贴视频网址，选择**视频**或**只要音频**，点下载按钮。
3. 文件默认保存到桌面，点“更改”可以换文件夹。

适用于 Windows 10 / 11。如果 SmartScreen 提示“未知的发布者”，是因为程序没有做数字签名；你也可以[自己打包](#从源码运行与打包)。

### 关于 FFmpeg（可选）

没有 FFmpeg 的时候，程序只会挑选“影像和声音已经在一起”的文件，在 YouTube 上通常最高到 720p。想要更多的话：

1. 下载 Windows 版的 FFmpeg（例如到 [ffmpeg.org](https://ffmpeg.org/download.html)）。
2. 把 `ffmpeg.exe` 放在 `YtDownloader.exe` **旁边**（或者安装好让它在系统 `PATH` 里）。
3. 重新打开程序，界面会显示“已找到 FFmpeg”：高画质会自动合并影像和声音，也会多出 **MP3** 选项。

本项目不包含 FFmpeg。

## 从源码运行与打包

需要 Python 3.10 以上（安装时请勾选 *Add Python to PATH*）。

```bash
git clone https://github.com/jyunnnnnn/YouTube_Downloader.git
cd YouTube_Downloader
pip install -r requirements.txt
python scripts/run.py      # 直接运行
python scripts/build.py   # 或者打包成 dist/YtDownloader.exe
```

如果突然下载失败，通常是网站改版了。更新下载核心再试一次：

```bash
pip install -U yt-dlp
```

（或再运行一次 `python scripts/build.py`，它会自动更新。）

项目结构：

```
src/ytdownloader/
    app.py        窗口和下载逻辑
    i18n.py       所有界面文字（English / 繁體中文 / 简体中文）
    assets/       程序图标和圆体字体
scripts/
    run.py        不用安装直接运行
    build.py      用 PyInstaller 打包 dist/YtDownloader.exe
    make_icon.py  绘制程序图标
tests/            单元测试（不需要网络）
docs/             截图
```

运行测试：`python -m unittest discover -s tests`。

要新增语言：在 `src/ytdownloader/i18n.py` 的 `LANGS` 加上语言代号，再把 `TEXT` 里每一句翻译好就可以了（测试会检查有没有遗漏）。

## 免责声明

**使用前请先阅读。**

- 本软件**只适合用来下载你自己拥有、或已取得明确授权的内容**，例如你自己上传的视频。
- **使用方式由你自行负责。** 你必须遵守所使用网站的服务条款、著作权法，以及你所在地区的所有法律。未经授权下载内容可能违法。
- 作者与贡献者**不鼓励、不支持，也不为任何违法或未经授权的使用负责**；对于使用或误用本软件所产生的任何索赔、损害、损失或法律后果，一概不负责任。
- 本软件不会、也不打算绕过付费墙、DRM 或私人内容的限制。
- 本项目与 YouTube、Google 或任何其他网站**没有任何关系，也未获其认可或赞助**，相关名称与商标属于各自的拥有者。
- 本软件按“现状”提供，**不附带任何形式的担保**（见 [LICENSE](LICENSE)）。

## 致谢与授权

- 代码：[MIT 许可](LICENSE)。
- 下载核心使用 [yt-dlp](https://github.com/yt-dlp/yt-dlp)（The Unlicense）。
- 界面字体“jf open 粉圆”（SIL Open Font License 1.1）。打包进程序的所有第三方内容请见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
