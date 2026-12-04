"""Generate clearly-illustrative SVG placeholder artwork in the brand palette.

    python manage.py build_placeholder_art

Writes static/images/<folder>/<slug>.svg for every seeded category, service, staff member, gallery
category and academy slot. Real photos win automatically: drop `<slug>.jpg|webp|png` next to an SVG and
the `art` template tags pick it up (see static/images/README.md). Only .svg files are ever written, so
real photos are never touched. credits.md is created once and never overwritten.
"""
import hashlib
import html
import random
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from core.management.commands.seed_demo import CATEGORIES, SERVICES, STAFF

# bg, mid, foreground, accent
PALETTES = [
    ("#E3ECF2", "#8FB2C9", "#1F2740", "#D2364E"),
    ("#F7F9FB", "#C7D8E4", "#46506B", "#D2364E"),
    ("#1F2740", "#46506B", "#8FB2C9", "#D2364E"),
    ("#EAD9DC", "#D9A6B0", "#1F2740", "#8FB2C9"),
    ("#DDE7E2", "#7C9A8E", "#1F2740", "#F7F9FB"),
]
GREY = ("#E4E6E9", "#BFC4C9", "#7A7F87", "#9AA0A8")
DROP = "M0,-60 C30,-20 45,5 45,30 A45,45 0 0 1 -45,30 C-45,5 -30,-20 0,-60Z"
STAR = "M0,-24 L6,-6 L24,0 L6,6 L0,24 L-6,6 L-24,0 L-6,-6Z"


def m_skin(p, r):
    bg, mid, fg, acc = p
    cx, cy = 450 + r.randint(-40, 40), 500
    out = [f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="{mid if i != 1 else bg}" opacity="{.3 + .2 * i:.2f}"/>'
           for i, rad in enumerate((330, 250, 170))]
    for x, y, s, c in ((cx, cy - 20, 2.4, acc), (cx - 190, cy + 120, 1.2, fg), (cx + 200, cy - 150, 1.0, fg), (cx + 150, cy + 210, .8, mid)):
        out.append(f'<path transform="translate({x},{y}) scale({s})" d="{DROP}" fill="{c}" opacity=".9"/>')
    return "".join(out)


def m_hair(p, r):
    bg, mid, fg, acc = p
    out = []
    for i in range(9):
        x, amp = 130 + i * 80 + r.randint(-10, 10), 60 + r.randint(0, 60)
        out.append(f'<path d="M{x},120 C{x + amp},330 {x - amp},560 {x},720 S{x + amp},960 {x},1010" fill="none" '
                   f'stroke="{fg if i % 3 == 0 else mid}" stroke-width="{5 + (i % 3) * 3}" stroke-linecap="round" opacity=".75"/>')
    out.append(f'<circle cx="{r.randint(250, 650)}" cy="{r.randint(300, 700)}" r="22" fill="{acc}"/>')
    return "".join(out)


def m_pmu(p, r):
    bg, mid, fg, acc = p
    j = r.randint(-20, 20)
    return (f'<path d="M150,{430 + j} Q320,{290 + j} 450,{380 + j} Q320,{350 + j} 150,{450 + j}Z" fill="{fg}"/>'
            f'<path d="M750,{430 + j} Q580,{290 + j} 450,{380 + j} Q580,{350 + j} 750,{450 + j}Z" fill="{fg}" opacity=".85"/>'
            f'<path d="M290,770 Q370,700 450,735 Q530,700 610,770 Q450,900 290,770Z" fill="{acc}"/>'
            f'<path d="M290,770 Q450,800 610,770" stroke="{bg}" stroke-width="5" fill="none" opacity=".7"/>'
            f'<circle cx="450" cy="580" r="190" fill="none" stroke="{mid}" stroke-width="3" stroke-dasharray="4 14" opacity=".8"/>')


def m_bridal(p, r):
    bg, mid, fg, acc = p
    out = [f'<path d="M190,930 V520 A260,260 0 0 1 710,520 V930Z" fill="{mid}" opacity=".7"/>',
           f'<path d="M250,930 V520 A200,200 0 0 1 650,520 V930Z" fill="{bg}" opacity=".7"/>']
    for k in range(-4, 5):
        out.append(f'<path d="M450,300 Q{450 + k * 90},620 {450 + k * 115},930" stroke="{fg}" stroke-width="2.5" fill="none" opacity=".55"/>')
    for _ in range(4):
        out.append(f'<path transform="translate({r.randint(160, 740)},{r.randint(180, 480)}) scale({r.uniform(.6, 1.2):.2f})" d="{STAR}" fill="{acc}"/>')
    return "".join(out)


