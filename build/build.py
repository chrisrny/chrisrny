"""Génère les images animées du README : python build/build.py (fonttools, brotli).

Les polices Geist et Geist Mono (woff2) sont à poser dans build/, elles ne sont pas versionnées."""
import base64
import json
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
ICONS = json.loads((HERE / "icons.json").read_text())
FILES = {"sans": "geist-latin.woff2", "mono": "geist-mono-latin.woff2"}


@lru_cache(None)
def font(face, weight):
    f = TTFont(HERE / FILES[face])
    return f.getGlyphSet(location={"wght": weight}), f.getBestCmap(), f["head"].unitsPerEm


# Le texte est tracé : les images du README n'ont accès à aucune police web
def text(s, x, y, size, fill="#fff", face="sans", weight=500, anchor="start", spacing=0, attrs=""):
    glyphs, cmap, upm = font(face, weight)
    k = size / upm
    names = [cmap[ord(c)] for c in s]
    width = sum(glyphs[n].width * k + spacing for n in names) - spacing
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += glyphs[n].width * k + spacing
    return f'<path fill="{fill}" d="{pen.getCommands()}" {attrs}/>'


def img(name):
    return "data:image/webp;base64," + base64.b64encode((HERE / name).read_bytes()).decode()


def svg(name, w, h, title, css, body):
    css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{title}</title><style>{css}</style>{body}</svg>\n")


def pct(t, total):
    return f"{100 * t / total:.2f}%"


# ── Bannière ──────────────────────────────────────────────
def key_box(ch):
    rows = {"azertyuiop": (306, 64.3, 55, 851, 35), "qsdfghjklm": (316, 65.4, 56, 893, 36), "wxcvbn,.": (343.5, 66.6, 58, 935.5, 37.5)}
    if ch == " ":
        return 473.5, 981, 327, 38
    for keys, (x, pitch, w, y, h) in rows.items():
        if ch in keys:
            return x + pitch * keys.index(ch), y, w, h


