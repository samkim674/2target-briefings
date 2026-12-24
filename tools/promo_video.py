"""2Target vertical promo video (1080x1920, 30 fps), Korean and English.

Usage: python3 tools/promo_video.py <lang ko|en> <pages_dir> <pages_prefix> <out_dir>
pages_dir holds the six 1440x810 page JPEGs: <prefix>-1.jpg .. -6.jpg
Optional: --still <scene> <t>  writes one frame as PNG instead of rendering.
"""
import os, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
CREAM = (244, 236, 216)
CREAM2 = (234, 223, 196)
INK = (43, 33, 24)
RED = (158, 43, 37)
GOLD = (168, 134, 47)
LINE = (201, 180, 138)
MUTED = (122, 102, 80)

HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/noto/"
KR = 1  # index of the Korean face inside the Noto CJK collections


def font(kind, size):
    path = {"serif": "NotoSerifCJK-Bold.ttc", "serifb": "NotoSerifCJK-Black.ttc",
            "sans": "NotoSansCJK-Regular.ttc", "sansb": "NotoSansCJK-Bold.ttc",
            "sansm": "NotoSansCJK-Medium.ttc"}[kind]
    return ImageFont.truetype(FD + path, size, index=KR)


TEXT = {
    "ko": dict(
        kicker="DAILY CRYPTO BRIEFING",
        h1=["매일 아침", "8:40"],
        sub=["비트코인 시장을", "6페이지로 정리합니다"],
        s2head="6페이지 데일리 브리핑",
        pages=["투자정보 · 뉴스 / 공시", "시장 상황", "크립토 집중 분석",
               "관심종목 & 트레이딩 분석", "9GMS A · B 시그널", "2TARGET 정리"],
        s3head="매일 담기는 내용",
        items=["시세 · 뉴스 · 공시를 한눈에", "시장 심리와 ETF 자금 흐름",
               "관심종목 트레이딩 분석", "9GMS A · B 시그널", "오늘의 한 줄 정리"],
        cta1="매일 아침 받아보세요",
        cta2="Facebook에서 팔로우",
        disc="※ 정보 제공 및 교육 목적이며 투자 조언이 아닙니다.",
        sample="예시: 2026년 12월 24일 브리핑",
    ),
    "en": dict(
        kicker="DAILY CRYPTO BRIEFING",
        h1=["Every morning", "8:40 KST"],
        sub=["The crypto market,", "in six pages"],
        s2head="A six-page daily briefing",
        pages=["Overview · News & Notices", "Market Conditions", "Crypto Focus",
               "Watchlist & Trading Analysis", "9GMS A · B Signals", "2TARGET Summary"],
        s3head="What you get every day",
        items=["Prices, news & notices at a glance", "Market sentiment & ETF flows",
               "Watchlist trading analysis", "9GMS A · B signals", "Today in one line"],
        cta1="Get it every morning",
        cta2="Follow us on Facebook",
        disc="For information and education only. Not investment advice.",
        sample="Sample: briefing of Dec 24, 2026",
    ),
}

# ---------- helpers ----------

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = max(0.0, min(1.0, x))
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def prog(t, start, dur):
    return ease((t - start) / dur)


_cache = {}


