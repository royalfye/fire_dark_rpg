# tools/generate_assets.py
from PIL import Image, ImageDraw
import os
import random

# Paleta Dark Fire expandida
PALETTE = {
    "near_black": (12, 12, 14),
    "black": (16, 16, 18),
    "charcoal": (32, 32, 36),
    "gray": (58, 58, 62),
    "steel": (96, 96, 104),
    "highlight": (160, 160, 170),

    "deep_red": (110, 20, 20),
    "dark_red": (140, 26, 26),
    "red": (200, 36, 36),
    "orange": (240, 110, 30),
    "amber": (255, 168, 48),
    "yellow": (250, 215, 80),

    "deep_blue": (30, 45, 120),
    "water_blue": (60, 90, 210),

    "white": (235, 235, 240)
}

ASSET_DIR = "../assets/images/"
SPRITES_DIR = os.path.join(ASSET_DIR, "sprites")
TILES_DIR = os.path.join(ASSET_DIR, "tiles")
ICONS_DIR = os.path.join(ASSET_DIR, "ui")
os.makedirs(SPRITES_DIR, exist_ok=True)
os.makedirs(TILES_DIR, exist_ok=True)
os.makedirs(ICONS_DIR, exist_ok=True)

# Utilitários de “pixel-art”
def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def outline(img, src_color=None, out_color=(0, 0, 0), thickness=1):
    base = img.copy()
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for dx in range(-thickness, thickness + 1):
        for dy in range(-thickness, thickness + 1):
            if dx == 0 and dy == 0: 
                continue
            shifted = base.copy()
            out.alpha_composite(shifted, (dx, dy))
    # Compor outline escuro e em seguida o sprite
    mask = out.split()[-1]
    canvas = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, img.width, img.height], fill=(0,0,0,0))
    # Pintar o contorno como uma camada sólida usando a máscara
    solid = Image.new("RGBA", img.size, (*out_color, 255))
    canvas = Image.composite(solid, canvas, mask)
    canvas.alpha_composite(img)
    return canvas

def add_noise_tile(img, low=0, high=18, density=0.35):
    # Ruído sutil para evitar flatness
    rnd = random.Random(1337)
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if rnd.random() < density:
                r, g, b = px[x, y]
                d = rnd.randint(low, high)
                sign = 1 if rnd.random() < 0.5 else -1
                r = max(0, min(255, r + sign * d))
                g = max(0, min(255, g + sign * d))
                b = max(0, min(255, b + sign * d))
                px[x, y] = (r, g, b)

def vignette_tile(img, strength=0.25):
    # Vinheta escura nas bordas do tile
    px = img.load()
    cx, cy = img.width / 2, img.height / 2
    maxd = (cx**2 + cy**2) ** 0.5
    for y in range(img.height):
        for x in range(img.width):
            dist = ((x - cx)**2 + (y - cy)**2) ** 0.5
            t = dist / maxd
            factor = 1 - strength * (t**1.2)
            r, g, b = px[x, y]
            px[x, y] = (int(r * factor), int(g * factor), int(b * factor))

# Tiles detalhados
def generate_tile_floor(filename):
    img = Image.new("RGB", (32, 32), PALETTE["charcoal"])
    d = ImageDraw.Draw(img)
    # Textura tipo concreto queimado
    for y in range(0, 32, 4):
        d.line([(0, y), (31, y)], fill=PALETTE["black"], width=1)
    add_noise_tile(img, 0, 20, 0.5)
    vignette_tile(img, 0.18)
    img.save(os.path.join(TILES_DIR, filename))

def generate_tile_burned(filename):
    img = Image.new("RGB", (32, 32), PALETTE["deep_red"])
    d = ImageDraw.Draw(img)
    # Fissuras escuras
    cracks = [
        [(2, 6), (10, 10), (20, 12), (29, 8)],
        [(4, 24), (12, 20), (18, 22), (28, 26)],
        [(8, 2), (14, 6), (16, 12)]
    ]
    for path in cracks:
        d.line(path, fill=PALETTE["black"], width=1)
    add_noise_tile(img, 0, 22, 0.55)
    vignette_tile(img, 0.22)
    img.save(os.path.join(TILES_DIR, filename))

