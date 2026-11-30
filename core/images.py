from functools import lru_cache
from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.utils import translation
from django.utils.translation import gettext as _
from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parent / 'assets' / 'fonts'
STATIC_IMAGES = Path(settings.BASE_DIR) / 'static' / 'images'

PINE = (47, 69, 66)
SAND = (178, 157, 126)
SAND_LIGHT = (232, 223, 208)
WHITE = (255, 255, 255)


@lru_cache(maxsize=None)
def font(name, size):
    return ImageFont.truetype(str(ASSETS / name), size)


@lru_cache(maxsize=None)
def asset(name):
    return Image.open(STATIC_IMAGES / name).convert('RGBA')


def wrap(text, fnt, max_width):
    lines, line = [], ''
    for word in text.split():
        candidate = f'{line} {word}'.strip()
        if fnt.getlength(candidate) <= max_width:
            line = candidate
            continue
        if line:
            lines.append(line)
        while fnt.getlength(word) > max_width and len(word) > 1:
            cut = len(word)
            while cut > 1 and fnt.getlength(word[:cut] + '-') > max_width:
                cut -= 1
            lines.append(word[:cut] + '-')
            word = word[cut:]
        line = word
    if line:
        lines.append(line)
    return lines


def fit_title(text, max_width, max_lines, sizes):
    for size in sizes:
        fnt = font('Unbounded-Bold.ttf', size)
        lines = wrap(text, fnt, max_width)
        if len(lines) <= max_lines:
            return fnt, lines
    fnt = font('Unbounded-Bold.ttf', sizes[-1])
    lines = wrap(text, fnt, max_width)[:max_lines]
    lines[-1] = lines[-1].rstrip('-') + '…'
    return fnt, lines


def faded(color, alpha):
    return color + (int(255 * alpha),)


def draw_brand(img, x, y, logo_size, text_size):
    logo = asset('logo-light.png').resize((logo_size, logo_size), Image.LANCZOS)
    img.alpha_composite(logo, (x, y))
    d = ImageDraw.Draw(img)
    fnt = font('Unbounded-Bold.ttf', text_size)
    top = y + (logo_size - text_size) // 2 - text_size // 8
    d.text((x + logo_size + int(logo_size * 0.18), top), 'AEN', font=fnt, fill=WHITE)


def draw_brain(img, height, right_visible, top):
    brain = asset('brain-line.png')
    w = int(brain.width * height / brain.height)
    brain = brain.resize((w, height), Image.LANCZOS)
    img.paste(brain, (img.width - right_visible, top), brain)


def draw_pill(d, x, y, text, size):
    fnt = font('Onest-Medium.ttf', size)
    pad_x, pad_y = int(size * 0.75), int(size * 0.42)
    w = int(fnt.getlength(text)) + pad_x * 2
    h = size + pad_y * 2
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=SAND)
    d.text((x + pad_x, y + pad_y - size * 0.12), text, font=fnt, fill=PINE)
    return h


def deadline_text(opportunity):
    if opportunity.deadline is None:
        return None
    return opportunity.deadline.strftime('%d.%m.%Y')


def subtitle(opportunity):
    return ', '.join(part for part in (opportunity.organizer, opportunity.location) if part)


def render_post(opportunity, host, lang='az'):
    with translation.override(lang):
        size = 1080
        img = Image.new('RGBA', (size, size), PINE + (255,))
        draw_brain(img, 800, 320, 150)
        d = ImageDraw.Draw(img)
        margin = 84

        draw_brand(img, margin, margin, 92, 40)

        y = 300
        y += draw_pill(d, margin, y, opportunity.get_category_display(), 30) + 40

        sub = subtitle(opportunity)
        sub_font = font('Onest-Regular.ttf', 34)
        sub_lines = wrap(sub, sub_font, 630)[:2] if sub else []
        sub_h = (18 + 46 * len(sub_lines)) if sub_lines else 0
        limit = size - margin - 190 - y - sub_h

        chosen = None
        for title_size in (76, 68, 60, 54, 48, 42, 38):
            fnt = font('Unbounded-Bold.ttf', title_size)
            lines = wrap(opportunity.title, fnt, 630)
            if len(lines) * int(title_size * 1.14) <= limit:
                chosen = (fnt, lines)
                break
        if chosen is None:
            fnt = font('Unbounded-Bold.ttf', 38)
            max_lines = max(1, limit // int(38 * 1.14))
            lines = wrap(opportunity.title, fnt, 630)[:max_lines]
            lines[-1] = lines[-1].rstrip('-') + '…'
            chosen = (fnt, lines)
        fnt, lines = chosen
        line_h = int(fnt.size * 1.14)
        for line in lines:
            d.text((margin, y), line, font=fnt, fill=WHITE)
            y += line_h

        if sub_lines:
            y += 18
            for line in sub_lines:
                d.text((margin, y), line, font=sub_font, fill=faded(WHITE, 0.78))
                y += 46

        bottom = size - margin
        label_font = font('Onest-Medium.ttf', 28)
        date_font = font('Unbounded-Bold.ttf', 46)
        date = deadline_text(opportunity)
        if date:
            d.text((margin, bottom - 150), _('Deadline'), font=label_font, fill=SAND)
            d.text((margin, bottom - 110), date, font=date_font, fill=WHITE)
        else:
            d.text((margin, bottom - 110), _('No deadline'), font=font('Unbounded-Bold.ttf', 40), fill=WHITE)

        link_font = font('Onest-Regular.ttf', 28)
        link = f'{host}/{lang}/opportunities/'
        link_w = link_font.getlength(link)
        d.rounded_rectangle((margin - 18, bottom - 46, margin + link_w + 18, bottom + 8), radius=27, fill=PINE)
        d.text((margin, bottom - 38), link, font=link_font, fill=faded(WHITE, 0.7))
        return img.convert('RGB')


def render_og(opportunity, host, lang='az'):
    with translation.override(lang):
        w, h = 1200, 630
        img = Image.new('RGBA', (w, h), PINE + (255,))
        draw_brain(img, 720, 300, -40)
        d = ImageDraw.Draw(img)
        margin = 64

        draw_brand(img, margin, margin - 8, 64, 30)

        y = 170
        y += draw_pill(d, margin, y, opportunity.get_category_display(), 24) + 28
        fnt, lines = fit_title(opportunity.title, 780, 3, [60, 54, 48, 42, 38])
        line_h = int(fnt.size * 1.14)
        for line in lines:
            d.text((margin, y), line, font=fnt, fill=WHITE)
            y += line_h

        date = deadline_text(opportunity)
        footer = f"{_('Deadline')}: {date}" if date else _('No deadline')
        d.text((margin, h - margin - 34), footer, font=font('Onest-Medium.ttf', 30), fill=SAND_LIGHT)
        return img.convert('RGB')


def to_png(img):
    buf = BytesIO()
    img.save(buf, format='PNG', optimize=True)
    return buf.getvalue()
