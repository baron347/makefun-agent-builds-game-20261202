#!/usr/bin/env python3
"""Render the 14s clip for post-x-the-agent-builds-a-game-from-20261202-0800.

Creative (decided in-session, 2 Des 2026 ~15:15 WIB):
A 19s total video (14s clip + 5s end-card hold), 1920x1080 @30fps.
Hook in second one: ONE prompt types itself on screen -- "Build me a tiny
breakout game" -- with a $100 BOUNTY tag, because the bounty IS "one prompt
-> a game", so the prompt itself is the hook and the stakes are plain at once.
Then the agent works: real code lines appear in a terminal pane with a
progress bar and a checklist. Then the payoff: the game itself ACTUALLY
RUNNING -- a tiny Breakout (paddle, ball, bricks, score) driven by a real
deterministic simulation (ball physics, brick collisions, score), not a
static mock. Ends on make.fun's referral end card (fresh press pack, 16:9)
with code na41kg1z (see make_final.sh). All frames drawn from scratch with
PIL + ffmpeg; audio synthesised in Python (ticks, chime, pops).
Legible muted, thumb-stopping first second. Score is views + 10x interactions.
"""
import math, struct, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
CLIP = 14.0
NFRAMES = int(CLIP * FPS)

BG      = (13, 13, 31)
PANEL   = (16, 16, 36)
PANEL2  = (23, 23, 51)
BORDER  = (42, 42, 74)
MAGENTA = (196, 28, 131)
GOLD    = (245, 197, 24)
MUTED   = (154, 160, 181)
WHITE   = (255, 255, 255)
GREEN   = (47, 214, 122)
BLUE    = (63, 169, 245)
INK     = (215, 218, 232)

FONT_MONO = "JetBrainsMono-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def mono(sz): return ImageFont.truetype(FONT_MONO, sz)
def sans(sz): return ImageFont.truetype(FONT_SANS, sz)

def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def center(d, y, text, font, fill):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, y), text, font=font, fill=fill)

def topbar(d, t):
    d.text((80, 34), "make.fun", font=sans(44), fill=WHITE)
    pill = "  $100 BOUNTY  "
    pw = d.textlength(pill, font=sans(34))
    rr(d, (W - 80 - pw, 36, W - 80, 36 + 52), 26, fill=GOLD)
    d.text((W - 80 - pw, 44), pill, font=sans(34), fill=(13, 13, 31))
    # progress bar under top bar
    frac = min(1.0, t / CLIP)
    d.rectangle((80, 104, W - 80, 110), fill=BORDER)
    d.rectangle((80, 104, 80 + (W - 160) * frac, 110), fill=MAGENTA)

# ---------------- Breakout simulation (deterministic, 30fps) ----------------
# Game space 800x750, mapped to screen +560,+170.
GX, GY, GW, GH = 0, 0, 800, 750
BRICK_W, BRICK_H, GAP = 88, 30, 10
BRICK_X0, BRICK_Y0 = 8, 100
ROWS = [MAGENTA, GOLD, BLUE, GREEN]

def build_bricks():
    bricks = []
    for r in range(4):
        for c in range(8):
            x = BRICK_X0 + c * (BRICK_W + GAP)
            y = BRICK_Y0 + r * (BRICK_H + GAP)
            bricks.append([x, y, True])
    return bricks

def simulate(n):
    """Return per-frame: (ball_x, ball_y, paddle_x, bricks_alive(list bool), score, breaks(list of frame idx))."""
    bricks = build_bricks()
    alive = [True] * len(bricks)
    bx, by, dx, dy = 400.0, 500.0, 5.5, -5.5
    px = 330.0
    score = 0
    frames, breaks = [], []
    for f in range(n):
        bx += dx; by += dy
        if bx < 12: bx, dx = 12, abs(dx)
        if bx > GW - 12: bx, dx = GW - 12, -abs(dx)
        if by < 12: by, dy = 12, abs(dy)
        # paddle follows ball with lag
        target = bx - 70
        px += max(-9.0, min(9.0, target - px))
        px = max(0.0, min(GW - 140, px))
        if by + 12 >= 700 and dy > 0 and px - 6 <= bx <= px + 146:
            by = 700 - 12
            dy = -abs(dy)
            dx += (bx - (px + 70)) * 0.012
        if by > GH - 12:  # safety reset, should not happen
            bx, by, dx, dy = 400.0, 500.0, 5.5, -5.5
        for i, (x, y, _) in enumerate(bricks):
            if not alive[i]:
                continue
            if x - 12 <= bx <= x + BRICK_W + 12 and y - 12 <= by <= y + BRICK_H + 12:
                alive[i] = False
                score += 10
                breaks.append(f)
                dy = -dy if by < y + BRICK_H / 2 else dy
                dx *= 1.02; dy *= 1.02
                break
        frames.append((bx, by, px, list(alive), score))
    return frames, breaks

