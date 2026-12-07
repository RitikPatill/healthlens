"""
Generates assets/demo.gif — an animated walkthrough of the upload-to-insight flow.
Run once:  python assets/make_demo.py
Replace with a real screen recording when possible.
"""
from PIL import Image, ImageDraw, ImageFont
import os

W, H = 800, 480
BG       = (245, 245, 245)
WHITE    = (255, 255, 255)
BLUE     = (59, 130, 246)
BLUE_LT  = (239, 246, 255)
AMBER    = (251, 191, 36)
AMBER_DK = (120, 53, 15)
GRAY     = (100, 100, 100)
GRAY_LT  = (220, 220, 220)
GREEN    = (34, 197, 94)
RED      = (239, 68, 68)
TEXT     = (34, 34, 34)
DASHED   = (170, 170, 170)

def font(size=14, bold=False):
    try:
        name = "arialbd.ttf" if bold else "arial.ttf"
        return ImageFont.truetype(name, size)
    except Exception:
        return ImageFont.load_default()

def disclaimer(draw):
    draw.rectangle([0, 0, W, 36], fill=AMBER)
    draw.text((W // 2, 18), "⚠ Not medical advice — for personal exploration only",
              fill=AMBER_DK, font=font(13), anchor="mm")

def header(draw):
    draw.text((40, 50), "HealthLens", fill=TEXT, font=font(28, bold=True))
    draw.text((40, 84), "Drop your Apple Health export.xml or a Garmin/Fitbit CSV to get AI-powered insights.",
              fill=GRAY, font=font(12))

def frame_dropzone(highlight=False):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    disclaimer(d)
    header(d)
    bx, by, bw, bh = 40, 110, W - 80, 180
    border_col = BLUE if highlight else DASHED
    bg_col     = BLUE_LT if highlight else WHITE
    d.rectangle([bx, by, bx + bw, by + bh], fill=bg_col, outline=border_col, width=2)
    # dashed effect — just draw the solid border above; real dashes need more work
    cy = by + bh // 2
    d.text((W // 2, cy - 18), "Drag & drop your file here, or click to browse",
           fill=GRAY, font=font(13), anchor="mm")
    btn_x, btn_y, btn_w, btn_h = W // 2 - 60, cy + 4, 120, 36
    d.rounded_rectangle([btn_x, btn_y, btn_x + btn_w, btn_y + btn_h],
                         radius=6, fill=BLUE)
    d.text((btn_x + btn_w // 2, btn_y + btn_h // 2), "Choose File",
           fill=WHITE, font=font(13, bold=True), anchor="mm")
    d.text((W // 2, by + bh - 20), "Accepts: Apple Health export.xml, Garmin/Fitbit CSV",
           fill=(150, 150, 150), font=font(11), anchor="mm")
    return img

def frame_spinner(pct):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    disclaimer(d)
    header(d)
    # progress bar
    bar_x, bar_y, bar_w, bar_h = 200, 220, 400, 10
    d.rounded_rectangle([bar_x, bar_y, bar_x + bar_w, bar_y + bar_h], radius=5, fill=GRAY_LT)
    d.rounded_rectangle([bar_x, bar_y, bar_x + int(bar_w * pct), bar_y + bar_h], radius=5, fill=BLUE)
    d.text((W // 2, 260), "Analysing your data…", fill=GRAY, font=font(14), anchor="mm")
    d.text((W // 2, 285), f"{int(pct * 100)}%", fill=GRAY, font=font(12), anchor="mm")
    return img

def _bar(d, x, y, w, h, pct, color):
    d.rectangle([x, y, x + w, y + h], fill=GRAY_LT, outline=GRAY_LT)
    filled = int(h * pct)
    d.rectangle([x, y + h - filled, x + w, y + h], fill=color)

def frame_charts():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    disclaimer(d)
    header(d)

    # Card 1 — Steps (bar chart mock)
    cx, cy = 40, 115
    d.rounded_rectangle([cx, cy, cx + 340, cy + 150], radius=8, fill=WHITE)
    d.text((cx + 12, cy + 10), "Daily Steps — last 30 days", fill=TEXT, font=font(12, bold=True))
    bars = [0.6, 0.75, 0.5, 0.9, 0.8, 0.65, 0.7,
            0.55, 0.85, 0.72, 0.6, 0.78, 0.9, 0.5]
    bw = 18
    for i, v in enumerate(bars):
        _bar(d, cx + 12 + i * (bw + 2), cy + 30, bw, 100, v, BLUE)

    # Card 2 — Resting HR (line mock)
    cx2, cy2 = 400, 115
    d.rounded_rectangle([cx2, cy2, cx2 + 360, cy2 + 150], radius=8, fill=WHITE)
    d.text((cx2 + 12, cy2 + 10), "Resting HR (bpm)", fill=TEXT, font=font(12, bold=True))
    pts_hr = [62, 61, 63, 60, 58, 59, 61, 60, 59, 57, 58, 60, 61, 59, 58]
    min_hr, max_hr = min(pts_hr), max(pts_hr)
    def scale(v):
        return cy2 + 130 - int((v - min_hr) / max(max_hr - min_hr, 1) * 90)
    for i in range(len(pts_hr) - 1):
        x1 = cx2 + 12 + i * 23
        x2 = cx2 + 12 + (i + 1) * 23
        d.line([(x1, scale(pts_hr[i])), (x2, scale(pts_hr[i+1]))], fill=RED, width=2)

    # AI insights panel
    px, py = 40, 280
    d.rounded_rectangle([px, py, px + 720, py + 160], radius=8, fill=WHITE)
    d.text((px + 12, py + 10), "AI Insights", fill=TEXT, font=font(13, bold=True))
    lines = [
        "Your average daily step count is 8 420 — 12 % above last month's baseline.",
        "Resting HR trend: ↓ 4 bpm over 30 days, consistent with improved cardiovascular fitness.",
        "Sleep efficiency averaged 84 %. Two anomaly nights (Mon 18, Fri 22) show elevated HR",
        "  suggesting possible disturbance — consider checking those evenings in your journal.",
        "Overall: positive trajectory. Keep up the consistency!",
    ]
    for i, line in enumerate(lines):
        d.text((px + 12, py + 32 + i * 22), line, fill=GRAY, font=font(11))
    return img


def build_frames():
    frames = []
    durations = []

    # 1. Idle drop-zone (1.5 s)
    for _ in range(3):
        frames.append(frame_dropzone(highlight=False))
        durations.append(500)

    # 2. Hover / drag-over highlight (0.8 s)
    for _ in range(2):
        frames.append(frame_dropzone(highlight=True))
        durations.append(400)

    # 3. Spinner 0 → 100 % (2 s, 10 steps)
    for step in range(11):
        frames.append(frame_spinner(step / 10))
        durations.append(200)

    # 4. Charts + insights (3 s)
    for _ in range(6):
        frames.append(frame_charts())
        durations.append(500)

    return frames, durations


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "demo.gif")
    frames, durations = build_frames()
    frames[0].save(
        out,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=False,
    )
    print(f"Saved {out}  ({os.path.getsize(out):,} bytes, {len(frames)} frames)")
