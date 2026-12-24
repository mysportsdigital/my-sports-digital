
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

# Türkçe karakter destekli yazı tipi
font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
bold_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

title_font = ImageFont.truetype(bold_path, 34)
subtitle_font = ImageFont.truetype(bold_path, 22)
number_font = ImageFont.truetype(bold_path, 34)
text_font = ImageFont.truetype(font_path, 20)

# Şeffaf haber tasarımı
overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)

# Üst marka alanı
draw.rounded_rectangle(
    (28, 25, 692, 115),
    radius=22,
    fill=(255, 255, 255, 225)
)

draw.text(
    (360, 47),
    data.get("kanal", "MY SPORTS DIGITAL"),
    font=title_font,
    fill=(12, 42, 75),
    anchor="mm"
)

draw.text(
    (360, 88),
    data.get("slogan", "SPORUN GÜNDEMİ"),
    font=subtitle_font,
    fill=(0, 150, 190),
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

# Beş haber aynı anda ekranda
card_top = 135
card_height = 202
gap = 10

for i, item in enumerate(news):
    y = card_top + i * (card_height + gap)

    draw.rounded_rectangle(
        (28, y, 692, y + card_height),
        radius=20,
        fill=(255, 255, 255, 230),
        outline=(0, 185, 215, 255),
        width=3
    )

    draw.rounded_rectangle(
        (42, y + 17, 100, y + 75),
        radius=14,
        fill=(0, 155, 195, 255)
    )

    draw.text(
        (71, y + 46),
        str(i + 1),
        font=number_font,
        fill=(255, 255, 255),
        anchor="mm"
    )

    text = item.get("metin", "")
    font = text_font
    lines = wrap_text(text, font, 550)

    while len(lines) > 5 and font.size > 15:
        font = ImageFont.truetype(font_path, font.size - 1)
        lines = wrap_text(text, font, 550)

    line_height = font.size + 8
    total_height = len(lines) * line_height
    start_y = y + (card_height - total_height) // 2

    for line in lines:
        draw.text(
            (118, start_y),
            line,
            font=font,
            fill=(15, 38, 65)
        )
        start_y += line_height

# Alt marka alanı
draw.rounded_rectangle(
    (28, 1175, 692, 1250),
    radius=20,
    fill=(255, 255, 255, 225)
)

draw.text(
    (360, 1212),
    data.get("alt_metin", "SPORUN HER ANINDA"),
    font=subtitle_font,
    fill=(12, 42, 75),
    anchor="mm"
)

overlay.save("overlay.png")

# Arka planın ilk karesini alarak tamamen sabit görüntü oluştur
subprocess.run([
    "ffmpeg", "-y",
    "-i", "background.mp4",
    "-frames:v", "1",
    "background.jpg"
], check=True)

# 10 saniyelik dikey video oluştur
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

print("MY Sports Digital videosu başarıyla oluşturuldu: output.mp4")
