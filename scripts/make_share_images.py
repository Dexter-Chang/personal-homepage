"""從 public/profile.jpg 產生網站用的圖片（只在換照片或改預覽圖時手動執行）。

輸出：
    public/avatar.jpg     400×400 方形頭像（首頁用）
    public/og-image.png   1200×630 分享預覽圖（104、LinkedIn、LINE 分享時顯示）

需要 Pillow 與 Windows 內建的 Noto Sans TC 字型（C:/Windows/Fonts/NotoSansTC-VF.ttf）。

用法：
    .venv/Scripts/python.exe scripts/make_share_images.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
FONT_PATH = Path("C:/Windows/Fonts/NotoSansTC-VF.ttf")

BG = "#F4F6F8"
CARD = "#FFFFFF"
INK = "#22272E"
SOFT = "#4B5563"
ACC = "#B4372A"
CHIP = "#FDECE8"
CHIP_INK = "#8F2A20"
# 照片中臉部所在的正方形範圍（原圖 1024×1536）
FACE_BOX = (0, 130, 1024, 1154)


def font(size: int, weight: str) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT_PATH), size)
    f.set_variation_by_name(weight)
    return f


def circle(photo: Image.Image, size: int) -> Image.Image:
    face = ImageOps.fit(photo, (size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    face.putalpha(mask.resize((size, size), Image.Resampling.LANCZOS))
    return face


def main() -> None:
    photo = Image.open(PUBLIC / "profile.jpg").convert("RGB").crop(FACE_BOX)
    photo.resize((400, 400), Image.Resampling.LANCZOS).save(
        PUBLIC / "avatar.jpg", quality=85, optimize=True, progressive=True
    )

    img = Image.new("RGB", (1200, 630), BG)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((48, 48, 1152, 582), radius=40, fill=CARD)

    ring, size = 12, 300
    cx, cy = 260, 315
    draw.ellipse((cx - size // 2 - ring, cy - size // 2 - ring, cx + size // 2 + ring, cy + size // 2 + ring), fill=CHIP)
    img.paste(circle(photo, size), (cx - size // 2, cy - size // 2), circle(photo, size))

    x = 480
    chip_font = font(30, "Medium")
    chip_text = "AI 應用與自動化工程師"
    tw = draw.textlength(chip_text, font=chip_font)
    draw.rounded_rectangle((x, 160, x + tw + 48, 216), radius=28, fill=CHIP)
    draw.text((x + 24, 188), chip_text, font=chip_font, fill=CHIP_INK, anchor="lm")

    draw.text((x, 300), "嗨，我是 Dexter", font=font(76, "Black"), fill=INK, anchor="ls")
    draw.text((x, 372), "把 AI 和自動化，", font=font(36, "Regular"), fill=SOFT, anchor="ls")
    draw.text((x, 424), "變成每天真的用得上的工具。", font=font(36, "Regular"), fill=SOFT, anchor="ls")
    draw.rectangle((x, 470, x + 64, 476), fill=ACC)
    draw.text((x, 520), "dexter.whotiger.com", font=font(30, "Bold"), fill=ACC, anchor="ls")

    img.save(PUBLIC / "og-image.png", optimize=True)
    print("已產生 public/avatar.jpg、public/og-image.png")


if __name__ == "__main__":
    main()
