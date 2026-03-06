#!/usr/bin/env python3
"""Generate PNG diagrams for the MikeCast tutorial site using PIL."""

from PIL import Image, ImageDraw, ImageFont
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Color palette
BG = "#0d1117"
CARD = "#161b22"
ACCENT = "#4f8ef7"
TEXT = "#e6edf3"
MUTED = "#8b949e"
GREEN = "#3fb950"
ORANGE = "#f0883e"
PURPLE = "#bc8cff"
BORDER = "#30363d"

def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def draw_rounded_rect(draw, xy, radius, fill, outline=None, outline_width=2):
    x1, y1, x2, y2 = xy
    fill_rgb = hex_to_rgb(fill)
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill_rgb,
                            outline=hex_to_rgb(outline) if outline else None,
                            width=outline_width)

def get_font(size, bold=False):
    font_paths = [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf" if bold else
        "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except:
                continue
    return ImageFont.load_default()

def draw_arrow_right(draw, x, y, length=30, color=ACCENT):
    c = hex_to_rgb(color)
    # Line
    draw.line([(x, y), (x + length - 8, y)], fill=c, width=2)
    # Arrowhead
    draw.polygon([(x + length - 8, y - 5), (x + length, y), (x + length - 8, y + 5)], fill=c)

def draw_arrow_down(draw, x, y, length=40, color=ACCENT):
    c = hex_to_rgb(color)
    draw.line([(x, y), (x, y + length - 8)], fill=c, width=2)
    draw.polygon([(x - 5, y + length - 8), (x, y + length), (x + 5, y + length - 8)], fill=c)


# ─── 1. arch-overview.png (1200×400) ──────────────────────────────────────────

def make_arch_overview():
    W, H = 1200, 400
    img = Image.new("RGB", (W, H), hex_to_rgb(BG))
    draw = ImageDraw.Draw(img)

    title_font = get_font(22, bold=True)
    label_font = get_font(15, bold=True)
    sub_font   = get_font(12)

    # Title
    draw.text((W // 2, 28), "MikeCast Architecture", fill=hex_to_rgb(TEXT),
              font=title_font, anchor="mm")

    stages = [
        ("Sources",       "HN · NYT · Reddit\nCNBC · ESPN · RSS",  ACCENT),
        ("Collect",       "fetch_all()\ndeduplicate()",              GREEN),
        ("Score",         "GPT-4o\n1–100 ranking",                  PURPLE),
        ("Generate",      "briefing_html\npodcast_script",           ORANGE),
        ("TTS",           "OpenAI TTS\nMP3 audio",                  ACCENT),
        ("Deliver",       "Gmail SMTP\nemail + audio",               GREEN),
        ("GitHub Pages",  "RSS feed\nDashboard",                    PURPLE),
    ]

    n = len(stages)
    box_w = 130
    box_h = 100
    gap = 14
    total_w = n * box_w + (n - 1) * gap
    start_x = (W - total_w) // 2
    y = (H - box_h) // 2 + 20

    for i, (title, sub, color) in enumerate(stages):
        x1 = start_x + i * (box_w + gap)
        x2 = x1 + box_w
        draw_rounded_rect(draw, [x1, y, x2, y + box_h], 10, CARD, outline=color, outline_width=2)
        cx = (x1 + x2) // 2
        draw.text((cx, y + 28), title, fill=hex_to_rgb(color), font=label_font, anchor="mm")
        for j, line in enumerate(sub.split("\n")):
            draw.text((cx, y + 55 + j * 18), line, fill=hex_to_rgb(MUTED), font=sub_font, anchor="mm")
        # Arrow between boxes
        if i < n - 1:
            ax = x2 + 2
            ay = y + box_h // 2
            draw_arrow_right(draw, ax, ay, length=gap + 2)

    img.save(os.path.join(SCRIPT_DIR, "arch-overview.png"))
    print("  arch-overview.png")


# ─── 2. gh-actions-flow.png (1200×500) ────────────────────────────────────────

def make_gh_actions_flow():
    W, H = 1200, 520
    img = Image.new("RGB", (W, H), hex_to_rgb(BG))
    draw = ImageDraw.Draw(img)

    title_font = get_font(22, bold=True)
    label_font = get_font(15, bold=True)
    sub_font   = get_font(12)
    icon_font  = get_font(13)

    draw.text((W // 2, 30), "GitHub Actions Workflow", fill=hex_to_rgb(TEXT),
              font=title_font, anchor="mm")

    steps = [
        ("Cron Trigger",    "6:45 AM ET weekdays\n+ workflow_dispatch",  ACCENT),
        ("Checkout",        "actions/checkout@v4\ngit clone repo",        GREEN),
        ("Setup Python",    "actions/setup-python@v5\npython 3.12",       PURPLE),
        ("Install Deps",    "pip install\n-r requirements.txt",           ORANGE),
        ("Run Script",      "python mikecast_briefing.py\n(uses Secrets)",ACCENT),
        ("Commit Data",     "git add data/\ngit commit",                  GREEN),
        ("Push + Deploy",   "git push origin main\nGH Pages auto-update", PURPLE),
    ]

    cols = 4
    box_w = 220
    box_h = 85
    h_gap = 40
    v_gap = 55

    # Layout: first row 4, second row 3 (centered)
    row1 = steps[:4]
    row2 = steps[4:]

    def draw_step(idx, title, sub, color, row, col, total_in_row):
        row_w = total_in_row * box_w + (total_in_row - 1) * h_gap
        start_x = (W - row_w) // 2
        x1 = start_x + col * (box_w + h_gap)
        y1 = 75 + row * (box_h + v_gap)
        x2 = x1 + box_w
        y2 = y1 + box_h
        draw_rounded_rect(draw, [x1, y1, x2, y2], 10, CARD, outline=color, outline_width=2)
        # Step number badge
        draw.ellipse([x1 + 10, y1 + 10, x1 + 30, y1 + 30], fill=hex_to_rgb(color))
        draw.text((x1 + 20, y1 + 20), str(idx + 1), fill=hex_to_rgb(BG), font=icon_font, anchor="mm")
        cx = (x1 + x2) // 2
        draw.text((cx, y1 + 22), title, fill=hex_to_rgb(color), font=label_font, anchor="mm")
        for j, line in enumerate(sub.split("\n")):
            draw.text((cx, y1 + 45 + j * 17), line, fill=hex_to_rgb(MUTED), font=sub_font, anchor="mm")
        return x1, y1, x2, y2

    positions = []
    for i, (t, s, c) in enumerate(row1):
        coords = draw_step(i, t, s, c, 0, i, 4)
        positions.append(coords)
    for i, (t, s, c) in enumerate(row2):
        coords = draw_step(4 + i, t, s, c, 1, i, 3)
        positions.append(coords)

    # Draw arrows: within row1 (right arrows), row1[-1] to row2[0] (down then across)
    for i in range(len(row1) - 1):
        x1, y1, x2, y2 = positions[i]
        nx1 = positions[i + 1][0]
        ay = (y1 + y2) // 2
        draw_arrow_right(draw, x2, ay, length=nx1 - x2)

    # Connector from end of row1 to start of row2
    ex1, ey1, ex2, ey2 = positions[3]   # last of row1
    sx1, sy1, sx2, sy2 = positions[4]   # first of row2
    mid_ex = (ex1 + ex2) // 2
    mid_sx = (sx1 + sx2) // 2
    c = hex_to_rgb(ACCENT)
    # Down from row1[-1] bottom center
    down_y = ey2 + v_gap // 2
    draw.line([(mid_ex, ey2), (mid_ex, down_y)], fill=c, width=2)
    draw.line([(mid_ex, down_y), (mid_sx, down_y)], fill=c, width=2)
    draw.line([(mid_sx, down_y), (mid_sx, sy1)], fill=c, width=2)
    draw.polygon([(mid_sx - 5, sy1 - 8), (mid_sx, sy1), (mid_sx + 5, sy1 - 8)], fill=c)

    # Arrows within row2
    for i in range(4, 4 + len(row2) - 1):
        x1, y1, x2, y2 = positions[i]
        nx1 = positions[i + 1][0]
        ay = (y1 + y2) // 2
        draw_arrow_right(draw, x2, ay, length=nx1 - x2)

    img.save(os.path.join(SCRIPT_DIR, "gh-actions-flow.png"))
    print("  gh-actions-flow.png")


# ─── 3. rss-hosting-flow.png (1000×350) ───────────────────────────────────────

def make_rss_hosting_flow():
    W, H = 1000, 360
    img = Image.new("RGB", (W, H), hex_to_rgb(BG))
    draw = ImageDraw.Draw(img)

    title_font = get_font(22, bold=True)
    label_font = get_font(15, bold=True)
    sub_font   = get_font(12)

    draw.text((W // 2, 28), "RSS Hosting & Distribution", fill=hex_to_rgb(TEXT),
              font=title_font, anchor="mm")

    col_w = 240
    col_h = 200
    col_gap = 80
    total_w = 3 * col_w + 2 * col_gap
    start_x = (W - total_w) // 2
    cy = H // 2 + 20

    cols = [
        ("GitHub Repo",    ["mikecast_briefing.py", "data/feed.xml", "data/audio/*.mp3", "index.html"], ACCENT),
        ("GitHub Pages",   ["CDN-hosted files", "feed.xml public URL", "Auto-deploy on push", "Free HTTPS"], GREEN),
        ("Platforms",      ["Apple Podcasts", "Spotify", "Overcast / Pocket Casts", "Any RSS reader"], PURPLE),
    ]

    positions = []
    for i, (title, items, color) in enumerate(cols):
        x1 = start_x + i * (col_w + col_gap)
        y1 = cy - col_h // 2
        x2 = x1 + col_w
        y2 = y1 + col_h
        draw_rounded_rect(draw, [x1, y1, x2, y2], 12, CARD, outline=color, outline_width=2)
        cx = (x1 + x2) // 2
        draw.text((cx, y1 + 22), title, fill=hex_to_rgb(color), font=label_font, anchor="mm")
        # Divider
        draw.line([(x1 + 12, y1 + 38), (x2 - 12, y1 + 38)], fill=hex_to_rgb(BORDER), width=1)
        for j, item in enumerate(items):
            draw.text((cx, y1 + 62 + j * 30), f"• {item}", fill=hex_to_rgb(TEXT), font=sub_font, anchor="mm")
        positions.append((x1, y1, x2, y2))

    # Arrows between columns
    for i in range(2):
        x1, y1, x2, y2 = positions[i]
        nx1 = positions[i + 1][0]
        ay = (y1 + y2) // 2
        draw_arrow_right(draw, x2, ay, length=col_gap)
        mid = x2 + col_gap // 2
        label = "git push" if i == 0 else "RSS crawl"
        draw.text((mid, ay - 14), label, fill=hex_to_rgb(MUTED), font=sub_font, anchor="mm")

    img.save(os.path.join(SCRIPT_DIR, "rss-hosting-flow.png"))
    print("  rss-hosting-flow.png")


# ─── 4. folder-structure.png (600×500) ────────────────────────────────────────

def make_folder_structure():
    W, H = 700, 540
    img = Image.new("RGB", (W, H), hex_to_rgb(BG))
    draw = ImageDraw.Draw(img)

    title_font = get_font(20, bold=True)
    mono_font  = get_font(14)
    note_font  = get_font(11)

    draw.text((W // 2, 28), "Repository Structure", fill=hex_to_rgb(TEXT),
              font=title_font, anchor="mm")

    # Card background
    draw_rounded_rect(draw, [40, 55, W - 40, H - 20], 12, CARD, outline=BORDER, outline_width=1)

    tree = [
        ("mikecast/",                     ACCENT,  0,  "root repo"),
        ("├── mikecast_briefing.py",       GREEN,   1,  "main script"),
        ("├── requirements.txt",           TEXT,    1,  "pip deps"),
        ("├── index.html",                 ORANGE,  1,  "web dashboard"),
        ("├── .github/",                   ACCENT,  1,  ""),
        ("│   └── workflows/",             ACCENT,  2,  ""),
        ("│       └── briefing.yml",       GREEN,   3,  "Actions YAML"),
        ("├── data/",                      ACCENT,  1,  ""),
        ("│   ├── feed.xml",               ORANGE,  2,  "RSS feed (GH Pages)"),
        ("│   ├── briefing_YYYY-MM-DD.html", TEXT,  2,  "daily emails"),
        ("│   └── audio/",                 PURPLE,  2,  ""),
        ("│       └── episode_YYYYMMDD.mp3", PURPLE,3,  "TTS audio"),
        ("├── assets/",                    ACCENT,  1,  ""),
        ("│   ├── cover-art.png",          PURPLE,  2,  "podcast cover (1400px)"),
        ("│   └── generate_diagrams.py",   MUTED,   2,  "diagram generator"),
        ("└── briefing_history.json",      MUTED,   1,  "dedup cache"),
    ]

    y = 80
    for text, color, indent, note in tree:
        x = 65
        draw.text((x, y), text, fill=hex_to_rgb(color), font=mono_font)
        if note:
            bbox = draw.textbbox((x, y), text, font=mono_font)
            nx = bbox[2] + 12
            draw.text((nx, y + 1), f"# {note}", fill=hex_to_rgb(MUTED), font=note_font)
        y += 26

    img.save(os.path.join(SCRIPT_DIR, "folder-structure.png"))
    print("  folder-structure.png")


if __name__ == "__main__":
    print("Generating diagrams...")
    make_arch_overview()
    make_gh_actions_flow()
    make_rss_hosting_flow()
    make_folder_structure()
    print("Done! 4 PNG files written to assets/")
