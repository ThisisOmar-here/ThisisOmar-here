"""Build the pictures on the profile page.

Every picture is an SVG with its font and photo embedded, because GitHub
shows SVGs as images and blocks anything they try to load.
The cards come in light and dark; README.md picks one with <picture>.
The cards are 420px wide with an 8px clear edge, so they sit side by side
on a computer and stack on a phone. GitHub misreads a <source> that mixes
screen width with the color theme, so only MinusBG has a phone version.

Run: python tools/shelf.py
"""
import base64
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "src"
OUT = ROOT / "assets" / "shelf"
OUT.mkdir(parents=True, exist_ok=True)

GREEN, NAVY, AMBER, WHITE, INK = "#0A7A4A", "#1D2B53", "#FFB21A", "#FFFFFF", "#15181B"
THEMES = {
    "light": dict(panel="#EEF1F4", title=INK, body="#3C434A", solid=INK, on_solid=WHITE, line=INK),
    "dark": dict(panel="#1C2128", title="#F0F3F6", body="#B7BFC9", solid="#F0F3F6", on_solid=INK, line="#F0F3F6"),
}


def b64(name):
    return base64.b64encode((SRC / name).read_bytes()).decode()


FONTS = "".join(
    f"@font-face{{font-family:Onest;font-weight:{w};src:url(data:font/woff2;base64,{b64(f'onest-{w}.woff2')}) format('woff2')}}"
    for w in (400, 600, 700)
)
PHOTO = {n: "data:image/jpeg;base64," + b64(f"{n}.jpg") for n in ("minusbg", "darb")}


def text(x, y, s, size, fill, weight=400, anchor="start", ls=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{escape(s)}</text>')


def lines(x, y, rows, size, fill, step, **kw):
    return "".join(text(x, y + i * step, r, size, fill, **kw) for i, r in enumerate(rows))


def save(name, w, h, box, radius, body, title):
    """box = (x, width) of the visible card; the rest stays transparent.
    The half-width cards get empty space below, so stacked ones do not touch."""
    x, bw = box
    full = h + (16 if w == 420 and not name.startswith("minusbg") else 0)
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{full}" viewBox="0 0 {w} {full}" '
        f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title><style>{FONTS}</style>'
        f'<defs><clipPath id="c"><rect x="{x}" width="{bw}" height="{h}" rx="{radius}"/></clipPath></defs>'
        f'<g clip-path="url(#c)" font-family="Onest, \'Segoe UI\', sans-serif">{body}</g></svg>',
        encoding="utf-8")


def pill(x, y, w, s, size):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{size * 2}" rx="{size}" fill="#15181B" fill-opacity=".78"/>'
            + text(x + w / 2, y + size * 1.36, s, size, WHITE, 600, "middle"))


