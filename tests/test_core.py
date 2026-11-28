"""基本測試：python -m unittest discover -s tests （不需要網路）"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import yt_dlp  # noqa: E402

from ytdownloader import app, i18n  # noqa: E402


def fake_formats():
    def f(i, ext, h, v, a):
        return dict(format_id=i, ext=ext, height=h, width=(h or 0) * 16 // 9 or None, vcodec=v, acodec=a,
                    tbr=h or 100, abr=128 if a != "none" else None, protocol="https", url="x")
    # 順序是從差到好（跟 yt-dlp 實際拿到的一樣）
    return [f("140", "m4a", None, "none", "mp4a"), f("251", "webm", None, "none", "opus"),
            f("18", "mp4", 360, "avc1", "mp4a"), f("136", "mp4", 720, "avc1", "none"),
            f("22", "mp4", 720, "avc1", "mp4a"), f("137", "mp4", 1080, "avc1", "none"),
            f("248", "webm", 1080, "vp9", "none")]


def pick(fmt):
    sel = yt_dlp.YoutubeDL({"quiet": True}).build_format_selector(fmt)
    out = list(sel({"formats": fake_formats(), "incomplete_formats": False}))[0]
    return [x["format_id"] for x in (out.get("requested_formats") or [out])]


class FormatSelection(unittest.TestCase):
    def test_without_ffmpeg_picks_single_file_with_sound(self):
        self.assertEqual(pick(app.video_options(None, None)["format"]), ["22"])
        self.assertEqual(pick(app.video_options(360, None)["format"]), ["18"])

    def test_with_ffmpeg_merges_best_video_and_audio(self):
        self.assertEqual(pick(app.video_options(None, "x")["format"]), ["137", "140"])
        # 720p 以內：「影像＋聲音分開」或「已經合在一起的 720p」都是對的，只要不超過 720p、有聲音
        self.assertIn(pick(app.video_options(720, "x")["format"]), (["136", "140"], ["22"]))

    def test_audio_prefers_m4a(self):
        self.assertEqual(pick(app.audio_options("a_m4a", None)["format"]), ["140"])
        self.assertEqual(pick(app.audio_options("a_best", None)["format"]), pick("bestaudio/best"))

    def test_mp3_uses_postprocessor(self):
        self.assertEqual(app.audio_options("a_mp3", "x")["postprocessors"][0]["preferredcodec"], "mp3")


class Translations(unittest.TestCase):
    def test_every_text_has_every_language(self):
        for key, per_lang in i18n.TEXT.items():
            for lang in i18n.LANGS:
                self.assertTrue(per_lang.get(lang), f"{key} is missing {lang}")

    def test_error_patterns_point_to_real_keys(self):
        for _, key in i18n.ERROR_PATTERNS:
            self.assertIn(key, i18n.TEXT)

    def test_friendly_error(self):
        self.assertEqual(i18n.friendly_error("en", "ERROR: [youtube] x: Private video. Sign in"), i18n.tr("en", "e_private"))
        self.assertEqual(i18n.friendly_error("zh-TW", "ERROR: Unsupported URL: https://a.b"), i18n.tr("zh-TW", "e_url"))
        self.assertEqual(i18n.friendly_error("en", "ERROR: [generic] something odd"), "something odd")

    def test_language_fonts(self):
        self.assertEqual(app.font_for("zh-CN"), app.CN_FONT)


if __name__ == "__main__":
    unittest.main()