def generate_tile_metal(filename):
    img = Image.new("RGB", (32, 32), PALETTE["steel"])
    d = ImageDraw.Draw(img)
    # Chapas com rebitagem
    d.line([(0, 10), (31, 10)], fill=PALETTE["gray"], width=1)
    d.line([(0, 22), (31, 22)], fill=PALETTE["gray"], width=1)
    for x in [4, 16, 28]:
        for y in [10, 22]:
            d.ellipse([x-1, y-1, x+1, y+1], fill=PALETTE["near_black"])
    add_noise_tile(img, 0, 18, 0.4)
    vignette_tile(img, 0.14)
    img.save(os.path.join(TILES_DIR, filename))

# Ícones
def generate_fire_icon(filename):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(16, 3), (26, 18), (6, 18)], fill=PALETTE["red"])
    d.polygon([(16, 6), (22, 16), (10, 16)], fill=PALETTE["orange"])
    d.polygon([(16, 9), (20, 14), (12, 14)], fill=PALETTE["yellow"])
    img = outline(img, out_color=PALETTE["near_black"], thickness=1)
    img.save(os.path.join(ICONS_DIR, filename))

def generate_water_icon(filename):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([8, 4, 24, 28], fill=PALETTE["water_blue"])
    d.ellipse([12, 10, 20, 22], fill=PALETTE["white"])
    img = outline(img, out_color=PALETTE["near_black"], thickness=1)
    img.save(os.path.join(ICONS_DIR, filename))

# Sprites detalhados
def draw_firefighter_base(frame, ox=0, oy=0, variant=0, facing="down"):
    """Desenha o bombeiro com mais detalhes e sombreamento."""
    d = ImageDraw.Draw(frame)
    # Corpo (jaqueta)
    d.rectangle([ox+9, oy+9, ox+23, oy+25], fill=PALETTE["dark_red"])
    # Sombras laterais
    d.rectangle([ox+9, oy+9, ox+11, oy+25], fill=PALETTE["deep_red"])
    d.rectangle([ox+21, oy+9, ox+23, oy+25], fill=PALETTE["deep_red"])
    # Faixas reflexivas
    d.rectangle([ox+10, oy+15, ox+22, oy+16], fill=PALETTE["yellow"])
    d.rectangle([ox+10, oy+19, ox+22, oy+20], fill=PALETTE["amber"])

    # Capacete
    d.rectangle([ox+10, oy+3, ox+22, oy+11], fill=PALETTE["red"])
    # Viseira
    d.rectangle([ox+12, oy+7, ox+20, oy+9], fill=PALETTE["white"])
    # Destaque capacete
    d.rectangle([ox+11, oy+4, ox+13, oy+5], fill=PALETTE["yellow"])

    # Cilindro de ar (costas)
    if facing in ("up", "left", "right"):  # visível em quase todas
        d.rectangle([ox+12, oy+11, ox+20, oy+22], fill=PALETTE["charcoal"])

    # Mãos e pés com leve variação de frame
    off = variant - 1  # -1, 0, +1
    # Mãos
    d.rectangle([ox+9, oy+13+off, ox+11, oy+15+off], fill=PALETTE["near_black"])
    d.rectangle([ox+21, oy+13-off, ox+23, oy+15-off], fill=PALETTE["near_black"])
    # Pés
    d.rectangle([ox+14-off, oy+25, ox+18-off, oy+28], fill=PALETTE["near_black"])