def m_academy(p, r):
    bg, mid, fg, acc = p
    lines = "".join(f'<path d="M215,{700 + i * 38} L410,{725 + i * 38}" stroke="{fg}" stroke-width="3" opacity=".4"/>'
                    f'<path d="M685,{700 + i * 38} L490,{725 + i * 38}" stroke="{fg}" stroke-width="3" opacity=".4"/>' for i in range(4))
    return (f'<path d="M450,690 L170,650 L170,870 L450,910Z" fill="{bg}" stroke="{fg}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M450,690 L730,650 L730,870 L450,910Z" fill="{mid}" stroke="{fg}" stroke-width="5" stroke-linejoin="round"/>'
            + lines +
            f'<path d="M450,250 L700,360 L450,470 L200,360Z" fill="{fg}"/>'
            f'<path d="M320,420 V510 Q450,580 580,510 V420 L450,470Z" fill="{mid}" stroke="{fg}" stroke-width="4"/>'
            f'<path d="M700,360 V500" stroke="{acc}" stroke-width="6"/><circle cx="700" cy="515" r="16" fill="{acc}"/>')


# category / gallery slug -> (motif, preferred palette index)
MOTIFS = {"skin-care": (m_skin, 0), "hair-care": (m_hair, 1), "pmu": (m_pmu, 3), "bridal-makeup": (m_bridal, 4),
          "academy": (m_academy, 2), "skin": (m_skin, 0), "hair": (m_hair, 1), "bridal": (m_bridal, 4)}


def wrap(w, h, p, body, label, scale=1.0):
    bg, mid, fg, acc = p
    tx, ty = (w - 900 * scale) / 2, (h - 1100 * scale) / 2
    safe = html.escape(label)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{safe}">'
            f'<rect width="{w}" height="{h}" fill="{bg}"/><g transform="translate({tx:.0f},{ty:.0f}) scale({scale:.3f})">{body}</g>'
            f'<text x="{w / 2:.0f}" y="{h - 40}" text-anchor="middle" font-family="Georgia,serif" font-size="20" letter-spacing="5" '
            f'fill="{fg}" opacity=".5">{safe}</text></svg>\n')


def portrait(motif, pal, seed, label):
    return wrap(900, 1100, pal, motif(pal, random.Random(seed)), label)


def landscape(motif, pal, seed, label):
    return wrap(1200, 900, pal, motif(pal, random.Random(seed)), label, scale=900 / 1100)


def staff_svg(name, pal):
    bg, mid, fg, acc = pal
    initial = html.escape(name[:1].upper())
    body = (f'<path d="M100,1000 V440 A300,300 0 0 1 700,440 V1000Z" fill="{mid}" opacity=".75"/>'
            f'<path d="M160,1000 V440 A240,240 0 0 1 640,440 V1000Z" fill="{bg}" opacity=".6"/>'
            f'<circle cx="610" cy="250" r="22" fill="{acc}"/>'
            f'<text x="400" y="640" text-anchor="middle" font-family="Georgia,serif" font-size="300" fill="{fg}">{initial}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 1000" preserveAspectRatio="xMidYMid slice" role="img" '
            f'aria-label="{html.escape(name)} (illustrative placeholder)"><rect width="800" height="1000" fill="{bg}"/>{body}'
            f'<text x="400" y="960" text-anchor="middle" font-family="Georgia,serif" font-size="20" letter-spacing="5" fill="{fg}" opacity=".5">'
            f'ILLUSTRATIVE · NOT A PORTRAIT</text></svg>\n')


def map_svg():
    """Stylised, clearly fictional street map. It shows no real place."""
    blocks = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#F7F9FB"/>'
                     for x, y, w, h in ((40, 40, 250, 170), (330, 40, 200, 170), (570, 40, 260, 170), (870, 40, 290, 170),
                                        (40, 250, 250, 210), (330, 250, 200, 210), (870, 250, 290, 210),
                                        (40, 500, 250, 130), (570, 500, 260, 130), (870, 500, 290, 130),
                                        (40, 670, 490, 90), (570, 670, 590, 90)))
    green = '<rect x="570" y="250" width="260" height="210" rx="10" fill="#DDE7E2"/><circle cx="640" cy="320" r="26" fill="#7C9A8E" opacity=".6"/><circle cx="740" cy="390" r="34" fill="#7C9A8E" opacity=".6"/>'
    river = '<path d="M-20,590 C250,540 420,640 700,600 S1050,540 1220,610" stroke="#8FB2C9" stroke-width="46" fill="none" opacity=".75"/>'
    pin = ('<g transform="translate(450,330)"><ellipse cx="0" cy="62" rx="30" ry="9" fill="#1F2740" opacity=".18"/>'
           '<path d="M0,56 C-34,10 -50,-8 -50,-34 A50,50 0 0 1 50,-34 C50,-8 34,10 0,56Z" fill="#D2364E"/>'
           '<circle cx="0" cy="-34" r="18" fill="#fff"/></g>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" preserveAspectRatio="xMidYMid slice" role="img" '
            'aria-label="Illustrative map, not a real location"><rect width="1200" height="800" fill="#E3ECF2"/>'
            + blocks + green + river + pin +
            '<text x="600" y="780" text-anchor="middle" font-family="Georgia,serif" font-size="20" letter-spacing="5" fill="#1F2740" opacity=".5">'
            'ILLUSTRATIVE MAP · NOT A REAL LOCATION</text></svg>\n')