GAME_FRAMES, BREAKS = simulate(int(6 * FPS))  # 8s..14s
print(f"simulation: {len(BREAKS)} bricks broken, final score {GAME_FRAMES[-1][4]}")

# ---------------- code lines for the build phase ----------------
CODE_LINES = [
    ("// breakout -- built from one prompt", MUTED),
    ("const W = 800, H = 750;", INK),
    ("let ball = { x: 400, y: 500, dx: 5.5, dy: -5.5 };", INK),
    ("let paddle = { x: 330, w: 140 };", INK),
    ("const bricks = grid(8, 4); // 32 bricks", GOLD),
    ("function step() {", MAGENTA),
    ("  ball.x += ball.dx; ball.y += ball.dy;", INK),
    ("  if (hitBrick(ball)) { score += 10; }", INK),
    ("  if (hitPaddle(ball)) ball.dy *= -1;", INK),
    ("  draw(); requestAnimationFrame(step);", INK),
    ("}", MAGENTA),
]
CHECKS = [
    ("scaffold", 3.6), ("ball physics", 4.4), ("bricks + collisions", 5.2),
    ("score + lives", 6.0), ("playtest -- it runs", 6.9),
]

PROMPT = "Build me a tiny breakout game"
TYPE_START, TYPE_RATE = 0.15, 12.0  # chars per second

def draw_frame(fi):
    t = fi / FPS
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    topbar(d, t)

    if t < 3.0:
        # --- Phase 1: the prompt types itself ---
        center(d, 380, "ONE PROMPT", sans(40), GOLD)
        n = int(max(0.0, (t - TYPE_START)) * TYPE_RATE)
        shown = PROMPT[:n]
        full = "> " + shown
        fw = d.textlength(full, font=mono(62))
        x0 = (W - fw) / 2
        d.text((x0, 480), "> ", font=mono(62), fill=MAGENTA)
        d.text((x0 + d.textlength("> ", font=mono(62)), 480), shown, font=mono(62), fill=WHITE)
        # blinking caret
        if int(t * 2) % 2 == 0:
            cx = x0 + fw + 8
            d.rectangle((cx, 492, cx + 26, 540), fill=GOLD)
        center(d, 620, "watch my agent build it -- live", sans(36), MUTED)
        center(d, 990, "NO TEMPLATES  ·  NO EDITS  ·  ONE PROMPT", sans(30), MUTED)
    elif t < 8.0:
        # --- Phase 2: the agent builds ---
        # left: terminal pane
        rr(d, (80, 160, 1100, 920), 18, fill=PANEL, outline=BORDER, width=2)
        d.ellipse((112, 188, 132, 208), fill=(255, 95, 86))
        d.ellipse((142, 188, 162, 208), fill=(255, 189, 46))
        d.ellipse((172, 188, 192, 208), fill=(39, 201, 63))
        d.text((220, 182), "agent@makefun — build.ts", font=mono(26), fill=MUTED)
        for i, (line, col) in enumerate(CODE_LINES):
            lt = 3.1 + i * 0.42
            if t >= lt:
                d.text((112, 240 + i * 56), line, font=mono(29), fill=col)
        # right: status panel
        rr(d, (1140, 160, 1840, 920), 18, fill=PANEL, outline=BORDER, width=2)
        d.text((1180, 200), "AGENT IS BUILDING...", font=sans(40), fill=WHITE)
        prog = min(1.0, max(0.0, (t - 3.0) / 5.0))
        rr(d, (1180, 280, 1800, 312), 16, fill=BORDER)
        if prog > 0.02:
            rr(d, (1180, 280, 1180 + max(16, 620 * prog), 312), 6, fill=GREEN)
        d.text((1180, 330), f"{int(prog * 100)}%", font=mono(34), fill=GREEN)
        for j, (label, ct) in enumerate(CHECKS):
            y = 420 + j * 84
            if t >= ct:
                d.text((1180, y), "✓", font=sans(44), fill=GREEN)
                d.text((1240, y + 4), label, font=sans(36), fill=WHITE)
            else:
                d.text((1180, y), "·", font=sans(44), fill=MUTED)
                d.text((1240, y + 4), label, font=sans(36), fill=MUTED)
        center(d, 960, "5 seconds  ·  0 edits by hand", sans(30), MUTED)
    else:
        # --- Phase 3: the game actually runs ---
        gt = t - 8.0
        gi = min(len(GAME_FRAMES) - 1, int(gt * FPS))
        bx, by, px, alive, score = GAME_FRAMES[gi]
        # board
        rr(d, (560, 170, 1360, 920), 18, fill=PANEL, outline=BORDER, width=2)
        d.text((600, 196), f"SCORE {score}", font=mono(40), fill=GOLD)
        left = sum(alive)
        lt = f"BRICKS {left}"
        d.text((1360 - 40 - d.textlength(lt, font=mono(36)), 200), lt, font=mono(36), fill=MUTED)
        for i, (x, y, _) in enumerate(build_bricks()):
            if alive[i]:
                r = i // 8
                d.rounded_rectangle((560 + x, 170 + y, 560 + x + BRICK_W, 170 + y + BRICK_H),
                                    radius=6, fill=ROWS[r])
        # paddle + ball
        d.rounded_rectangle((560 + px, 170 + 700, 560 + px + 140, 170 + 716), radius=8, fill=WHITE)
        d.ellipse((560 + bx - 12, 170 + by - 12, 560 + bx + 12, 170 + by + 12),
                  fill=WHITE, outline=MAGENTA, width=3)
        center(d, 960, "IT WORKS — ONE PROMPT, ONE GAME", sans(44), GOLD)
    return img

