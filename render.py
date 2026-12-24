
import json
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 720, 1280
DURATION = 10

with open("haberler.json", "r", encoding="utf-8") as f:
    data = json.load(f)

news = data.get("haberler", [])

if len(news) != 5:
    raise ValueError("Tam olarak 5 haber gerekli.")

if not os.path.exists("background.mp4"):
    raise FileNotFoundError("background.mp4 bulunamadı.")

# Modern Lato yazı tipi
regular_path = "/usr/share/fonts/truetype/lato/Lato-Regular.ttf"
bold_path = "/usr/share/fonts/truetype/lato/Lato-Bold.ttf"

if not os.path.exists(regular_path):
    raise FileNotFoundError("Lato fontu bulunamadı.")

title_font = ImageFont.truetype(bold_path, 35)
number_font = ImageFont.truetype(bold_path, 22)

overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)

# Üst başlık
draw.rounded_rectangle(
    (35, 22, 685, 100),
    radius=22,
    fill=(255, 255, 255, 190),
    outline=(0, 190, 215, 180),
    width=2
)

draw.text(
    (360, 61),
    "SPORUN GÜNDEMİ",
    font=title_font,
    fill=(12, 42, 75),
    anchor="mm"
)

def wrap_text(text, font, max_width):
    words = text.split()
    lines = []
    current = ""

    for word in words:
        test = (current + " " + word).strip()

        if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines

# Beş haber kartı
card_top = 115
card_height = 218
gap = 10

for i, item in enumerate(news):
    y = card_top + i * (card_height + gap)

    # Daha şeffaf beyaz kart
    draw.rounded_rectangle(
        (28, y, 692, y + card_height),
        radius=22,
        fill=(255, 255, 255, 145),
        outline=(0, 190, 215, 180),
        width=2
    )

    # Küçük haber numarası
    draw.rounded_rectangle(
        (43, y + 18, 84, y + 59),
        radius=11,
        fill=(0, 155, 195, 235)
    )

    draw.text(
        (63, y + 38),
        str(i + 1),
        font=number_font,
        fill=(255, 255, 255),
        anchor="mm"
    )

    text = item.get("metin", "").strip()

    if not text:
        raise ValueError(f"{i + 1}. haber metni boş.")

    # Metin uzunluğuna göre otomatik font ayarı
    font_size = 23
    max_width = 565
    max_height = card_height - 36

    while font_size >= 15:
        font = ImageFont.truetype(regular_path, font_size)
        lines = wrap_text(text, font, max_width)
        line_height = font_size + 8

        if len(lines) * line_height <= max_height:
            break

        font_size -= 1

    if font_size < 15:
        raise ValueError(
            f"{i + 1}. haber kartına sığmayacak kadar uzun."
        )

    total_height = len(lines) * line_height
    start_y = y + (card_height - total_height) // 2

    for line in lines:
        draw.text(
            (105, start_y),
            line,
            font=font,
            fill=(15, 38, 65)
        )
        start_y += line_height

overlay.save("overlay.png")

# Arka planın ilk karesini kullan
subprocess.run([
    "ffmpeg", "-y",
    "-i", "background.mp4",
    "-frames:v", "1",
    "background.jpg"
], check=True)

# 10 saniyelik dikey video
subprocess.run([
    "ffmpeg", "-y",
    "-loop", "1",
    "-framerate", "24",
    "-i", "background.jpg",
    "-i", "overlay.png",
    "-filter_complex",
    "[0:v]scale=720:1280:force_original_aspect_ratio=increase,"
    "crop=720:1280[bg];"
    "[bg][1:v]overlay=0:0,format=yuv420p[v]",
    "-map", "[v]",
    "-t", str(DURATION),
    "-an",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-movflags", "+faststart",
    "output.mp4"
], check=True)

print("MY Sports Digital videosu başarıyla oluşturuldu.")
