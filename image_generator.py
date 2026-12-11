# -*- coding: utf-8 -*-
import io
import os

from PIL import Image, ImageDraw, ImageFont, ImageChops

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
FONT_PATH = os.path.join(ASSETS_DIR, "Monocraft.ttf")
ITEMS_DIR = os.path.join(ASSETS_DIR, "items")

# ---------- Палитра в стиле Minecraft ----------
BG_OUTER = (10, 10, 10, 255)
BG_BORDER = (60, 60, 60, 255)
BG_FILL = (30, 30, 30, 255)
ICON_BOX_BG = (18, 18, 18, 255)
ICON_BOX_BORDER = (80, 80, 80, 255)
COLOR_HEADER = (252, 252, 62, 255)   # жёлтый
COLOR_DESC = (255, 255, 255, 255)    # белый

SLOT_BG_INNER = (85, 85, 85, 255)
SLOT_BORDER_LIGHT = (55, 55, 55, 255)
GRID_BG = (30, 30, 32, 255)

CARD_HEIGHT = 92
ICON_BOX = 72
PADDING = 10
TEXT_LEFT_PAD = 18
MIN_WIDTH = 340
MAX_TEXT_WIDTH = 520

_font_cache: dict[int, ImageFont.FreeTypeFont] = {}


def get_font(size: int) -> ImageFont.FreeTypeFont:
    if size not in _font_cache:
        _font_cache[size] = ImageFont.truetype(FONT_PATH, size)
    return _font_cache[size]


def load_icon(item_id: str) -> Image.Image:
    path = os.path.join(ITEMS_DIR, f"{item_id}.png")
    return Image.open(path).convert("RGBA")


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        w = draw.textbbox((0, 0), trial, font=font)[2]
        if w <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _rounded_rect(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def _build_achievement_image(header: str, description: str, item_id: str) -> Image.Image:
    """Собирает карточку ачивки как PIL Image (полностью локально, без сети)."""
    header_font = get_font(16)
    desc_font = get_font(15)

    tmp_img = Image.new("RGBA", (10, 10))
    tmp_draw = ImageDraw.Draw(tmp_img)

    header_lines = _wrap_text(tmp_draw, header, header_font, MAX_TEXT_WIDTH)
    desc_lines = _wrap_text(tmp_draw, description, desc_font, MAX_TEXT_WIDTH)

    line_gap = 6
    header_h = len(header_lines) * (header_font.size + 6)
    desc_h = len(desc_lines) * (desc_font.size + 6)
    text_block_h = header_h + line_gap + desc_h

    all_lines = header_lines + desc_lines
    text_w = max((tmp_draw.textbbox((0, 0), line, font=header_font)[2] for line in all_lines), default=0)

    card_w = max(MIN_WIDTH, ICON_BOX + PADDING * 3 + TEXT_LEFT_PAD + text_w)
    card_h = max(CARD_HEIGHT, PADDING * 2 + text_block_h, PADDING * 2 + ICON_BOX)

    img = Image.new("RGBA", (int(card_w), int(card_h)), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, card_w - 1, card_h - 1), fill=(0, 0, 0, 255))
    _rounded_rect(draw, (0, 0, card_w - 1, card_h - 1), radius=10, fill=BG_OUTER)
    _rounded_rect(draw, (3, 3, card_w - 4, card_h - 4), radius=8, fill=BG_FILL, outline=BG_BORDER, width=2)

    icon_x0 = PADDING + 4
    icon_y0 = (card_h - ICON_BOX) / 2
    icon_x1 = icon_x0 + ICON_BOX
    icon_y1 = icon_y0 + ICON_BOX
    _rounded_rect(draw, (icon_x0, icon_y0, icon_x1, icon_y1), radius=6,
                  fill=ICON_BOX_BG, outline=ICON_BOX_BORDER, width=2)

    icon_img = load_icon(item_id)
    inner = ICON_BOX - 16
    icon_img = icon_img.resize((inner, inner), Image.NEAREST)  # NEAREST — чёткие пиксели
    img.alpha_composite(icon_img, (int(icon_x0 + 8), int(icon_y0 + 8)))

    text_x = icon_x1 + TEXT_LEFT_PAD
    text_y = (card_h - text_block_h) / 2

    y = text_y
    for line in header_lines:
        draw.text((text_x, y), line, font=header_font, fill=COLOR_HEADER)
        y += header_font.size + 6
    y += line_gap - 6
    for line in desc_lines:
        draw.text((text_x, y), line, font=desc_font, fill=COLOR_DESC)
        y += desc_font.size + 6

    return img