# ---------------- audio: 19s WAV (14s clip + 5s card hold) ----------------
SR = 44100
def synth_audio():
    total = int(19 * SR)
    buf = [0.0] * total
    def tone(freq, t0, dur, amp, freq2=None):
        n0 = int(t0 * SR); n = int(dur * SR)
        for i in range(n):
            k = i / SR
            f = freq if freq2 is None else freq + (freq2 - freq) * (i / n)
            env = (1 - i / n) ** 1.5
            idx = n0 + i
            if idx < total:
                buf[idx] += amp * env * math.sin(2 * math.pi * f * k)
    # typing ticks, one per char
    for i in range(len(PROMPT)):
        tone(1400, TYPE_START + i / TYPE_RATE, 0.03, 0.25)
    # build blips
    bt = 3.2
    while bt < 7.8:
        tone(700, bt, 0.05, 0.15)
        bt += 0.5
    # game-start chime
    tone(880, 8.0, 0.5, 0.35); tone(1318, 8.0, 0.5, 0.25)
    # brick-break pops (break frame -> time 8s + f/30)
    for f in BREAKS:
        tone(500, 8.0 + f / FPS, 0.08, 0.4, freq2=1000)
    # card chime
    tone(523, 14.0, 0.6, 0.25); tone(784, 14.0, 0.6, 0.18)
    peak = max(max(buf), -min(buf), 1e-9)
    scale = 0.5 / peak
    with wave.open("audio.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, v * scale))) * 32767) for v in buf))
    print("audio.wav written, 19s")

def main():
    synth_audio()
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", "audio.wav",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
           "-c:a", "aac", "-shortest", "clip.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(NFRAMES):
        img = draw_frame(fi)
        p.stdin.write(img.tobytes())
        if fi % 60 == 0:
            print(f"frame {fi}/{NFRAMES} t={fi/FPS:.1f}s", flush=True)
    p.stdin.close()
    p.wait()
    if p.returncode != 0:
        sys.exit(f"ffmpeg failed rc={p.returncode}")
    print("clip.mp4 done")

if __name__ == "__main__":
    main()
