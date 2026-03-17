#!/usr/bin/env python3
"""
ResumeClaw Competition Poster Generator
Creates a beautiful A3-sized poster using Pillow
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = os.path.expanduser("~/resume_claw/output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --- A3 size at 150 DPI (good balance of quality and speed) ---
W, H = 1754, 2480

# --- Color Palette ---
BG_TOP = (15, 23, 42)        # Dark navy
BG_BOTTOM = (30, 58, 138)    # Deep blue
ACCENT = (59, 130, 246)       # Bright blue
ACCENT_LIGHT = (96, 165, 250) # Light blue
ACCENT_GLOW = (37, 99, 235)   # Glow blue
WHITE = (255, 255, 255)
WHITE_90 = (255, 255, 255, 230)
WHITE_70 = (255, 255, 255, 178)
WHITE_50 = (255, 255, 255, 128)
WHITE_30 = (255, 255, 255, 76)
WHITE_15 = (255, 255, 255, 38)
ORANGE = (251, 146, 60)
GREEN = (74, 222, 128)
PURPLE = (167, 139, 250)
CYAN = (34, 211, 238)
PINK = (244, 114, 182)
CARD_BG = (15, 23, 42, 140)
CARD_BORDER = (59, 130, 246, 100)


def get_font(size, bold=False):
    """Try to load a nice font, fallback to default."""
    font_paths = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSDisplay.ttf",
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/Library/Fonts/Arial.ttf",
    ]
    bold_paths = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSDisplay.ttf",
    ]
    paths = bold_paths if bold else font_paths
    for fp in paths:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size, index=1 if bold and fp.endswith('.ttc') else 0)
            except Exception:
                try:
                    return ImageFont.truetype(fp, size)
                except Exception:
                    continue
    return ImageFont.load_default()


def get_cjk_font(size):
    """Get a font that supports Chinese characters."""
    cjk_paths = [
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
    ]
    for fp in cjk_paths:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                continue
    return get_font(size)


def draw_gradient_bg(img):
    """Draw a beautiful gradient background."""
    draw = ImageDraw.Draw(img)
    for y in range(H):
        ratio = y / H
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * ratio)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * ratio)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * ratio)
        draw.line([(0, y), (W, y)], fill=(r, g, b))


def draw_grid_pattern(overlay):
    """Draw subtle grid lines."""
    draw = ImageDraw.Draw(overlay)
    spacing = 60
    for x in range(0, W, spacing):
        draw.line([(x, 0), (x, H)], fill=(255, 255, 255, 8), width=1)
    for y in range(0, H, spacing):
        draw.line([(0, y), (W, y)], fill=(255, 255, 255, 8), width=1)


def draw_glow_circles(overlay):
    """Draw decorative glow circles."""
    draw = ImageDraw.Draw(overlay)
    circles = [
        (W * 0.8, H * 0.15, 300, (59, 130, 246, 20)),
        (W * 0.2, H * 0.85, 250, (167, 139, 250, 15)),
        (W * 0.1, H * 0.3, 200, (34, 211, 238, 12)),
        (W * 0.9, H * 0.7, 180, (251, 146, 60, 10)),
    ]
    for cx, cy, radius, color in circles:
        for r in range(radius, 0, -2):
            alpha = int(color[3] * (r / radius))
            c = (color[0], color[1], color[2], alpha)
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)


def draw_rounded_rect(draw, xy, radius, fill=None, outline=None, width=1):
    """Draw a rounded rectangle."""
    x0, y0, x1, y1 = xy
    if fill:
        draw.rounded_rectangle(xy, radius=radius, fill=fill)
    if outline:
        draw.rounded_rectangle(xy, radius=radius, outline=outline, width=width)


def draw_card(overlay, x, y, w, h, icon_color, title, items, icon_text=""):
    """Draw a feature card."""
    draw = ImageDraw.Draw(overlay)

    # Card background
    draw_rounded_rect(draw, (x, y, x + w, y + h), radius=16, fill=(255, 255, 255, 18))
    draw_rounded_rect(draw, (x, y, x + w, y + h), radius=16, outline=(255, 255, 255, 40), width=1)

    # Top accent line
    draw.rounded_rectangle((x + 1, y + 1, x + w - 1, y + 4), radius=2,
                           fill=icon_color + (180,) if len(icon_color) == 3 else icon_color)

    # Icon circle
    icon_cx = x + 40
    icon_cy = y + 45
    draw.ellipse([icon_cx - 20, icon_cy - 20, icon_cx + 20, icon_cy + 20],
                 fill=icon_color + (50,) if len(icon_color) == 3 else icon_color)

    # Icon text
    if icon_text:
        f = get_cjk_font(20)
        bbox = f.getbbox(icon_text)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text((icon_cx - tw // 2, icon_cy - th // 2 - 2), icon_text,
                  fill=WHITE, font=f)

    # Title
    title_font = get_font(22, bold=True)
    draw.text((x + 72, y + 28), title, fill=WHITE, font=title_font)

    # Items
    item_font = get_font(15)
    cy = y + 70
    for item in items:
        # Bullet dot
        draw.ellipse([x + 24, cy + 5, x + 30, cy + 11], fill=icon_color + (200,))
        draw.text((x + 40, cy - 2), item, fill=WHITE_70, font=item_font)
        cy += 28

    return cy


def draw_tech_badge(draw, x, y, text, color):
    """Draw a technology badge."""
    font = get_font(14)
    bbox = font.getbbox(text)
    tw = bbox[2] - bbox[0]
    pad = 14
    draw_rounded_rect(draw, (x, y, x + tw + pad * 2, y + 30), radius=15,
                      fill=color + (30,))
    draw_rounded_rect(draw, (x, y, x + tw + pad * 2, y + 30), radius=15,
                      outline=color + (80,), width=1)
    draw.text((x + pad, y + 5), text, fill=color + (220,), font=font)
    return tw + pad * 2 + 10


def draw_stat_number(draw, cx, y, number, label, color):
    """Draw a big stat number."""
    # Number
    num_font = get_font(48, bold=True)
    bbox = num_font.getbbox(number)
    nw = bbox[2] - bbox[0]
    draw.text((cx - nw // 2, y), number, fill=color, font=num_font)

    # Label
    label_font = get_font(14)
    bbox2 = label_font.getbbox(label)
    lw = bbox2[2] - bbox2[0]
    draw.text((cx - lw // 2, y + 55), label, fill=WHITE_50, font=label_font)


def generate_poster():
    # Create base image with gradient
    img = Image.new('RGB', (W, H))
    draw_gradient_bg(img)

    # Create overlay for alpha compositing
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_grid_pattern(overlay)
    draw_glow_circles(overlay)

    # Composite overlay onto base
    img = img.convert('RGBA')
    img = Image.alpha_composite(img, overlay)

    # Now draw all content
    draw_overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(draw_overlay)

    # ============================================================
    # HEADER AREA
    # ============================================================
    y_cursor = 80

    # "OPENCLAW PROJECT" small label
    label_font = get_font(14)
    draw.text((W // 2 - 60, y_cursor), "OPENCLAW  PROJECT", fill=WHITE_50, font=label_font)
    y_cursor += 40

    # Main title: ResumeClaw
    title_font = get_font(72, bold=True)
    title_text = "ResumeClaw"
    bbox = title_font.getbbox(title_text)
    tw = bbox[2] - bbox[0]
    draw.text((W // 2 - tw // 2, y_cursor), title_text, fill=WHITE, font=title_font)
    y_cursor += 95

    # Lobster emoji / icon area
    claw_font = get_cjk_font(40)
    claw_text = "🦞"
    try:
        bbox = claw_font.getbbox(claw_text)
        cw = bbox[2] - bbox[0]
        draw.text((W // 2 - cw // 2, y_cursor), claw_text, fill=WHITE, font=claw_font)
    except Exception:
        pass
    y_cursor += 55

    # Subtitle
    sub_font = get_font(26)
    sub_text = "AI-Powered Career Assistant"
    bbox = sub_font.getbbox(sub_text)
    sw = bbox[2] - bbox[0]
    draw.text((W // 2 - sw // 2, y_cursor), sub_text, fill=ACCENT_LIGHT, font=sub_font)
    y_cursor += 45

    # Tagline
    tag_font = get_font(16)
    tag_text = "Write Resumes  ·  Search Jobs  ·  Match & Rank  ·  Auto Apply  ·  Track Progress"
    bbox = tag_font.getbbox(tag_text)
    tgw = bbox[2] - bbox[0]
    draw.text((W // 2 - tgw // 2, y_cursor), tag_text, fill=WHITE_50, font=tag_font)
    y_cursor += 30

    # Divider line
    y_cursor += 20
    draw.line([(100, y_cursor), (W - 100, y_cursor)], fill=WHITE_15, width=1)
    y_cursor += 30

    # ============================================================
    # STATS ROW
    # ============================================================
    stat_y = y_cursor
    stat_spacing = W // 5

    draw_stat_number(draw, stat_spacing * 1, stat_y, "4", "Job Platforms", ACCENT_LIGHT)
    draw_stat_number(draw, stat_spacing * 2, stat_y, "3", "Resume Templates", ORANGE)
    draw_stat_number(draw, stat_spacing * 3, stat_y, "5", "Match Dimensions", GREEN)
    draw_stat_number(draw, stat_spacing * 4, stat_y, "∞", "Auto Applications", PURPLE)

    y_cursor = stat_y + 100

    # Divider
    draw.line([(100, y_cursor), (W - 100, y_cursor)], fill=WHITE_15, width=1)
    y_cursor += 30

    # ============================================================
    # FEATURE CARDS (2x2 grid)
    # ============================================================
    card_w = 780
    card_h = 220
    card_gap = 30
    card_x_left = (W - card_w * 2 - card_gap) // 2
    card_x_right = card_x_left + card_w + card_gap

    # Card 1: Resume Writer
    draw_card(draw_overlay, card_x_left, y_cursor, card_w, card_h,
              ACCENT, "Resume Writer", [
                  "Conversational step-by-step guidance",
                  "3 professional templates (Modern/Minimal/Classic)",
                  "Export to DOCX / HTML / PDF",
                  "Auto-open in WPS Office",
              ], "📝")

    # Card 2: Job Search
    draw_card(draw_overlay, card_x_right, y_cursor, card_w, card_h,
              ORANGE, "Job Search (MCP)", [
                  "LinkedIn · Indeed · Google Jobs · JobStreet",
                  "Southeast Asia: MY, SG, ID, PH, HK",
                  "All via HTTP fetch — no browser needed",
                  "Real-time results from 4 platforms",
              ], "🔍")

    y_cursor += card_h + card_gap

    # Card 3: Smart Matching
    draw_card(draw_overlay, card_x_left, y_cursor, card_w, card_h,
              GREEN, "Smart Job Matching", [
                  "Skills 35% · Role 25% · Location 15%",
                  "Experience 15% · Salary 10%",
                  "AI-powered scoring & ranking",
                  "Personalized recommendations",
              ], "🎯")

    # Card 4: Auto Apply
    draw_card(draw_overlay, card_x_right, y_cursor, card_w, card_h,
              PURPLE, "Auto Job Application", [
                  "peekaboo macOS UI automation",
                  "Works with Safari, Chrome, any browser",
                  "See → Click → Type intelligent loop",
                  "Screenshot every step for safety",
              ], "🚀")

    y_cursor += card_h + card_gap + 10

    # ============================================================
    # ARCHITECTURE / PIPELINE
    # ============================================================
    # Section title
    section_font = get_font(24, bold=True)
    draw.text((W // 2 - 100, y_cursor), "How It Works", fill=WHITE, font=section_font)
    y_cursor += 50

    # Pipeline steps
    pipeline_steps = [
        ("1", "Chat", "via Lark", ACCENT),
        ("2", "Resume", "AI Writer", ORANGE),
        ("3", "Search", "4 Platforms", GREEN),
        ("4", "Match", "5D Scoring", CYAN),
        ("5", "Apply", "Auto Submit", PURPLE),
        ("6", "Track", "Log & Report", PINK),
    ]

    step_w = 200
    total_w = len(pipeline_steps) * step_w
    start_x = (W - total_w) // 2

    for i, (num, title, subtitle, color) in enumerate(pipeline_steps):
        cx = start_x + i * step_w + step_w // 2
        cy = y_cursor + 40

        # Circle
        draw.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=color + (40,))
        draw.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=color + (150,), width=2)

        # Number
        num_font = get_font(24, bold=True)
        bbox = num_font.getbbox(num)
        nw = bbox[2] - bbox[0]
        draw.text((cx - nw // 2, cy - 14), num, fill=color, font=num_font)

        # Arrow (except last)
        if i < len(pipeline_steps) - 1:
            arrow_x = cx + 35
            draw.line([(arrow_x, cy), (arrow_x + step_w - 70, cy)],
                      fill=WHITE_30, width=2)
            # Arrow head
            ax = arrow_x + step_w - 70
            draw.polygon([(ax, cy - 5), (ax + 8, cy), (ax, cy + 5)], fill=WHITE_30)

        # Labels
        t_font = get_font(16, bold=True)
        bbox = t_font.getbbox(title)
        tw2 = bbox[2] - bbox[0]
        draw.text((cx - tw2 // 2, cy + 40), title, fill=WHITE, font=t_font)

        s_font = get_font(13)
        bbox = s_font.getbbox(subtitle)
        sw2 = bbox[2] - bbox[0]
        draw.text((cx - sw2 // 2, cy + 62), subtitle, fill=WHITE_50, font=s_font)

    y_cursor += 140

    # ============================================================
    # TECH STACK BADGES
    # ============================================================
    y_cursor += 20
    draw.line([(100, y_cursor), (W - 100, y_cursor)], fill=WHITE_15, width=1)
    y_cursor += 25

    section_font2 = get_font(20, bold=True)
    draw.text((W // 2 - 70, y_cursor), "Tech Stack", fill=WHITE_70, font=section_font2)
    y_cursor += 40

    techs = [
        ("OpenClaw", ACCENT),
        ("GPT-5", ORANGE),
        ("Node.js", GREEN),
        ("MCP Protocol", CYAN),
        ("Python", PURPLE),
        ("peekaboo", PINK),
        ("Lark", ACCENT_LIGHT),
        ("JobStreet", ORANGE),
        ("python-docx", GREEN),
        ("mcporter", CYAN),
    ]

    # Center the badges
    badge_font = get_font(14)
    total_badge_w = 0
    badge_widths = []
    for text, _ in techs:
        bbox = badge_font.getbbox(text)
        bw = bbox[2] - bbox[0] + 28 + 10
        badge_widths.append(bw)
        total_badge_w += bw

    # Two rows
    row1 = techs[:5]
    row2 = techs[5:]
    for row_idx, row in enumerate([row1, row2]):
        row_w = sum(badge_widths[row_idx * 5:(row_idx + 1) * 5])
        bx = (W - row_w) // 2
        for j, (text, color) in enumerate(row):
            idx = row_idx * 5 + j
            bw = draw_tech_badge(draw, bx, y_cursor, text, color)
            bx += badge_widths[idx]
        y_cursor += 42

    # ============================================================
    # LARK INTEGRATION HIGHLIGHT
    # ============================================================
    y_cursor += 20

    # Highlight box
    box_w = 700
    box_h = 100
    box_x = (W - box_w) // 2
    draw_rounded_rect(draw, (box_x, y_cursor, box_x + box_w, y_cursor + box_h),
                      radius=16, fill=(59, 130, 246, 25))
    draw_rounded_rect(draw, (box_x, y_cursor, box_x + box_w, y_cursor + box_h),
                      radius=16, outline=(59, 130, 246, 80), width=1)

    mobile_font = get_cjk_font(18)
    draw.text((box_x + 30, y_cursor + 15),
              "📱  Mobile Access via Lark International",
              fill=WHITE, font=get_font(18, bold=True))
    draw.text((box_x + 30, y_cursor + 48),
              "Chat with Claw on your phone · Full career pipeline in your pocket",
              fill=WHITE_50, font=get_font(14))
    draw.text((box_x + 30, y_cursor + 72),
              "WebSocket real-time connection · Works anywhere",
              fill=WHITE_30, font=get_font(13))

    y_cursor += box_h + 30

    # ============================================================
    # KEY HIGHLIGHTS
    # ============================================================
    highlights = [
        ("✅  No Chrome Dependency", "All job searching via HTTP fetch"),
        ("✅  Any Browser Support", "Safari, Chrome, Edge, Arc via peekaboo"),
        ("✅  5 Region JobStreet", "Malaysia, Singapore, Indonesia, Philippines, HK"),
        ("✅  Full Safety Controls", "User confirms every application before submit"),
    ]

    hl_w = 380
    hl_gap = 20
    hl_start_x = (W - hl_w * 2 - hl_gap * 2) // 2
    for i, (title, desc) in enumerate(highlights):
        col = i % 2
        row = i // 2
        hx = hl_start_x + col * (hl_w + hl_gap)
        hy = y_cursor + row * 55
        try:
            draw.text((hx, hy), title, fill=GREEN, font=get_cjk_font(15))
        except Exception:
            draw.text((hx, hy), title, fill=GREEN, font=get_font(15))
        draw.text((hx + 20, hy + 22), desc, fill=WHITE_50, font=get_font(12))

    y_cursor += 140

    # ============================================================
    # FOOTER
    # ============================================================
    draw.line([(100, y_cursor), (W - 100, y_cursor)], fill=WHITE_15, width=1)
    y_cursor += 20

    footer_font = get_font(14)
    cjk_footer = get_cjk_font(14)
    footer_text = "Built with OpenClaw  ·  Powered by GPT-5  ·  2026"
    bbox = footer_font.getbbox(footer_text)
    fw = bbox[2] - bbox[0]
    draw.text((W // 2 - fw // 2, y_cursor), footer_text, fill=WHITE_30, font=footer_font)
    y_cursor += 28

    bot_text = "Bot Name: Claw 🦞  ·  Agent Framework Competition Entry"
    bbox = footer_font.getbbox(bot_text)
    bw2 = bbox[2] - bbox[0]
    draw.text((W // 2 - bw2 // 2, y_cursor), bot_text, fill=WHITE_15, font=footer_font)

    # Composite final
    img = Image.alpha_composite(img, draw_overlay)
    img = img.convert('RGB')

    # Save
    filepath = os.path.join(OUTPUT_DIR, "ResumeClaw_Poster.png")
    img.save(filepath, "PNG", quality=95)
    print(f"Poster saved: {filepath}")

    # Also save a smaller version for sharing
    small = img.resize((877, 1240), Image.LANCZOS)
    small_path = os.path.join(OUTPUT_DIR, "ResumeClaw_Poster_small.png")
    small.save(small_path, "PNG", quality=90)
    print(f"Small version: {small_path}")

    return filepath


if __name__ == "__main__":
    path = generate_poster()
    import subprocess
    subprocess.run(["open", path])
    print("Opened poster")