def pick(slug):
    return int(hashlib.md5(slug.encode()).hexdigest(), 16)


CREDITS = """# Image credits

Every slot below is currently **placeholder artwork** generated by `python manage.py build_placeholder_art`.
When you add a real photo, save it next to the SVG with the same name (for example `services/signature-hydra-facial.jpg`),
then fill in its row. Do not add a photo here unless its licence allows commercial use on a business website.

Reminders (check the current terms on the site before you download):
- Unsplash licence: https://unsplash.com/license
- Pexels licence: https://www.pexels.com/license/
- Never use photos of identifiable real people for staff or client slots unless you have their written permission.

| Slot (file without extension) | Aspect | Status | Source URL | Photographer | Licence | Date added |
|---|---|---|---|---|---|---|
{rows}
"""


class Command(BaseCommand):
    help = "Generate SVG placeholder artwork under static/images/ (never touches real photos)."

    def handle(self, *a, **kw):
        root = Path(settings.BASE_DIR) / "static" / "images"
        written, slots = [], []

        def put(folder, slug, text, aspect):
            (root / folder).mkdir(parents=True, exist_ok=True)
            (root / folder / f"{slug}.svg").write_text(text, encoding="utf-8")
            written.append(f"{folder}/{slug}")
            slots.append((f"{folder}/{slug}", aspect))

        for name, *_ in CATEGORIES:
            slug = slugify(name)
            motif, pi = MOTIFS[slug]
            put("categories", slug, portrait(motif, PALETTES[pi], slug, name.upper()), "9:11")
        for cat, name, *_ in SERVICES:
            slug, cslug = slugify(name), slugify(cat)
            motif, pi = MOTIFS[cslug]
            put("services", slug, portrait(motif, PALETTES[(pi + 1 + pick(slug) % 4) % 5], slug, name.upper()), "9:11")
        for i, (name, *_) in enumerate(STAFF):
            put("staff", slugify(name), staff_svg(name, PALETTES[(i * 2 + 1) % 5]), "4:5")
        put("staff", "default", staff_svg("DQ", PALETTES[0]), "4:5")
        for g, label in (("hair", "HAIR"), ("skin", "SKIN"), ("bridal", "BRIDAL"), ("pmu", "PMU")):
            motif, pi = MOTIFS.get(g, MOTIFS["pmu"])
            put("gallery", g, portrait(motif, PALETTES[(pi + 2) % 5], "g" + g, label + " · GALLERY"), "9:11")
        put("gallery", "before", portrait(m_hair, GREY, "before", "BEFORE"), "9:11")
        for slug, motif, pi, label in (("hero", m_academy, 0, "DQ ACADEMY"), ("classroom", m_academy, 3, "TRAINING STUDIO"),
                                        ("certificate", m_academy, 4, "CERTIFICATION")):
            put("academy", slug, landscape(motif, PALETTES[pi], slug, label), "4:3")
        for slug, motif, pi, label in (("course-makeup", m_pmu, 3, "MAKEUP ARTISTRY"), ("course-hair", m_hair, 1, "HAIR ACADEMY"),
                                        ("course-skin", m_skin, 0, "SKIN SCIENCE"), ("course-bridal", m_bridal, 4, "BRIDAL ARTISTRY")):
            put("academy", slug, portrait(motif, PALETTES[pi], slug, label), "9:11")
        put("public", "salon-interior", landscape(m_bridal, PALETTES[1], "interior", "SALON INTERIOR"), "4:3")
        put("public", "about-story", landscape(m_skin, PALETTES[3], "story", "OUR STORY"), "4:3")
        put("ui", "map-placeholder", map_svg(), "3:2")
        put("ui", "placeholder", portrait(m_skin, PALETTES[1], "ph", "IMAGE COMING SOON"), "9:11")

        credits = root / "credits.md"
        if not credits.exists():
            rows = "\n".join(f"| `{s}` | {a} | placeholder | | | | |" for s, a in slots)
            credits.write_text(CREDITS.format(rows=rows), encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(f"Wrote {len(written)} placeholder SVGs under {root}"))
