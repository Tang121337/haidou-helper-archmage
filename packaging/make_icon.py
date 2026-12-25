"""生成「海斗小助手大法师版」自定义图标：深紫秘术圆形徽章 + 双弧循环光环 + 沙漏/星芒意象。
输出 packaging/lolhex.ico（多尺寸）与 lolhex/ui/icon.png（256px，给 Qt 用）。"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent


def _star4(cx: float, cy: float, r_out: float, r_in: float):
    pts = []
    for i in range(8):
        ang = -math.pi / 2 + i * math.pi / 4
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def render(size: int = 1024) -> Image.Image:
    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    c = s / 2

    # 紫色秘术外发光
    glow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    r_outer = s * 0.46
    gd.ellipse([c - r_outer, c - r_outer, c + r_outer, c + r_outer], fill=(154, 98, 255, 165))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(s * 0.032)))

    d = ImageDraw.Draw(img)
    # 深紫底盘 + 紫金描边
    r_ring = s * 0.445
    r_bg = s * 0.405
    r_inner = s * 0.355
    d.ellipse([c - r_ring, c - r_ring, c + r_ring, c + r_ring], fill=(166, 114, 255, 255))
    d.ellipse([c - r_bg, c - r_bg, c + r_bg, c + r_bg], fill=(22, 16, 40, 255))
    d.ellipse(
        [c - r_inner, c - r_inner, c + r_inner, c + r_inner],
        outline=(84, 214, 255, 230),
        width=max(2, s // 58),
    )

    # 双弧互刷循环环（大法师冷却循环意象）
    arc_r = s * 0.305
    arc_box = [c - arc_r, c - arc_r, c + arc_r, c + arc_r]
    arc_w = max(3, s // 34)
    d.arc(arc_box, start=205, end=335, fill=(246, 202, 92, 255), width=arc_w)
    d.arc(arc_box, start=25, end=155, fill=(104, 224, 255, 255), width=arc_w)

    # 中央金色沙漏（技能急速意象）
    hw, hh = s * 0.145, s * 0.185
    bar_h = s * 0.026
    d.rounded_rectangle([c - hw, c - hh - bar_h, c + hw, c - hh], radius=s * 0.012, fill=(246, 202, 92, 255))
    d.rounded_rectangle([c - hw, c + hh, c + hw, c + hh + bar_h], radius=s * 0.012, fill=(246, 202, 92, 255))
    # 上下沙漏轮廓
    d.polygon([(c - hw * 0.82, c - hh), (c + hw * 0.82, c - hh), (c, c)], fill=(140, 96, 245, 235), outline=(246, 202, 92, 255))
    d.polygon([(c, c), (c - hw * 0.82, c + hh), (c + hw * 0.82, c + hh)], fill=(66, 198, 248, 235), outline=(246, 202, 92, 255))
    # 中心亮金星芒
    d.polygon(_star4(c, c, s * 0.095, s * 0.032), fill=(255, 242, 184, 255))
    return img


def main():
    big = render(1024)
    sizes = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256]
    ico = ROOT / "packaging" / "lolhex.ico"
    big.save(ico, sizes=[(n, n) for n in sizes])
    png = ROOT / "lolhex" / "ui" / "icon.png"
    big.resize((256, 256), Image.LANCZOS).save(png)
    print("written", ico, png)


if __name__ == "__main__":
    main()
