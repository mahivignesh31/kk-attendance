"""Simple identification figures for the Ongole monthly and pre-final papers."""

from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "figures"
NAVY = (30, 58, 95)
GOLD = (198, 154, 74)
GREY = (120, 132, 146)
DARK = (45, 52, 64)
WHITE = (255, 255, 255)
PLASTIC = (226, 236, 244)
GREEN = (52, 122, 78)
ORANGE = (214, 122, 42)
BLUE = (52, 112, 186)
BROWN = (122, 78, 42)
YELLOW = (214, 176, 52)


def canvas():
    image = Image.new("RGB", (480, 300), WHITE)
    return image, ImageDraw.Draw(image)


def save(image, name):
    OUT.mkdir(exist_ok=True)
    image.save(OUT / name, "PNG")


def rj45():
    image, draw = canvas()
    draw.rounded_rectangle((70, 90, 390, 210), radius=18, fill=PLASTIC, outline=NAVY, width=6)
    draw.polygon([(390, 110), (450, 130), (450, 175), (390, 190)], fill=(186, 214, 230), outline=NAVY)
    for index in range(8):
        x = 110 + index * 32
        draw.rectangle((x, 100, x + 18, 128), fill=GOLD, outline=NAVY)
    draw.rounded_rectangle((150, 188, 300, 230), radius=8, fill=NAVY)
    save(image, "rj45.png")


def crimper():
    image, draw = canvas()
    draw.polygon([(150, 40), (250, 40), (270, 110), (130, 110)], fill=NAVY)
    draw.rectangle((168, 55, 232, 95), fill=GOLD, outline=WHITE)
    draw.line((190, 110, 120, 260), fill=NAVY, width=18)
    draw.line((210, 110, 300, 260), fill=NAVY, width=18)
    draw.arc((150, 150, 250, 230), 200, 340, fill=GREY, width=6)
    save(image, "crimper.png")


def lan_tester():
    image, draw = canvas()
    draw.rounded_rectangle((150, 30, 330, 270), radius=22, fill=NAVY)
    for index in range(8):
        y = 48 + index * 24
        draw.ellipse((175, y, 195, y + 16), fill=(80, 220, 120))
        draw.rectangle((210, y, 300, y + 16), fill=WHITE)
    draw.rectangle((210, 248, 270, 268), fill=GOLD)
    save(image, "lan-tester.png")


def cat6():
    image, draw = canvas()
    draw.ellipse((90, 40, 390, 260), fill=NAVY)
    draw.ellipse((120, 70, 360, 230), fill=(70, 98, 140))
    pairs = [((190, 120), ORANGE), ((290, 120), GREEN), ((190, 190), BLUE), ((290, 190), BROWN)]
    for (cx, cy), colour in pairs:
        draw.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), fill=colour, outline=WHITE, width=3)
        draw.arc((cx - 16, cy - 16, cx + 16, cy + 16), 20, 300, fill=WHITE, width=3)
    save(image, "cat6.png")


def punchdown():
    image, draw = canvas()
    draw.rounded_rectangle((190, 30, 290, 150), radius=30, fill=NAVY)
    draw.polygon([(210, 140), (270, 140), (250, 250), (230, 250)], fill=GREY, outline=NAVY)
    draw.rectangle((232, 248, 248, 275), fill=GOLD, outline=NAVY)
    save(image, "punchdown.png")


def ont():
    image, draw = canvas()
    draw.rounded_rectangle((40, 80, 440, 220), radius=16, fill=PLASTIC, outline=NAVY, width=5)
    draw.ellipse((70, 125, 110, 165), fill=BLUE, outline=NAVY, width=3)
    for index in range(4):
        x = 160 + index * 55
        draw.rounded_rectangle((x, 120, x + 40, 170), radius=4, fill=DARK)
    draw.ellipse((400, 130, 425, 155), fill=GOLD, outline=NAVY)
    save(image, "ont.png")


def router():
    image, draw = canvas()
    draw.line((120, 110, 80, 30), fill=NAVY, width=8)
    draw.line((360, 110, 400, 30), fill=NAVY, width=8)
    draw.rounded_rectangle((70, 110, 410, 230), radius=16, fill=PLASTIC, outline=NAVY, width=5)
    draw.rounded_rectangle((100, 145, 145, 190), radius=4, fill=YELLOW, outline=NAVY)
    for index in range(4):
        x = 180 + index * 50
        draw.rounded_rectangle((x, 145, x + 36, 190), radius=4, fill=DARK)
    save(image, "router.png")


