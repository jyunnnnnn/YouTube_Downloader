"""畫程式圖示：橘色圓角底、白色圓角卡片、橘紅漸層的下載箭頭。執行後產生 src/ytdownloader/assets/icon.png 和 app.ico。"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent.parent
S = 1024                      # 先用大圖畫，再縮小，邊緣才平滑


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgradient(size, top, bottom):
    w, h = size
    g = Image.new("RGB", size)
    px = ImageDraw.Draw(g)
    for y in range(h):
        px.line((0, y, w, y), fill=lerp(top, bottom, y / max(1, h - 1)))
    return g


def rounded_mask(size, box, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius=radius, fill=255)
    return m


def main():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # 橘色底（上亮下深）
    bg = vgradient((S, S), (255, 184, 84), (236, 120, 52)).convert("RGBA")
    img.paste(bg, (0, 0), rounded_mask((S, S), (0, 0, S - 1, S - 1), 230))

    # 白色卡片：下緣一圈奶油色，像有厚度；底下有柔和陰影
    card_box = (150, 140, S - 150, S - 190)
    shadow = Image.new("L", (S, S), 0)
    ImageDraw.Draw(shadow).rounded_rectangle((card_box[0], card_box[1] + 60, card_box[2], card_box[3] + 60), radius=150, fill=120)
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    img.paste(Image.new("RGBA", (S, S), (150, 70, 20, 255)), (0, 0), ImageChops.multiply(shadow, rounded_mask((S, S), (0, 0, S - 1, S - 1), 230)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((card_box[0], card_box[1] + 34, card_box[2], card_box[3] + 34), radius=150, fill=(238, 226, 212, 255))
    d.rounded_rectangle(card_box, radius=150, fill=(255, 255, 255, 255))

    # 下載箭頭：三條橫桿＋箭身＋箭頭，整體套橘紅漸層
    cx = S // 2
    mark = Image.new("L", (S, S), 0)
    m = ImageDraw.Draw(mark)
    bar_w, bar_h, gap = 190, 52, 28
    y = 215
    for _ in range(2):                                     # 上面兩條橫桿
        m.rounded_rectangle((cx - bar_w // 2, y, cx + bar_w // 2, y + bar_h), radius=14, fill=255)
        y += bar_h + gap
    m.rounded_rectangle((cx - bar_w // 2, y, cx + bar_w // 2, y + 120), radius=14, fill=255)   # 箭身
    ytip = 700
    m.polygon([(cx - 290, y + 120 + 18), (cx + 290, y + 120 + 18), (cx, ytip + 40)], fill=255)  # 箭頭
    m.rounded_rectangle((0, 0, 0, 0), radius=1, fill=0)
    mark = mark.filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(1.2))
    grad = vgradient((S, S), (255, 160, 70), (226, 64, 40)).convert("RGBA")
    img.paste(grad, (0, 0), mark)

    out = HERE / "src" / "ytdownloader" / "assets"
    out.mkdir(exist_ok=True)
    img.resize((256, 256), Image.LANCZOS).save(out / "icon.png")
    img.save(out / "app.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("ok")


if __name__ == "__main__":
    main()