def generate_achievement(header: str, description: str, item_id: str) -> bytes:
    """Собирает финальную PNG-картинку ачивки (полностью локально, без сети)."""
    img = _build_achievement_image(header, description, item_id)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()


STICKER_SIDE = 512  # Telegram: у статического стикера одна сторона должна быть ровно 512px


def generate_achievement_sticker(header: str, description: str, item_id: str) -> bytes:
    """
    Собирает ту же карточку ачивки, но в виде статического WEBP-стикера для Telegram:
    - одна сторона (большая) ровно 512px, другая пропорционально меньше;
    - внешние скруглённые уголки карточки прозрачные (стикеры поддерживают альфа-канал,
      в отличие от sendPhoto/JPEG, поэтому тут не нужна чёрная заливка углов);
    - формат WEBP, как того требует Bot API для статических стикеров.
    """
    img = _build_achievement_image(header, description, item_id)
    w, h = img.size

    # Маска — та же скруглённая форма, что и у внешней рамки карточки
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=10, fill=255)

    sticker_img = img.copy()
    r, g, b, a = sticker_img.split()
    a = ImageChops.multiply(a, mask)
    sticker_img.putalpha(a)

    scale = STICKER_SIDE / max(w, h)
    new_w, new_h = max(1, round(w * scale)), max(1, round(h * scale))
    sticker_img = sticker_img.resize((new_w, new_h), Image.NEAREST)

    buf = io.BytesIO()
    sticker_img.save(buf, format="WEBP", lossless=True)
    buf.seek(0)
    return buf.getvalue()


# ---------- Сетка выбора иконки (инвентарь-стиль) ----------

GRID_COLS = 4
GRID_ROWS = 5
PAGE_SIZE = GRID_COLS * GRID_ROWS  # 20
SLOT_SIZE = 84
SLOT_GAP = 8
GRID_PADDING = 16
LABEL_H = 20


def generate_icon_grid(item_ids: list[str], names: dict[str, str]) -> bytes:
    """Рисует 'инвентарь' с пронумерованными слотами для выбора иконки."""
    n = len(item_ids)
    cols = GRID_COLS
    rows = (n - 1) // cols + 1 if n else 1

    num_font = get_font(12)
    label_font = get_font(10)

    grid_w = GRID_PADDING * 2 + cols * SLOT_SIZE + (cols - 1) * SLOT_GAP
    grid_h = GRID_PADDING * 2 + rows * (SLOT_SIZE + LABEL_H) + (rows - 1) * SLOT_GAP

    img = Image.new("RGBA", (grid_w, grid_h), GRID_BG)
    draw = ImageDraw.Draw(img)

    for idx, item_id in enumerate(item_ids):
        col = idx % cols
        row = idx // cols
        x0 = GRID_PADDING + col * (SLOT_SIZE + SLOT_GAP)
        y0 = GRID_PADDING + row * (SLOT_SIZE + LABEL_H + SLOT_GAP)
        x1 = x0 + SLOT_SIZE
        y1 = y0 + SLOT_SIZE

        draw.rectangle((x0, y0, x1, y1), fill=SLOT_BG_INNER)
        draw.rectangle((x0, y0, x1, y0 + 2), fill=SLOT_BORDER_LIGHT)
        draw.rectangle((x0, y0, x0 + 2, y1), fill=SLOT_BORDER_LIGHT)
        draw.rectangle((x1 - 2, y0, x1, y1), fill=(255, 255, 255, 40))
        draw.rectangle((x0, y1 - 2, x1, y1), fill=(255, 255, 255, 40))

        try:
            icon = load_icon(item_id)
            icon_size = SLOT_SIZE - 20
            icon = icon.resize((icon_size, icon_size), Image.NEAREST)
            img.alpha_composite(icon, (int(x0 + 10), int(y0 + 6)))
        except FileNotFoundError:
            pass

        num_text = str(idx + 1)
        draw.rectangle((x0, y0, x0 + 16, y0 + 14), fill=(0, 0, 0, 200))
        draw.text((x0 + 3, y0 + 1), num_text, font=num_font, fill=(255, 255, 0, 255))

        name = names.get(item_id, item_id)
        max_label_w = SLOT_SIZE
        while draw.textbbox((0, 0), name, font=label_font)[2] > max_label_w and len(name) > 3:
            name = name[:-1]
        if len(name) < len(names.get(item_id, item_id)):
            name = name[:-1] + "…"
        text_w = draw.textbbox((0, 0), name, font=label_font)[2]
        draw.text((x0 + (SLOT_SIZE - text_w) / 2, y1 + 3), name, font=label_font, fill=(220, 220, 220, 255))

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()