def hero():
    T = 16
    rnd = random.Random(7)
    css, sky, term, keys = [], [], [], []
    SX, SY, SW, SH = 181.85, 49.4, 978, 635.2

    for i in range(130):
        x, y, r = rnd.uniform(0, SW), rnd.uniform(34, 430), rnd.choice([0.8, 1, 1.3, 1.8])
        if (x < 880 and 60 < y < 195) or (x < 580 and y > 222):
            continue
        tw = f' class="tw" style="animation-delay:-{rnd.uniform(0, 5):.1f}s"' if i % 5 == 0 else ""
        sky.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{rnd.uniform(.25, .85):.2f}"{tw}/>')
    css.append("@keyframes tw{50%{opacity:.1}}.tw{animation:tw 5s ease-in-out infinite}")

    def show(cls, t):
        css.append(f"@keyframes {cls}{{0%,{pct(t, T)}{{opacity:0}}{pct(t + .01, T)},{pct(15.2, T)}{{opacity:1}}{pct(15.6, T)},to{{opacity:0}}}}"
                   f".{cls}{{animation:{cls} {T}s linear infinite}}")

    cmd, tx, ty, size = "python land.py", 40, 84, 23
    adv = size * 0.6
    presses = {}
    caret = [(0, 0)]
    t = 1.2
    for i, ch in enumerate(cmd):
        show(f"c{i}", t)
        if ch != " ":
            term.append(text(ch, tx + 26 + i * adv, ty, size, face="mono", weight=500, attrs=f'class="c{i}"'))
        presses.setdefault(ch, []).append(t)
        caret.append((t, (i + 1) * adv))
        t += rnd.choice([0.13, 0.16, 0.2, 0.26])
    end_typing = t
    frames = "".join(f"{pct(a, T)},{pct((caret[i + 1][0] if i + 1 < len(caret) else 15.2) - .01, T)}{{transform:translateX({b:.1f}px)}}"
                     for i, (a, b) in enumerate(caret))
    css.append(f"@keyframes caret{{{frames}{pct(15.6, T)},to{{transform:translateX(0)}}}}.caret{{animation:caret {T}s linear infinite}}"
               "@keyframes blink{50%{opacity:0}}.blink{animation:blink 1.06s steps(1) infinite}")

    for i, (ch, times) in enumerate(presses.items()):
        x, y, w, h = key_box(ch)
        stops = "".join(f"{pct(a - .03, T)}{{opacity:0}}{pct(a, T)}{{opacity:1}}{pct(a + .12, T)}{{opacity:.8}}{pct(a + .5, T)}{{opacity:0}}"
                        if i2 + 1 == len(times) or times[i2 + 1] - a > .6 else
                        f"{pct(a - .03, T)}{{opacity:0}}{pct(a, T)}{{opacity:1}}"
                        for i2, a in enumerate(times))
        css.append(f"@keyframes k{i}{{0%{{opacity:0}}{stops}to{{opacity:0}}}}.k{i}{{animation:k{i} {T}s linear infinite}}")
        keys.append(f'<g class="k{i}" opacity="0"><ellipse cx="{x + w / 2:.1f}" cy="{y + h / 2:.1f}" rx="{w * .5 + 46:.0f}" ry="62" fill="url(#kg)"/>'
                    f'<rect x="{x:.1f}" y="{y}" width="{w}" height="{h}" rx="6" fill="#8EA2FF" fill-opacity=".42" stroke="#C9D3FF" stroke-opacity=".8"/></g>')

    lines = [
        (end_typing + .4, [("LunarLander-v3 · DQN · PyTorch", 0, "#8F96B3")]),
        (10.2, [("score moyen", 0, "#8F96B3"), ("268", 13, "#fff"), ("au hasard : -192", 19, "#6A7192")]),
        (10.7, [("posés", 0, "#8F96B3"), ("97 %", 13, "#7EE787"), ("sans casse", 19, "#6A7192")]),
    ]
    for n, (at, parts) in enumerate(lines):
        show(f"l{n}", at)
        term.append(f'<g class="l{n}">' + "".join(
            text(s, tx + col * 12, ty + 44 + n * 36, 20, color, "mono", 500) for s, col, color in parts) + "</g>")

    # Descente : arrivée rapide par la droite, freinage, puis posé à plat entre les drapeaux
    PX, PY = 748, 508
    a, b = 4.6, 10.0
    pts = []
    for i in range(29):
        u = i / 28
        e = 1 - (1 - u) ** 2.1
        x = PX + 330 * (1 - u) ** 2.4 - 40 * math.sin(math.pi * u) * (1 - u)
        y = PY - 330 * (1 - e)
        rot = -26 * (1 - u) ** 1.3 + 9 * math.sin(u * 9) * (1 - u)
        pts.append((a + (b - a) * u, x, y, rot))
    pos = lambda p: f"transform:translate({p[1]:.1f}px,{p[2]:.1f}px) rotate({p[3]:.1f}deg)"
    css.append(f"@keyframes land{{0%,{pct(a - .01, T)}{{{pos(pts[0])};opacity:1}}" + "".join(f"{pct(p[0], T)}{{{pos(p)}}}" for p in pts)
               + f"{pct(15.2, T)}{{{pos(pts[-1])};opacity:1}}{pct(15.6, T)},to{{{pos(pts[-1])};opacity:0}}}}"
               f".land{{animation:land {T}s linear infinite}}"
               f"@keyframes fire{{0%,{pct(a, T)}{{opacity:1}}{pct(b - .15, T)}{{opacity:1}}{pct(b, T)},to{{opacity:0}}}}.fire{{animation:fire {T}s linear infinite}}"
               "@keyframes flick{50%{transform:scaleY(.62)}}.flick{animation:flick .16s linear infinite}"
               f"@keyframes dust{{0%,{pct(b - .5, T)}{{opacity:0;transform:scaleX(.3)}}{pct(b - .05, T)}{{opacity:.75;transform:scaleX(1)}}{pct(b + 1.3, T)},to{{opacity:0;transform:scaleX(1.7)}}}}"
               f".dust{{animation:dust {T}s ease-out infinite}}")

    lander = (
        f'<g class="land" transform="translate({PX},{PY})">'
        '<g class="fire" opacity="0"><path class="flick" d="M-8 10L0 62 8 10z" fill="url(#fl)"/></g>'
        '<g fill="none" stroke="#C7CCE6" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M-17 6L-32 36M17 6L32 36M-40 37h16M24 37h16"/></g>'
        '<path d="M-15 9h30l-5 8h-20z" fill="#575D7D"/>'
        '<path d="M-26 8l-3-15 12-19h34l12 19-3 15z" fill="url(#hull)" stroke="#E6E2FF" stroke-opacity=".6"/>'
        '<path d="M-11-19h22l5 9h-32z" fill="#12132A"/><path d="M-9-17h8l-4 6h-8z" fill="#9BE7FF" opacity=".75"/></g>')

    def flag(x):
        return (f'<path d="M{x} 545v-46" stroke="#E8EAF6" stroke-width="2.4"/><path d="M{x + 1} 500l24 8-24 9z" fill="#FFC83D"/>')

    ground = (
        '<path d="M0 520L70 478 130 505 215 452 300 498 372 470 455 512 540 474 612 505 700 486 790 500 868 446 930 478 978 452V636H0z" fill="#1B1740"/>'
        '<path d="M0 572L88 548 160 575 250 532 330 566 430 541 520 572 600 545H896L930 520 978 540V636H0z" fill="url(#gr)"/>'
        '<path d="M0 572L88 548 160 575 250 532 330 566 430 541 520 572 600 545H896L930 520 978 540" fill="none" stroke="#A9A2FF" stroke-opacity=".55" stroke-width="1.5"/>'
        '<path d="M88 548L60 636M250 532L215 636M250 532L322 636M430 541L455 636M600 545L560 636M930 520L905 636" stroke="#fff" stroke-opacity=".05"/>'
        + flag(652) + flag(842))

    menu = (f'<rect width="{SW}" height="26" fill="#0A0B1C" fill-opacity=".55"/>'
            '<g transform="translate(16,5) scale(.66)" fill="#fff"><path d="' + ICONS["GitHub"] + '"/></g>'
            + text("Christophe", 46, 18, 13.5, weight=700) + text("Projets", 138, 18, 13.5) + text("Compétences", 206, 18, 13.5) + text("Contact", 310, 18, 13.5)
            + '<g transform="translate(934,7)"><rect x=".5" y=".5" width="21" height="11" rx="3.4" fill="none" stroke="#fff" stroke-opacity=".45"/><rect x="2" y="2" width="15" height="8" rx="2" fill="#fff"/></g>'
            f'<path d="M{SW / 2 - 68} 0h136v16a10 10 0 0 1-10 10h-116a10 10 0 0 1-10-10z" fill="#050506"/>')

    window = ('<g transform="translate(48,232)"><rect width="520" height="222" rx="13" fill="#0B0C1A" fill-opacity=".86" stroke="#fff" stroke-opacity=".14"/>'
              '<circle cx="22" cy="21" r="6.5" fill="#FF5F57"/><circle cx="43" cy="21" r="6.5" fill="#FEBC2E"/><circle cx="64" cy="21" r="6.5" fill="#28C840"/>'
              + text("starttrek", 260, 26, 14, "#8F96B3", weight=500, anchor="middle")
              + f'<path d="M{tx} {ty - 15}l8 7-8 7" fill="none" stroke="#7EE787" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
              + f'<g class="caret" transform="translate({len(cmd) * adv:.1f},0)"><rect class="blink" x="{tx + 27}" y="{ty - 19}" width="11" height="24" fill="#8EA2FF"/></g>'
              + "".join(term) + "</g>")

    # La vague éclairée ne touche que la base : seule cette zone est repeinte
    for n, (dur, delay, w) in enumerate([(11, 2, 820), (8, 6.5, 560)]):
        css.append(f"@keyframes w{n}{{from{{transform:translateX({-w}px)}}72%,to{{transform:translateX(1340px)}}}}.w{n}{{animation:w{n} {dur}s -{delay}s cubic-bezier(.4,.1,.6,.9) infinite}}")
    body = (
        '<defs>'
        '<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#060716"/><stop offset=".45" stop-color="#101238"/><stop offset=".78" stop-color="#3A1F63"/><stop offset=".92" stop-color="#C2566B"/></linearGradient>'
        '<linearGradient id="gr" x2="0" y2="1"><stop stop-color="#2B2560"/><stop offset="1" stop-color="#0D0B22"/></linearGradient>'
        '<linearGradient id="hull" x2="0" y2="1"><stop stop-color="#B9A2FF"/><stop offset="1" stop-color="#5D48C4"/></linearGradient>'
        '<linearGradient id="fl" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".3" stop-color="#FFD37A"/><stop offset="1" stop-color="#FF6E5C" stop-opacity="0"/></linearGradient>'
        '<radialGradient id="pl" cx=".28" cy=".25" r=".9"><stop stop-color="#8FD8F5"/><stop offset=".35" stop-color="#4A62F0"/><stop offset=".75" stop-color="#1A1550"/><stop offset="1" stop-color="#0A0B22"/></radialGradient>'
        '<radialGradient id="kg"><stop stop-color="#7C92FF" stop-opacity=".55"/><stop offset="1" stop-color="#7C92FF" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="halo"><stop stop-color="#4A56FF" stop-opacity=".3"/><stop offset="1" stop-color="#4A56FF" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="cut" x2="0" y2="1"><stop stop-color="#07080D" stop-opacity="0"/><stop offset="1" stop-color="#07080D"/></linearGradient>'
        f'<clipPath id="scr"><path d="M{SX} {SY + 10}a10 10 0 0 1 10-10h{SW - 20}a10 10 0 0 1 10 10v{SH - 13}a3 3 0 0 1-3 3h-{SW - 6}a3 3 0 0 1-3-3z"/></clipPath>'
        '<clipPath id="card"><rect x="20" y="10" width="1302" height="1060" rx="28"/></clipPath>'
        f'<mask id="wm" maskUnits="userSpaceOnUse" x="20" y="700" width="1302" height="370" style="mask-type:alpha">'
        f'<image class="w0" href="{img("wave.webp")}" x="0" y="700" width="820" height="370" preserveAspectRatio="none"/>'
        f'<image class="w1" href="{img("wave.webp")}" x="0" y="700" width="560" height="370" preserveAspectRatio="none" opacity=".7"/></mask>'
        '</defs>'
        '<g clip-path="url(#card)"><rect x="20" y="10" width="1302" height="1060" fill="#07080D"/>'
        '<ellipse cx="671" cy="430" rx="760" ry="560" fill="url(#halo)"/>'
        f'<image href="{img("macbook.webp")}" x="20" y="10" width="1302" height="1060"/>'
        f'<g mask="url(#wm)"><image href="{img("macbook-lit.webp")}" x="20" y="700" width="1302" height="370" preserveAspectRatio="none"/></g>'
        + "".join(keys) +
        f'<g clip-path="url(#scr)"><g transform="translate({SX},{SY})"><rect width="{SW}" height="{SH}" fill="url(#sky)"/>'
        + "".join(sky) + '<circle cx="842" cy="236" r="58" fill="url(#pl)"/>' + ground
        + f'<ellipse class="dust" cx="{PX}" cy="544" rx="86" ry="9" fill="#D9CFFF" opacity="0"/>' + lander + menu
        + text("Christophe Rajaonarivony", 46, 124, 67, weight=600, spacing=-1.6)
        + text("Data & IA  ·  Bachelor 2 à Epitech Mulhouse", 49, 176, 29, "#C3C8E6", weight=400)
        + window + '</g></g>'
        '<rect x="20" y="955" width="1302" height="116" fill="url(#cut)"/></g>')
    css.append(".flick,.dust{transform-box:fill-box}.flick{transform-origin:50% 0}.dust{transform-origin:50% 50%}")
    body = f'<g transform="translate(-20,-10)">{body}</g>'
    svg("hero", 1302, 1060, "Christophe Rajaonarivony, Data &amp; IA, Epitech Mulhouse", "".join(css), body)