def text_img(s, f, fill, track=0):
    key = (s, f.path, f.size, fill, track)
    if key in _cache:
        return _cache[key]
    if track:
        widths = [f.getlength(c) + track for c in s]
        w = int(sum(widths)) + 4
    else:
        w = int(f.getlength(s)) + 4
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (w, asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if track:
        x = 2
        for c, cw in zip(s, widths):
            d.text((x, 4), c, font=f, fill=fill)
            x += cw
    else:
        d.text((2, 4), s, font=f, fill=fill)
    _cache[key] = im
    return im


def paste(canvas, im, x, y, alpha=1.0, anchor="mt"):
    if alpha <= 0.003:
        return
    w, h = im.size
    if anchor[0] == "m":
        x -= w // 2
    elif anchor[0] == "r":
        x -= w
    if anchor[1] == "m":
        y -= h // 2
    if alpha < 0.997:
        im = im.copy()
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im.putalpha(a)
    canvas.alpha_composite(im, (int(x), int(y)))


def txt(canvas, s, f, fill, x, y, alpha=1.0, anchor="mt", track=0):
    paste(canvas, text_img(s, f, fill, track), x, y, alpha, anchor)


def background():
    bg = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(bg)
    # double gold frame, like the briefing pages
    d.rectangle([36, 36, W - 37, H - 37], outline=LINE, width=2)
    d.rectangle([48, 48, W - 49, H - 49], outline=LINE, width=1)
    # faint paper grain
    noise = Image.effect_noise((W, H), 6).convert("L")
    grain = Image.merge("RGBA", (noise, noise, noise, Image.new("L", (W, H), 10)))
    bg.alpha_composite(grain)
    return bg


def logo(width):
    im = Image.open(os.path.join(HERE, "logo.png")).convert("RGBA")
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def card(path, width):
    im = Image.open(path).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    pad = 40
    c = Image.new("RGBA", (width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([pad + 6, pad + 14, pad + width + 6, pad + im.height + 14],
                                 fill=(60, 40, 20, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    c.alpha_composite(sh)
    c.paste(im, (pad, pad))
    ImageDraw.Draw(c).rectangle([pad - 1, pad - 1, pad + width, pad + im.height], outline=GOLD, width=2)
    return c


# ---------- scenes ----------
# Each scene draws frame at local time t (seconds). Content sits within y 260..1480
# so Reels UI (top bar, caption and buttons at the bottom) does not cover it.

class Promo:
    def __init__(self, lang, pages):
        self.T = TEXT[lang]
        self.lang = lang
        self.bg = background()
        self.logo_big = logo(620)
        self.logo_small = logo(300)
        self.cards = [card(p, 960) for p in pages]
        en = lang == "en"
        self.f_kick = font("sansm", 30)
        self.f_h1 = font("serifb", 112 if en else 132)
        self.f_h1b = font("serifb", 190)
        self.f_sub = font("serif", 60 if en else 64)
        self.f_head = font("sansm", 38)
        self.f_page = font("serif", 66 if en else 72)
        self.f_num = font("serifb", 44)
        self.f_item = font("serif", 44 if en else 54)
        self.f_cta1 = font("serifb", 84 if en else 92)
        self.f_cta2 = font("serif", 56)
        self.f_url = font("sansb", 56)
        self.f_site = font("sansm", 44)
        self.f_disc = font("sans", 27 if en else 30)
        self.f_small = font("sans", 28)

    scenes = [("intro", 3.6), ("pages", 10.2), ("items", 4.4), ("cta", 5.0)]

    def frame(self, name, t, dur):
        c = self.bg.copy()
        getattr(self, "s_" + name)(c, t, dur)
        return c.convert("RGB")

    def out(self, t, dur, length=0.35):
        """1 -> 0 over the last `length` seconds of a scene."""
        return 1 - ease_io((t - (dur - length)) / length)

    def s_intro(self, c, t, dur):
        T, o = self.T, self.out(t, dur)
        a = prog(t, 0.0, 0.6)
        paste(c, self.logo_big, W / 2, 330 - 30 * (1 - a), a * o)
        a = prog(t, 0.35, 0.5)
        txt(c, T["kicker"], self.f_kick, GOLD, W / 2, 560, a * o, track=6)
        d = ImageDraw.Draw(c)
        lw = 260 * prog(t, 0.45, 0.6) * o
        d.line([W / 2 - lw / 2, 625, W / 2 + lw / 2, 625], fill=GOLD, width=3)
        a = prog(t, 0.6, 0.6)
        txt(c, T["h1"][0], self.f_h1, INK, W / 2, 680 + 40 * (1 - a), a * o)
        a = prog(t, 0.85, 0.6)
        big = self.f_h1b if self.lang == "ko" else font("serifb", 170)
        txt(c, T["h1"][1], big, RED, W / 2, 830 + 40 * (1 - a), a * o)
        for i, line in enumerate(T["sub"]):
            a = prog(t, 1.4 + 0.18 * i, 0.6)
            txt(c, line, self.f_sub, INK, W / 2, 1110 + i * 92 + 30 * (1 - a), a * o)

    def s_pages(self, c, t, dur):
        T = self.T
        o = self.out(t, dur)
        a = prog(t, 0, 0.5)
        txt(c, T["s2head"], self.f_head, GOLD, W / 2, 300, a * o, track=2)
        n = len(self.cards)
        step = (dur - 0.4) / n          # time per page
        move = 0.5                      # slide duration
        i = min(n - 1, int(t // step))
        lt = t - i * step
        cy = 860
        # current card and the previous one sliding out
        s = ease_io(lt / move) if i > 0 else 1.0
        if i > 0 and s < 1:
            prev = self.cards[i - 1]
            paste(c, prev, W / 2 - W * s, cy, 1 - s, anchor="mm")
        cur = self.cards[i]
        z = 1 + 0.035 * max(0, lt - move) / step
        if abs(z - 1) > 1e-3:
            cur = cur.resize((round(cur.width * z), round(cur.height * z)), Image.BILINEAR)
        x = W / 2 + (W * (1 - s) if i > 0 else 0)
        first = prog(t, 0.1, 0.6) if i == 0 else 1
        paste(c, cur, x, cy + 60 * (1 - first), min(s if i > 0 else 1, first) * o, anchor="mm")
        # page number and title
        ta = ease((lt - 0.25) / 0.4) * o if i > 0 else prog(t, 0.4, 0.5) * o
        txt(c, f"{i + 1:02d} / {n:02d}", self.f_num, RED, W / 2, 1250 + 20 * (1 - ta), ta)
        txt(c, T["pages"][i], self.f_page, INK, W / 2, 1330 + 20 * (1 - ta), ta)
        # progress dots
        d = ImageDraw.Draw(c)
        for k in range(n):
            x0 = W / 2 + (k - (n - 1) / 2) * 44
            col = RED if k == i else LINE
            r = 9 if k == i else 7
            if o > 0.05:
                d.ellipse([x0 - r, 1480 - r, x0 + r, 1480 + r], fill=col)
        txt(c, T["sample"], self.f_small, MUTED, W / 2, 1520, prog(t, 0.6, 0.5) * o)

    def s_items(self, c, t, dur):
        T, o = self.T, self.out(t, dur)
        a = prog(t, 0, 0.5)
        txt(c, T["s3head"], self.f_cta1 if self.lang == "ko" else font("serifb", 68), INK,
            W / 2, 380 + 30 * (1 - a), a * o)
        d = ImageDraw.Draw(c)
        lw = 260 * prog(t, 0.2, 0.6) * o
        d.line([W / 2 - lw / 2, 545, W / 2 + lw / 2, 545], fill=GOLD, width=3)
        x0 = 150
        for k, item in enumerate(T["items"]):
            a = prog(t, 0.45 + 0.32 * k, 0.5) * o
            y = 620 + k * 160
            dx = 40 * (1 - a)
            # diamond bullet
            if a > 0.01:
                cx, cyy = x0 + 22 + dx, y + 38
                lay = Image.new("RGBA", (60, 60), (0, 0, 0, 0))
                ImageDraw.Draw(lay).polygon([(30, 8), (52, 30), (30, 52), (8, 30)], fill=RED + (int(255 * a),))
                c.alpha_composite(lay, (int(cx - 30), int(cyy - 30)))
            txt(c, item, self.f_item, INK, x0 + 80 + dx, y, a, anchor="lt")
            if k < len(T["items"]) - 1 and a > 0.01:
                ImageDraw.Draw(c).line([x0, y + 120, W - x0, y + 120], fill=LINE + (int(160 * a),), width=1)

    def s_cta(self, c, t, dur):
        T = self.T
        o = 1 - ease_io((t - (dur - 0.5)) / 0.5) * 0  # hold to the end
        a = prog(t, 0, 0.6)
        paste(c, self.logo_big, W / 2, 330 - 30 * (1 - a), a)
        a = prog(t, 0.3, 0.6)
        txt(c, T["cta1"], self.f_cta1, INK, W / 2, 620 + 30 * (1 - a), a)
        a = prog(t, 0.6, 0.6)
        txt(c, T["cta2"], self.f_cta2, MUTED, W / 2, 790 + 30 * (1 - a), a)
        # pill with the Page address, with a soft pulse
        a = prog(t, 0.9, 0.6)
        pulse = 1 + 0.025 * math.sin(max(0, t - 1.6) * 2 * math.pi / 1.4) if t > 1.6 else 1
        url = text_img("facebook.com/2targetio", self.f_url, CREAM)
        pw, ph = (url.width + 110) * pulse, (url.height + 50) * pulse
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle([W / 2 - pw / 2, 980 - ph / 2, W / 2 + pw / 2, 980 + ph / 2],
                                              radius=ph / 2, fill=RED + (int(255 * a),))
        c.alpha_composite(lay)
        paste(c, url, W / 2, 980, a, anchor="mm")
        a = prog(t, 1.2, 0.6)
        txt(c, "2target.io", self.f_site, GOLD, W / 2, 1110, a, track=2)
        a = prog(t, 1.5, 0.6)
        txt(c, T["disc"], self.f_disc, MUTED, W / 2, 1400, a)


def render(lang, pages, out_dir, still=None):
    p = Promo(lang, pages)
    os.makedirs(out_dir, exist_ok=True)
    if still:
        name, t = still
        dur = dict(Promo.scenes)[name]
        p.frame(name, float(t), dur).save(os.path.join(out_dir, f"still_{lang}_{name}_{t}.png"))
        return
    parts = []
    for name, dur in Promo.scenes:
        fn = os.path.join(out_dir, f"{lang}_{name}.mp4")
        tmp = fn[:-4] + ".tmp.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                               "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp],
                              stdin=subprocess.PIPE)
        for k in range(round(dur * FPS)):
            ff.stdin.write(p.frame(name, k / FPS, dur).tobytes())
        ff.stdin.close()
        if ff.wait() != 0:
            sys.exit("ffmpeg failed on " + name)
        os.replace(tmp, fn)
        parts.append(fn)
    lst = os.path.join(out_dir, f"{lang}_list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{x}'\n" for x in parts)
    final = os.path.join(out_dir, f"2Target_Promo_{lang.upper()}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", "-movflags", "+faststart", final], check=True)
    print(final)


if __name__ == "__main__":
    lang, pdir, prefix, out = sys.argv[1:5]
    pages = [os.path.join(pdir, f"{prefix}-{i}.jpg") for i in range(1, 7)]
    still = sys.argv[6:8] if len(sys.argv) > 5 and sys.argv[5] == "--still" else None
    render(lang, pages, out, still)