def poe():
    image, draw = canvas()
    draw.rounded_rectangle((90, 90, 300, 220), radius=14, fill=NAVY)
    draw.rounded_rectangle((125, 125, 175, 180), radius=6, fill=GOLD)
    draw.rounded_rectangle((205, 125, 255, 180), radius=6, fill=WHITE)
    draw.line((300, 155, 420, 155), fill=DARK, width=8)
    draw.ellipse((410, 140, 445, 175), fill=GREY, outline=NAVY)
    save(image, "poe.png")


def adapter():
    image, draw = canvas()
    draw.rounded_rectangle((150, 70, 300, 230), radius=18, fill=DARK)
    draw.rectangle((185, 40, 205, 75), fill=GREY)
    draw.rectangle((245, 40, 265, 75), fill=GREY)
    draw.line((225, 230, 225, 275), fill=DARK, width=6)
    draw.ellipse((210, 268, 245, 292), fill=GOLD, outline=NAVY)
    save(image, "adapter.png")


def fiber():
    image, draw = canvas()
    draw.line((40, 150, 300, 150), fill=YELLOW, width=10)
    draw.rounded_rectangle((300, 115, 390, 185), radius=8, fill=BLUE, outline=NAVY, width=4)
    draw.rectangle((390, 138, 450, 162), fill=WHITE, outline=NAVY, width=3)
    save(image, "fiber.png")


def sc_connector():
    image, draw = canvas()
    draw.rounded_rectangle((140, 70, 300, 240), radius=12, fill=BLUE, outline=NAVY, width=5)
    draw.rectangle((300, 125, 390, 185), fill=WHITE, outline=NAVY, width=4)
    draw.rectangle((210, 40, 250, 75), fill=NAVY)
    save(image, "sc.png")


def cpu():
    image, draw = canvas()
    draw.rounded_rectangle((160, 25, 340, 275), radius=12, fill=DARK, outline=NAVY, width=4)
    draw.ellipse((220, 55, 280, 115), fill=NAVY, outline=WHITE, width=3)
    draw.rectangle((190, 150, 310, 175), fill=GREY)
    draw.rectangle((190, 190, 310, 215), fill=GREY)
    draw.ellipse((230, 230, 270, 258), fill=(180, 40, 40))
    save(image, "cpu.png")


def monitor():
    image, draw = canvas()
    draw.rounded_rectangle((50, 30, 430, 220), radius=12, fill=NAVY)
    draw.rounded_rectangle((70, 48, 410, 200), radius=6, fill=(214, 230, 242))
    draw.rectangle((220, 220, 260, 260), fill=GREY)
    draw.polygon([(170, 260), (310, 260), (290, 280), (190, 280)], fill=DARK)
    save(image, "monitor.png")


def keyboard():
    image, draw = canvas()
    draw.rounded_rectangle((30, 80, 450, 230), radius=16, fill=PLASTIC, outline=NAVY, width=5)
    for row in range(4):
        for col in range(12):
            x = 48 + col * 33
            y = 98 + row * 30
            draw.rounded_rectangle((x, y, x + 26, y + 22), radius=3, fill=WHITE, outline=NAVY)
    save(image, "keyboard.png")


def mouse():
    image, draw = canvas()
    draw.ellipse((160, 30, 320, 270), fill=PLASTIC, outline=NAVY, width=6)
    draw.line((240, 50, 240, 130), fill=NAVY, width=4)
    draw.rounded_rectangle((220, 70, 260, 110), radius=12, fill=GREY, outline=NAVY)
    save(image, "mouse.png")


def pendrive():
    image, draw = canvas()
    draw.rounded_rectangle((150, 90, 250, 220), radius=10, fill=GREY, outline=NAVY, width=4)
    draw.rectangle((248, 115, 360, 195), fill=BLUE, outline=NAVY, width=4)
    draw.ellipse((300, 140, 330, 170), fill=WHITE)
    save(image, "pendrive.png")


def printer():
    image, draw = canvas()
    draw.rounded_rectangle((70, 90, 410, 230), radius=16, fill=PLASTIC, outline=NAVY, width=5)
    draw.polygon([(150, 90), (330, 90), (300, 40), (180, 40)], fill=WHITE, outline=NAVY)
    draw.rectangle((120, 200, 360, 250), fill=WHITE, outline=NAVY, width=3)
    draw.rectangle((250, 140, 360, 165), fill=DARK)
    save(image, "printer.png")