def generate_firefighter_sheet(filename):
    cols, rows = 3, 4
    w = h = 32
    sheet = Image.new("RGBA", (cols*w, rows*h), (0,0,0,0))
    directions = ["down", "right", "up", "left"]

    for r, dir_name in enumerate(directions):
        for c in range(cols):
            frame = Image.new("RGBA", (w, h), (0,0,0,0))
            draw_firefighter_base(frame, 0, 0, variant=c, facing=dir_name)
            # Pequeno indicador de direção (discreto)
            d = ImageDraw.Draw(frame)
            if dir_name == "down":
                d.rectangle([14, 18, 18, 19], fill=PALETTE["yellow"])
            elif dir_name == "up":
                d.rectangle([14, 12, 18, 13], fill=PALETTE["yellow"])
            elif dir_name == "right":
                d.rectangle([20, 16, 21, 18], fill=PALETTE["yellow"])
            elif dir_name == "left":
                d.rectangle([11, 16, 12, 18], fill=PALETTE["yellow"])

            frame = outline(frame, out_color=PALETTE["near_black"], thickness=1)
            sheet.paste(frame, (c*w, r*h), frame)

    sheet.save(os.path.join(SPRITES_DIR, filename))

def generate_firefighter_attack_sheet(filename):
    cols, rows = 3, 4
    w = h = 32
    sheet = Image.new("RGBA", (cols*w, rows*h), (0,0,0,0))
    directions = ["down", "right", "up", "left"]

    def draw_attack(frame, facing="down", swing=0):
        # swing: 0,1,2 (fase do golpe)
        draw_firefighter_base(frame, 0, 0, variant=swing, facing=facing)
        d = ImageDraw.Draw(frame)
        # Cabo do machado + lâmina + rastro do golpe
        if facing == "down":
            d.line([16, 18, 16, 28], fill=PALETTE["near_black"], width=2)
            d.rectangle([14, 26, 18, 29], fill=PALETTE["white"])
            if swing == 1:
                d.arc([6, 16, 26, 36], start=200, end=330, fill=PALETTE["amber"], width=1)
        elif facing == "up":
            d.line([16, 6, 16, 0], fill=PALETTE["near_black"], width=2)
            d.rectangle([14, 0, 18, 3], fill=PALETTE["white"])
            if swing == 1:
                d.arc([-2, -8, 18, 12], start=30, end=160, fill=PALETTE["amber"], width=1)
        elif facing == "right":
            d.line([20, 16, 30, 16], fill=PALETTE["near_black"], width=2)
            d.rectangle([28, 14, 31, 18], fill=PALETTE["white"])
            if swing == 1:
                d.arc([10, 6, 30, 26], start=300, end=30, fill=PALETTE["amber"], width=1)
        elif facing == "left":
            d.line([12, 16, 2, 16], fill=PALETTE["near_black"], width=2)
            d.rectangle([1, 14, 4, 18], fill=PALETTE["white"])
            if swing == 1:
                d.arc([2, 6, 22, 26], start=150, end=210, fill=PALETTE["amber"], width=1)

    for r, dir_name in enumerate(directions):
        for c in range(cols):
            frame = Image.new("RGBA", (w, h), (0,0,0,0))
            draw_attack(frame, facing=dir_name, swing=c)
            frame = outline(frame, out_color=PALETTE["near_black"], thickness=1)
            sheet.paste(frame, (c*w, r*h), frame)

    sheet.save(os.path.join(SPRITES_DIR, filename))

def generate_firefighter_placeholder(filename):
    # Mantido por compatibilidade (não usado pelo Player)
    img = Image.new("RGB", (32, 32), PALETTE["gray"])
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, 24, 24], fill=PALETTE["dark_red"])
    d.rectangle([10, 2, 22, 10], fill=PALETTE["red"])
    d.rectangle([14, 4, 18, 8], fill=PALETTE["yellow"])
    img.save(os.path.join(SPRITES_DIR, filename))

if __name__ == "__main__":
    print("Generating assets...")

    # Tiles refinados
    generate_tile_floor("floor_tile.png")
    generate_tile_burned("burned_tile.png")
    generate_tile_metal("metal_tile.png")

    # Ícones
    generate_fire_icon("fire_icon.png")
    generate_water_icon("water_icon.png")

    # Sprites detalhados (mantém nomes existentes)
    generate_firefighter_placeholder("firefighter.png")
    generate_firefighter_sheet("firefighter_sheet.png")
    generate_firefighter_attack_sheet("firefighter_attack_sheet.png")

    print("Assets generated in:", ASSET_DIR)