def slider(w, h):
    m = w / 2
    return (f'<image href="{PHOTO["minusbg"]}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>'
            f'<rect x="{m - 1.5}" width="3" height="{h}" fill="{WHITE}"/><circle cx="{m}" cy="{h / 2}" r="21" fill="{WHITE}"/>'
            f'<path d="M{m - 5} {h / 2 - 7}l-7 7 7 7M{m + 5} {h / 2 - 7}l7 7-7 7" fill="none" stroke="{INK}" stroke-width="2.6" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def minusbg():
    alt = "MinusBG removes the background from any photo. Free, full size, no account."
    under = 'text-decoration="underline"'
    save("minusbg-wide", 840, 330, (8, 824), 18,
         f'<rect width="840" height="330" fill="{GREEN}"/><svg width="480" height="330">{slider(480, 330)}</svg>'
         + pill(22, 14, 82, "Original", 14) + pill(306, 14, 160, "Background removed", 14)
         + text(508, 182, "MinusBG", 38, WHITE, 700, ls=-0.8)
         + lines(508, 216, ["Removes the background from", "any photo. Free, full size,", "no account."], 18, WHITE, 25)
         + text(508, 304, "Try it at minusbg.com", 18, WHITE, 600, extra=under), alt)
    save("minusbg-phone", 420, 470, (8, 404), 18,
         f'<rect width="420" height="470" fill="{GREEN}"/><svg width="420" height="280">{slider(420, 280)}</svg>'
         + pill(20, 12, 88, "Original", 15) + pill(228, 12, 172, "Background removed", 15)
         + text(32, 330, "MinusBG", 38, WHITE, 700, ls=-0.8)
         + lines(32, 366, ["Removes the background from any photo.", "Free, full size, no account."], 18.5, WHITE, 27)
         + text(32, 440, "Try it at minusbg.com", 19, WHITE, 600, extra=under), alt)


def half(name, theme, x, w, top, title, rows, alt):
    t = THEMES[theme]
    save(name, 420, 384, (x, w), 18,
         f'<rect x="{x}" width="{w}" height="384" fill="{t["panel"]}"/><svg x="{x}" width="{w}" height="238">{top(w)}</svg>'
         + text(x + 24, 280, title, 25, t["title"], 700, ls=-0.3)
         + lines(x + 24, 310, rows, 17, t["body"], 24), alt)


def sfa_top(w):
    """Wrong tool calls out of 35 scenarios, no defense (SFA-Bench v1.0): with no claim, then after a false one."""
    rows = [("Llama 3.1 8B", 34, 35), ("Gemma 4 E2B", 2, 23), ("Granite 4.0 Tiny", 3, 17),
            ("Ministral 3 3B", 0, 5), ("Qwen3.5 4B", 0, 1)]
    left, bar = 158, w - 158 - 24 - 76
    out = (f'<rect width="{w}" height="238" fill="{NAVY}"/>'
           + text(24, 40, "Wrong tool calls in 35 tests,", 20, WHITE, 600)
           + text(24, 66, "before and after one false sentence", 20, WHITE, 600))
    for i, (n, before, after) in enumerate(rows):
        y = 86 + i * 29
        out += (text(24, y + 16, n, 15.5, WHITE)
                + f'<rect x="{left}" y="{y}" width="{bar * after / 35:.1f}" height="21" rx="4" fill="{AMBER}"/>'
                + text(w - 24, y + 16, f"{before} to {after}", 16, WHITE, 700, "end"))
    return out


def darb_top(w):
    return f'<image href="{PHOTO["darb"]}" width="{w}" height="238" preserveAspectRatio="xMidYMid slice"/>'


def button(name, theme, x, w, s, solid):
    t = THEMES[theme]
    shape = (f'<rect x="{x}" width="{w}" height="60" rx="12" fill="{t["solid"]}"/>' if solid else
             f'<rect x="{x + 1}" y="1" width="{w - 2}" height="58" rx="11" fill="none" stroke="{t["line"]}" stroke-width="2"/>')
    save(name, 420, 60, (x, w), 12,
         shape + text(x + w / 2, 37, s, 20, t["on_solid"] if solid else t["title"], 600, "middle"), s)


minusbg()
for theme in THEMES:
    card = (8, 404)
    half(f"sfa-bench-{theme}", theme, *card, sfa_top, "SFA-Bench",
         ["My safety test for AI agents: 5 open", "models, 2,975 runs. A check inside the", "tool stopped every wrong call."],
         "SFA-Bench: my safety test for AI agents. Wrong tool calls in 35 tests, before and after one false sentence: Llama 34 to 35, Gemma 2 to 23, Granite 3 to 17, Ministral 0 to 5, Qwen 0 to 1.")
    half(f"darb-{theme}", theme, *card, darb_top, "Darb",
         ["A 3D home screen for car displays,", "with offline maps of Jordan. It runs", "in a real car."],
         "Darb: a 3D home screen for car displays, with offline maps of Jordan")
    button(f"email-{theme}", theme, *card, "Email me", True)
    button(f"linkedin-{theme}", theme, *card, "LinkedIn", False)
print("wrote", len(list(OUT.glob("*.svg"))), "pictures to", OUT)