def ups():
    image, draw = canvas()
    draw.rounded_rectangle((80, 50, 400, 250), radius=14, fill=DARK, outline=NAVY, width=4)
    draw.rectangle((110, 90, 250, 210), fill=NAVY)
    for index in range(4):
        draw.ellipse((280, 80 + index * 40, 350, 108 + index * 40), fill=GREY, outline=WHITE)
    save(image, "ups.png")


def hdmi():
    image, draw = canvas()
    draw.line((30, 150, 250, 150), fill=DARK, width=12)
    draw.polygon([(250, 110), (400, 125), (400, 185), (250, 200)], fill=GOLD, outline=NAVY)
    for index in range(6):
        draw.rectangle((280 + index * 16, 145, 290 + index * 16, 158), fill=DARK)
    save(image, "hdmi.png")


def speakers():
    image, draw = canvas()
    for left in (70, 270):
        draw.rounded_rectangle((left, 40, left + 140, 260), radius=12, fill=DARK, outline=NAVY, width=4)
        draw.ellipse((left + 30, 70, left + 110, 150), fill=GREY, outline=WHITE, width=4)
        draw.ellipse((left + 45, 175, left + 95, 225), fill=NAVY, outline=WHITE, width=3)
    save(image, "speakers.png")


def webcam():
    image, draw = canvas()
    draw.rounded_rectangle((140, 70, 340, 190), radius=40, fill=DARK, outline=NAVY, width=5)
    draw.ellipse((190, 95, 290, 175), fill=(40, 70, 110), outline=WHITE, width=4)
    draw.ellipse((220, 115, 255, 150), fill=(160, 200, 230))
    draw.rectangle((220, 185, 260, 250), fill=GREY)
    draw.polygon([(160, 250), (320, 250), (290, 275), (190, 275)], fill=NAVY)
    save(image, "webcam.png")


def ram():
    image, draw = canvas()
    draw.rectangle((40, 110, 450, 190), fill=GREEN, outline=NAVY, width=4)
    draw.polygon([(300, 190), (330, 210), (360, 190)], fill=WHITE)
    for index in range(18):
        x = 55 + index * 20
        draw.rectangle((x, 168, x + 12, 190), fill=GOLD)
    draw.rectangle((80, 125, 200, 150), fill=DARK)
    save(image, "ram.png")


def hdd():
    image, draw = canvas()
    draw.rounded_rectangle((50, 70, 430, 240), radius=10, fill=GREY, outline=NAVY, width=5)
    draw.ellipse((80, 95, 210, 215), outline=NAVY, width=6)
    draw.ellipse((120, 130, 170, 180), fill=NAVY)
    draw.rectangle((260, 110, 390, 150), fill=WHITE, outline=NAVY)
    draw.rectangle((270, 185, 400, 210), fill=GOLD, outline=NAVY)
    save(image, "hdd.png")


def motherboard():
    image, draw = canvas()
    draw.rounded_rectangle((30, 40, 450, 260), radius=8, fill=GREEN, outline=NAVY, width=4)
    draw.rounded_rectangle((70, 80, 210, 190), radius=6, fill=DARK)
    for index in range(3):
        draw.rectangle((240, 70 + index * 40, 400, 98 + index * 40), fill=NAVY)
    for index in range(5):
        draw.rectangle((40, 70 + index * 32, 58, 94 + index * 32), fill=GOLD)
    save(image, "motherboard.png")


def smps():
    image, draw = canvas()
    draw.rounded_rectangle((70, 60, 420, 250), radius=8, fill=GREY, outline=NAVY, width=5)
    draw.ellipse((110, 95, 230, 215), outline=NAVY, width=6)
    draw.ellipse((145, 130, 195, 180), fill=DARK)
    draw.line((280, 100, 380, 100), fill=YELLOW, width=5)
    draw.line((280, 130, 380, 130), fill=ORANGE, width=5)
    draw.line((280, 160, 380, 160), fill=(40, 40, 40), width=5)
    draw.line((280, 190, 380, 190), fill=(180, 40, 40), width=5)
    save(image, "smps.png")


def main():
    for draw in (
        rj45, crimper, lan_tester, cat6, punchdown, ont, router, poe, adapter,
        fiber, sc_connector, cpu, monitor, keyboard, mouse, pendrive, printer,
        ups, hdmi, speakers, webcam, ram, hdd, motherboard, smps,
    ):
        draw()
    print(f"Wrote figures to {OUT}")


if __name__ == "__main__":
    main()
