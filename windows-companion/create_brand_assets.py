"""Generate the shared PSP BT Gamepad Windows logo assets."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "assets"
OUT.mkdir(parents=True, exist_ok=True)
SIZE = 512
image = Image.new("RGBA", (SIZE, SIZE), (5, 13, 30, 255))
pixels = image.load()
for y in range(SIZE):
    for x in range(SIZE):
        glow = max(0.0, 1.0 - (((x - 130) ** 2 + (y - 100) ** 2) ** 0.5) / 600)
        pixels[x, y] = (5, int(13 + 13 * glow), int(30 + 42 * glow), 255)

draw = ImageDraw.Draw(image)
draw.rounded_rectangle((18, 18, 494, 494), radius=112, outline=(27, 207, 242, 255), width=12)
draw.arc((60, 42, 460, 450), 190, 350, fill=(29, 213, 244, 255), width=18)
draw.arc((48, 72, 470, 474), 12, 172, fill=(143, 75, 255, 255), width=18)
# Wireless signal
draw.arc((178, 72, 334, 218), 220, 320, fill=(30, 218, 245, 255), width=18)
draw.arc((204, 100, 308, 202), 220, 320, fill=(30, 218, 245, 255), width=16)
draw.ellipse((248, 174, 264, 190), fill=(30, 218, 245, 255))
# Controller shell
draw.rounded_rectangle((76, 208, 436, 354), radius=68, fill=(231, 243, 255, 255))
draw.rounded_rectangle((92, 224, 420, 338), radius=54, fill=(244, 249, 255, 255))
# D-pad
navy = (12, 35, 65, 255)
draw.rounded_rectangle((139, 250, 171, 322), radius=8, fill=navy)
draw.rounded_rectangle((119, 270, 191, 302), radius=8, fill=navy)
# Face buttons
for cx, cy, color in [(342, 254, (30, 213, 244, 255)), (382, 286, (141, 83, 255, 255)),
                      (342, 318, (30, 213, 244, 255)), (302, 286, (141, 83, 255, 255))]:
    draw.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=color)
# Center touch/connection indicator
draw.rounded_rectangle((218, 263, 286, 299), radius=12, fill=(12, 35, 65, 255))
draw.ellipse((245, 273, 259, 287), fill=(30, 213, 244, 255))
image.save(OUT / "psp_bt_gamepad.png")
image.save(OUT / "psp_bt_gamepad.ico", format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
print("Generated PSP BT Gamepad PNG and ICO assets.")