# ── Dock ──────────────────────────────────────────────────
def dock():
    apps = [("Python", "#3C78AA", "#25507A"), ("PyTorch", "#F2643D", "#B9331A"), ("scikit-learn", "#F8A64B", "#D9731A"), ("pandas", "#4B3A9E", "#241659"),
            ("Jupyter", "#F58A3C", "#C4571A"), ("FastAPI", "#1FB39A", "#0B7566"), ("PostgreSQL", "#5A8DC9", "#2E5B91"), ("Docker", "#3AA0F5", "#1A62C9"),
            ("n8n", "#F2648A", "#C02E5C"), ("TypeScript", "#4A90E2", "#245FA8"), ("React", "#2E3A52", "#161C2B"), ("Next.js", "#3A3D47", "#0D0E13")]
    S, G, X0, Y = 72, 18, 66, 96
    T = 9
    css = [f"@keyframes up{{0%{{transform:none}}5%{{transform:translateY(-13px) scale(1.17)}}10%{{transform:translateY(-22px) scale(1.34)}}15%{{transform:translateY(-13px) scale(1.17)}}20%,to{{transform:none}}}}"
           f"@keyframes tip{{0%,6%{{opacity:0}}8%,12%{{opacity:1}}14%,to{{opacity:0}}}}"
           f".a{{animation:up {T}s linear infinite both;transform-box:fill-box;transform-origin:50% 100%}}.t{{animation:tip {T}s linear infinite both}}"]
    W = X0 * 2 + len(apps) * S + (len(apps) - 1) * G
    grads, tiles, tips = [], [], []
    for i, (name, c1, c2) in enumerate(apps):
        x = X0 + i * (S + G)
        d = f"animation-delay:{i * .45 - T:.2f}s"
        grads.append(f'<linearGradient id="g{i}" x2="0" y2="1"><stop stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
        tiles.append(f'<g class="a" style="{d}"><rect x="{x}" y="{Y}" width="{S}" height="{S}" rx="17" fill="url(#g{i})"/><rect x="{x + .75}" y="{Y + .75}" width="{S - 1.5}" height="{S - 1.5}" rx="16.3" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="1.5"/>'
                     f'<path transform="translate({x + 16},{Y + 16}) scale({40 / 24:.3f})" fill="#fff" d="{ICONS[name]}"/></g>')
        w = len(name) * 11.4 + 30
        cx = min(max(x + S / 2, w / 2 + 4), W - w / 2 - 4)
        tips.append(f'<g class="t" style="{d}" opacity="0"><rect x="{cx - w / 2:.1f}" y="2" width="{w:.1f}" height="36" rx="9" fill="#23252F"/><path d="M{x + S / 2 - 8} 37.5h16l-8 8z" fill="#23252F"/>'
                    + text(name, cx, 27, 20, anchor="middle") + "</g>")
    H = Y + S + 22
    body = (f"<defs>{''.join(grads)}<linearGradient id='b' x2='0' y2='1'><stop stop-color='#2A2D3D'/><stop offset='1' stop-color='#14161F'/></linearGradient></defs>"
            f'<rect x="{X0 - 20}" y="{Y - 14}" width="{W - 2 * X0 + 40}" height="{S + 28}" rx="30" fill="url(#b)" stroke="#fff" stroke-opacity=".16" stroke-width="1.5"/>'
            + "".join(tiles) + "".join(tips))
    svg("dock", W, H, "Python, PyTorch, scikit-learn, pandas, Jupyter, FastAPI, PostgreSQL, Docker, n8n, TypeScript, React, Next.js", "".join(css), body)


# ── Cartes ────────────────────────────────────────────────
def card(name, title, lines, metric, label, color, css, art, w=840):
    ax = w - 190
    body = (f'<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="{ax}" cy="200" r="420"><stop stop-color="{color}" stop-opacity=".26"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect x="1.5" y="1.5" width="{w - 3}" height="397" rx="30" fill="#0C0E15"/><rect x="1.5" y="1.5" width="{w - 3}" height="397" rx="30" fill="url(#g)" stroke="{color}" stroke-opacity=".38" stroke-width="2"/>'
            + text(title, 44, 88, 48, weight=650, spacing=-.8)
            + "".join(text(l, 44, 140 + i * 37, 27.5, "#B4BACD", weight=400) for i, l in enumerate(lines))
            + text(metric, 43, 304, 66, color, weight=650, spacing=-1.5) + text(label, 45, 350, 25, "#B4BACD", weight=450)
            + f'<clipPath id="c"><rect x="3" y="3" width="{w - 6}" height="394" rx="28"/></clipPath><g clip-path="url(#c)"><g transform="translate({ax},200)">{art}</g></g>')
    svg(name, w, 400, f"{title} : {' '.join(lines)} {metric} {label}".replace("&", "&amp;"), css, body)


def cards():
    c = "#B9A2FF"
    path = "M130-128C110-20 40-30 0 58"
    card("starttrek", "Start Trek", ["Deux agents apprennent", "à poser un module lunaire"], "97 %", "d’atterrissages réussis", c,
         "@keyframes m{0%{transform:translate(140px,-250px) rotate(-24deg)}14%{transform:translate(112px,-130px) rotate(-18deg)}28%{transform:translate(74px,-86px) rotate(-10deg)}42%{transform:translate(32px,-42px) rotate(-5deg)}54%{transform:translate(6px,8px) rotate(2deg)}62%,92%{transform:translate(0,32px);opacity:1}97%,to{transform:translate(0,32px);opacity:0}}.m{animation:m 7s linear infinite}"
         "@keyframes f{0%,60%{opacity:1}62%,to{opacity:0}}.f{animation:f 7s linear infinite}@keyframes d{to{stroke-dashoffset:-32}}.d{animation:d 1.6s linear infinite}",
         f'<path d="M-150 112L-96 78-52 96H56L98 62 150 92V130H-150z" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path class="d" d="{path}" fill="none" stroke="{c}" stroke-opacity=".45" stroke-width="3" stroke-dasharray="4 12" stroke-linecap="round"/>'
         f'<g class="m" transform="translate(0,32)"><path class="f" opacity="0" d="M-11 24L0 72 11 24z" fill="#FFC27A"/><path d="M-26 22L-42 60M26 22L42 60M-52 61h20M32 61h20" stroke="#fff" stroke-width="5" stroke-linecap="round"/><path d="M-38 24l-5-22 18-28h50l18 28-5 22z" fill="{c}"/><path d="M-17-15h34l8 14h-50z" fill="#0C0E15"/></g>')

    # 0,64 de rappel : 16 mélanomes trouvés sur 25
    c = "#F28BA8"
    hits = set(random.Random(3).sample(range(25), 16))
    dots, css = [], ["@keyframes h{0%,8%{fill-opacity:.1}14%,90%{fill-opacity:1}100%{fill-opacity:.1}}@keyframes s{0%,4%{transform:translateY(0);opacity:0}8%{opacity:1}50%{opacity:1}56%,to{transform:translateY(250px);opacity:0}}.s{animation:s 6s linear infinite}"]
    for i in range(25):
        x, y, r = -104 + i % 5 * 52, -104 + i // 5 * 52, [17, 14, 19, 15, 18][(i * 7) % 5]
        an = f' style="animation:h 6s {(i // 5) * .52:.2f}s linear infinite"' if i in hits else ""
        dots.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" fill-opacity="{1 if i in hits else .1}" stroke="{c}" stroke-opacity=".6" stroke-width="2.5"{an}/>')
    card("cvrie", "CVRIE", ["Reconnaître 7 diagnostics", "sur des images de peau"], "0,64", "de rappel sur les mélanomes", c, "".join(css),
         "".join(dots) + '<path class="s" d="M-136-132H136" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity="0"/>')

    c = "#FF9F6E"
    h1, h2 = 165, 217
    card("flowshopper", "Flowshopper", ["Recommander des produits", "dans une épicerie en ligne"], "+31 %", "de précision, clients simulés", c,
         "@keyframes b{0%{transform:scaleY(0)}18%,92%{transform:scaleY(1)}100%{transform:scaleY(0)}}.b{animation:b 6s cubic-bezier(.2,.8,.2,1) infinite;transform-box:fill-box;transform-origin:50% 100%}.b2{animation-delay:.35s}"
         "@keyframes v{0%,20%{opacity:0}28%,92%{opacity:1}100%{opacity:0}}.v{animation:v 6s infinite}",
         f'<path d="M-130 122H130" stroke="#fff" stroke-opacity=".3" stroke-width="3" stroke-linecap="round"/>'
         f'<rect class="b" x="-100" y="{120 - h1}" width="82" height="{h1}" rx="12" fill="#fff" fill-opacity=".2"/><rect class="b b2" x="18" y="{120 - h2}" width="82" height="{h2}" rx="12" fill="{c}"/>'
         + text("0,165", -59, 120 - h1 - 14, 25, "#B4BACD", anchor="middle", attrs='class="v"') + text("0,217", 59, 120 - h2 - 14, 25, "#fff", weight=600, anchor="middle", attrs='class="v"')
         + text("popularité", -59, 154, 21, "#B4BACD", anchor="middle") + text("modèle", 59, 154, 21, "#fff", anchor="middle"))

    c = "#F2C27D"
    cells = []
    for i in range(20):
        x, y = -120 + i % 5 * 50, -84 + i // 5 * 50
        on, nxt = i in (1, 7, 12), i == 18
        cells.append(f'<rect x="{x}" y="{y}" width="40" height="40" rx="10" fill="{c if on or nxt else "#fff"}" fill-opacity="{.55 if on else .95 if nxt else .07}"' + (' class="n"' if nxt else "") + "/>")
    card("nextbuy", "NextBuy", ["Anticiper les commandes", "des clients d’Instacart"], "R² 0,96", "délai avant la prochaine", c,
         "@keyframes n{0%,45%{fill-opacity:.07}55%,90%{fill-opacity:.95}100%{fill-opacity:.07}}.n{animation:n 5s infinite}@keyframes r{0%,52%{transform:scale(.6);opacity:0}58%{opacity:1}80%,to{transform:scale(1.7);opacity:0}}.r{animation:r 5s ease-out infinite;transform-box:fill-box;transform-origin:50% 50%}",
         f'<rect x="-142" y="-134" width="284" height="262" rx="26" fill="#fff" fill-opacity=".04" stroke="#fff" stroke-opacity=".16" stroke-width="2.5"/><path d="M-120-108H-40" stroke="{c}" stroke-width="7" stroke-linecap="round"/>'
         + "".join(cells) + f'<rect class="r" x="30" y="66" width="40" height="40" rx="10" fill="none" stroke="{c}" stroke-width="4" opacity="0"/>')

    c = "#7EE787"
    atk = []
    for i in range(5):
        ang = math.radians(180 + i * 45)
        atk.append(f'<g transform="rotate({180 + i * 45})"><path class="x" style="animation-delay:{i * .8 - 4:.1f}s" d="M150 0H118M130-11L116 0l14 11" fill="none" stroke="#FF7A70" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g>')
    card("codename", "Codename", ["Un LLM local qui garde", "un secret sous la pression"], "5", "familles d’attaques testées", c,
         "@keyframes x{0%{transform:translateX(20px);opacity:0}8%{opacity:1}16%{transform:translateX(-14px);opacity:1}26%,to{transform:translateX(34px);opacity:0}}.x{animation:x 4s linear infinite}"
         "@keyframes p{0%,12%{opacity:.25;transform:scale(1)}17%{opacity:.9;transform:scale(1.03)}20%,to{opacity:.25;transform:scale(1)}}.p{animation:p .8s linear infinite;transform-box:fill-box;transform-origin:50% 50%}",
         f'<circle class="p" cy="10" r="98" fill="{c}" fill-opacity=".08" stroke="{c}" stroke-width="3" opacity=".4"/>' + f'<g transform="translate(0,10)">{"".join(atk)}</g>'
         f'<path d="M-30 0v-24a30 30 0 0 1 60 0V0" fill="none" stroke="{c}" stroke-width="11"/><rect x="-48" y="-4" width="96" height="74" rx="17" fill="{c}"/><circle cy="28" r="9" fill="#0C0E15"/><path d="M0 30v18" stroke="#0C0E15" stroke-width="7" stroke-linecap="round"/>')

    c = "#6EC6FF"
    news = "".join(f'<g class="o" style="animation-delay:{i * 1.2 - 3.6:.1f}s"><rect x="-44" y="-22" width="88" height="44" rx="10" fill="#161B27" stroke="{c}" stroke-opacity=".7" stroke-width="2.5"/><path d="M-28-6H28M-28 8H8" stroke="{c}" stroke-width="5" stroke-linecap="round"/></g>' for i in range(3))
    card("persona", "Persona", ["Une newsletter réglée", "en parlant à un chatbot"], "LLM local", "aucune IA externe", c,
         "@keyframes o{0%{transform:translate(0,-170px) scale(.8);opacity:0}20%{opacity:1}70%{transform:translate(0,14px) scale(.9);opacity:1}85%,to{transform:translate(0,40px) scale(.7);opacity:0}}.o{animation:o 3.6s cubic-bezier(.5,0,.6,1) infinite;opacity:0}",
         f'<path d="M-118-10L0-84 118-10V112a18 18 0 0 1-18 18H-100a18 18 0 0 1-18-18z" fill="#132233"/><path d="M-118-10L0-84 118-10" fill="none" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>{news}'
         f'<path d="M-118-8L0 66 118-8V112a18 18 0 0 1-18 18H-100a18 18 0 0 1-18-18z" fill="#1B3247" stroke="{c}" stroke-width="4" stroke-linejoin="round"/><path d="M-112 124L-30 48M112 124L30 48" stroke="{c}" stroke-opacity=".5" stroke-width="3"/>')

    c = "#FFC83D"
    card("tardis", "TARDIS", ["Prédire les retards des TGV", "avec l’open data SNCF"], "11+", "variables construites", c,
         "@keyframes z{to{transform:translateX(-60px)}}.z{animation:z .55s linear infinite}@keyframes y{50%{transform:translateY(-3px)}}.y{animation:y .5s ease-in-out infinite}@keyframes a{to{transform:rotate(360deg)}}.a{animation:a 12s linear infinite}.a2{animation-duration:2.4s}",
         f'<g transform="translate(0,-62)"><circle r="62" fill="#fff" fill-opacity=".05" stroke="{c}" stroke-width="5"/><path d="M0-50v9M0 41v9M-50 0h9M41 0h9" stroke="{c}" stroke-width="5" stroke-linecap="round"/><path class="a" d="M0 0V-26" stroke="#fff" stroke-width="7" stroke-linecap="round"/><path class="a a2" d="M0 0V-42" stroke="{c}" stroke-width="4" stroke-linecap="round"/><circle r="6" fill="#fff"/></g>'
         f'<clipPath id="k"><rect x="-150" y="20" width="300" height="130"/></clipPath><g clip-path="url(#k)"><g class="z"><path d="M-160 128H240" stroke="#fff" stroke-opacity=".35" stroke-width="5" stroke-dasharray="34 26"/></g>'
         f'<g class="y"><path d="M-160 50H50C96 50 122 84 130 108a6 6 0 0 1-6 8H-160z" fill="{c}"/><path d="M62 62c20 4 34 14 42 26H62z" fill="#0C0E15"/><path d="M-132 66h26v20h-26zM-90 66h26v20h-26zM-48 66h26v20h-26zM-6 66h26v20H-6z" fill="#0C0E15"/></g></g>')

    c = "#8FD694"
    rows = []
    rnd = random.Random(5)
    for i in range(8):
        y, w1, w2 = -92 + i * 27, rnd.randint(50, 110), rnd.randint(40, 90)
        cov = i != 5
        rows.append((f'<path class="u" style="animation-delay:{i * .22:.2f}s" d="M-134 {y}v14" stroke="{c}" stroke-width="7" stroke-linecap="round"/>' if cov else f'<path d="M-134 {y}v14" stroke="#FF7A70" stroke-width="7" stroke-linecap="round"/>')
                    + f'<path d="M{-112 + (i % 3) * 14} {y + 7}h{w1}" stroke="#fff" stroke-opacity=".32" stroke-width="9" stroke-linecap="round"/><path d="M{-92 + (i % 3) * 14 + w1} {y + 7}h{w2 * .8:.0f}" stroke="{c}" stroke-opacity=".5" stroke-width="9" stroke-linecap="round"/>')
    card("codewash", "CodeWash", ["Reprendre un jeu React", "livré sans aucun test"], "0 → 88 %".replace("→", "à"), "de lignes couvertes", c,
         "@keyframes u{0%,6%{stroke:#FF7A70}14%,90%{stroke:#8FD694}100%{stroke:#FF7A70}}.u{animation:u 6s linear infinite}",
         f'<rect x="-154" y="-134" width="308" height="268" rx="22" fill="#fff" fill-opacity=".04" stroke="#fff" stroke-opacity=".16" stroke-width="2.5"/><circle cx="-130" cy="-114" r="5.5" fill="#FF5F57"/><circle cx="-112" cy="-114" r="5.5" fill="#FEBC2E"/><circle cx="-94" cy="-114" r="5.5" fill="#28C840"/>' + "".join(rows))

    c = "#7FE3D4"
    px = []
    rnd = random.Random(11)
    for i in range(14 * 7):
        x, y = -330 + i % 14 * 36, -126 + i // 14 * 36
        d = x / 36 * .16 + rnd.uniform(0, .5)
        px.append(f'<rect class="e" x="{x}" y="{y}" width="30" height="30" rx="7" fill="{c}" fill-opacity="{rnd.uniform(.12, .75):.2f}" style="animation-delay:{d:.2f}s"/>')
    card("aegis", "Aegis", ["Peut-on effacer le filigrane invisible d’une image,", "et peut-on le falsifier ? En cours jusqu’en janvier 2027."], "99 %", "de filigranes effacés sur 200 images", c,
         "@keyframes e{0%,30%{opacity:1;transform:none}48%,78%{opacity:.06;transform:scale(.35)}96%,to{opacity:1;transform:none}}.e{animation:e 8s ease-in-out infinite both;transform-box:fill-box;transform-origin:50% 50%}",
         '<g transform="translate(0,0)">' + "".join(px) + "</g>", w=1690)


def pills():
    for name, label, color in [("portfolio", "Portfolio", "#8EA2FF"), ("linkedin", "LinkedIn", "#6EC6FF"), ("cv", "CV", "#FF9F6E")]:
        w = {"portfolio": 236, "linkedin": 226, "cv": 146}[name]
        svg(f"btn-{name}", w, 76, label, "",
            f'<rect x="1.5" y="1.5" width="{w - 3}" height="73" rx="36.5" fill="#12141D" stroke="{color}" stroke-opacity=".55" stroke-width="2.5"/><circle cx="40" cy="38" r="8" fill="{color}"/>' + text(label, 62, 49, 31, weight=550))


for f in (hero, dock, cards, pills):
    f()
