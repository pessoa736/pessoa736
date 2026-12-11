#!/usr/bin/env python3
"""Gera os SVGs do README do perfil, nas versões dark/ e light/.

Edite os dados abaixo (PROJECTS, LIBRARIES, ARCHIVE, STACK) e rode:
    python3 assets/build.py
"""
import json
import math
import re
import os
import textwrap
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
USER = "pessoa736"

THEMES = {
    "dark": dict(bg="#0d1117", panel="#0d1117", border="#30363d", grid="#e6edf3",
                 text="#e6edf3", muted="#8b949e", faint="#484f58", accent="#d16b80", accent2="#e9d8d4"),
    "light": dict(bg="#ffffff", panel="#ffffff", border="#d0d7de", grid="#1f2328",
                  text="#1f2328", muted="#59636e", faint="#afb8c1", accent="#862931", accent2="#862931"),
}

# Linguagem do card -> ícone em icons.json.
LANG_ICON = {"Lua": "lua", "Rust": "rust", "TypeScript": "typescript", "C": "c",
             "Python": "python", "JavaScript": "javascript"}

LINKS = [
    ("website", f"{USER}.github.io", f"https://{USER}.github.io"),
    ("linkedin", "davi-dos-santos-passos", "https://www.linkedin.com/in/davi-dos-santos-passos-b80089317/"),
]

MONO = "ui-monospace, 'JetBrains Mono', 'SFMono-Regular', Menlo, Consolas, 'DejaVu Sans Mono', monospace"
SANS = "-apple-system, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"

# (repo, linguagem, status, descrição)
PROJECTS = [
    ("Action-Chainsaw", "Lua", "early", "Web framework for Lua: JSX-like pages and components served by an existing HTTP server."),
    ("DLuaXML", "Lua", "active", "DSLX (Davi System: Lua XML): a JSX-like syntax for Lua."),
    ("PudimBasicsOpenGL", "C", "experimental", "Minimal 2D graphics library for Lua on OpenGL: windowing, rendering, textures, input, audio, text."),
    ("motosseraKernel", "Rust", "hobby", "Hand-made bare-metal kernel in Rust, with a pixel-drawn UI and a Rhai interpreter as its shell."),
    ("SixEyesDNS", "Python", "coursework", "Anomaly detection on DNS queries with autoencoders, to flag tunneling and data exfiltration."),
    ("caderno-do-davi", "TypeScript", "active", "Study notebook for my ECT/UFRN courses: short theory, simulations, quizzes and exercises."),
]
LIBRARIES = [
    ("loglua", "Lua", "Modular logging: sections, grouping, live mode, file output."),
    ("luaVirtualTypes", "Lua", "Symbolic (virtual) types for Lua."),
    ("PudimServerAPIs", "Lua", "Small, customizable HTTP servers."),
    ("PudimWeb", "Lua", "Web framework for Lua 5.4, React/Next.js style."),
    ("HFDSLX", "Lua", "HTML tag layer for Action-Chainsaw."),
    ("VectorAndMatrixSystemLua", "Lua", "N-dimensional vectors and matrices."),
]
ARCHIVE = [
    ("mathmancer", "Lua", "First game on my own engine, now its test bed."),
    ("puddingMoon", "Lua", "First language design attempt, pure Lua 5.4."),
    ("tic80-projetos", "Lua", "Old TIC-80 projects, 2020 to 2024."),
]
# Grupos do Stack: (rótulo, [(ícone em icons.json, nome, site)]). Cada item vira
# um SVG próprio dentro de um link, porque uma imagem só não leva vários links.
STACK = [
    ("languages", [("lua", "Lua", "https://www.lua.org"),
                   ("rust", "Rust", "https://www.rust-lang.org"),
                   ("typescript", "TypeScript", "https://www.typescriptlang.org"),
                   ("c", "C", "https://en.cppreference.com/w/c"),
                   ("python", "Python", "https://www.python.org"),
                   ("javascript", "JavaScript", "https://developer.mozilla.org/en-US/docs/Web/JavaScript"),
                   ("html5", "HTML", "https://developer.mozilla.org/en-US/docs/Web/HTML"),
                   ("css", "CSS", "https://developer.mozilla.org/en-US/docs/Web/CSS")]),
    ("web", [("react", "React", "https://react.dev"),
             ("nextdotjs", "Next.js", "https://nextjs.org"),
             ("astro", "Astro", "https://astro.build"),
             ("tailwindcss", "Tailwind CSS", "https://tailwindcss.com"),
             ("nodedotjs", "Node.js", "https://nodejs.org"),
             ("pnpm", "pnpm", "https://pnpm.io")]),
    ("systems", [("glfw", "GLFW", "https://www.glfw.org"),
                 ("rhai", "Rhai", "https://rhai.rs"),
                 ("qemu", "QEMU", "https://www.qemu.org"),
                 ("cmake", "CMake", "https://cmake.org"),
                 ("gnu", "GCC / Make", "https://gcc.gnu.org")]),
    ("ml & iot", [("pytorch", "PyTorch", "https://pytorch.org"),
                  ("mqtt", "MQTT", "https://mqtt.org"),
                  ("eclipsemosquitto", "Mosquitto", "https://mosquitto.org")]),
    ("tooling", [("git", "Git", "https://git-scm.com"),
                 ("github", "GitHub", "https://github.com"),
                 ("githubactions", "Actions", "https://github.com/features/actions"),
                 ("docker", "Docker", "https://www.docker.com"),
                 ("luarocks", "LuaRocks", "https://luarocks.org"),
                 ("archlinux", "Arch Linux", "https://archlinux.org"),
                 ("hyprland", "Hyprland", "https://hypr.land")]),
    ("editors", [("neovim", "Neovim", "https://neovim.io"),
                 ("vscode", "VS Code", "https://code.visualstudio.com"),
                 ("claude", "Claude Code", "https://claude.com/product/claude-code")]),
]
AREAS = ["language design & DSLs", "web frameworks & HTTP", "2D graphics",
         "kernels & low-level", "deep learning"]

with open(os.path.join(HERE, "icons.json"), encoding="utf-8") as _f:
    ICONS = json.load(_f)


def _lum(hexcolor):
    r, g, b = (int(hexcolor[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def icon_fill(slug, c):
    """A cor da marca, ou a cor do texto se ela some no fundo."""
    h = ICONS[slug]["hex"]
    # No escuro, cores apagadas somem; no claro, só as quase brancas.
    floor = 3 if _lum(c["bg"]) < 0.5 else 1.6
    return h if contrast(h, c["bg"]) >= floor else c["text"]


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>{body}</svg>\n')


def frame(w, h, c, r=8):
    return f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{r}" fill="{c["panel"]}" stroke="{c["border"]}"/>'


def t(x, y, s, size, fill, family=MONO, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def header(c, theme):
    W, H = 1200, 320
    b = [frame(W, H, c, 10)]
    b.append(f'<defs><pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse">'
             f'<path d="M24 0H0V24" fill="none" stroke="{c["grid"]}" stroke-opacity="0.05"/></pattern>'
             f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{c["panel"]}" stop-opacity="1"/>'
             f'<stop offset="0.55" stop-color="{c["panel"]}" stop-opacity="0.2"/><stop offset="1" stop-color="{c["panel"]}" stop-opacity="0"/></linearGradient></defs>')
    b.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="10" fill="url(#g)"/>')
    b.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="10" fill="url(#fade)"/>')
    # barra de título
    b.append(f'<path d="M1 40H{W-1}" stroke="{c["border"]}"/>')
    for i, col in enumerate((c["faint"],) * 3):
        b.append(f'<circle cx="{24 + i*18}" cy="20" r="5" fill="none" stroke="{col}"/>')
    b.append(t(84, 25, f"~/{USER}/README.md", 13, c["muted"]))
    b.append(t(W - 24, 25, "utf-8  ·  lf  ·  main", 13, c["muted"], anchor="end"))

    # texto
    b.append(t(56, 96, "// systems, graphics & language tooling", 17, c["accent"]))
    b.append(t(52, 160, "Davi", 68, c["text"], SANS, 600, extra='letter-spacing="-1.5"'))
    b.append(t(220, 160, f"@{USER}", 24, c["muted"]))
    rows = [("focus", "Lua runtimes, DSLs, web frameworks, 2D graphics"),
            ("stack", "Lua · Rust · TypeScript · C"),
            ("study", "Science & Technology, ECT/UFRN")]
    for i, (k, v) in enumerate(rows):
        y = 210 + i * 30
        b.append(t(56, y, k, 18, c["muted"]))
        b.append(t(150, y, v, 18, c["text"]))
    # cursor
    b.append(f'<rect x="56" y="{210 + 3*30 - 16}" width="10" height="20" fill="{c["accent"]}">'
             f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')

    # gráfico: curva de Lissajous com eixos
    cx, cy, rx, ry = 980, 180, 150, 104
    b.append(f'<g stroke="{c["faint"]}" stroke-width="1">'
             f'<path d="M{cx-rx-24} {cy}H{cx+rx+24}M{cx} {cy-ry-22}V{cy+ry+22}"/>')
    for k in range(-4, 5):
        x = cx + k * rx / 4
        y = cy + k * ry / 4
        b.append(f'<path d="M{x:.1f} {cy-4}V{cy+4}M{cx-4} {y:.1f}H{cx+4}"/>')
    b.append('</g>')
    b.append(f'<rect x="{cx-rx-24}" y="{cy-ry-22}" width="{2*rx+48}" height="{2*ry+44}" fill="none" stroke="{c["border"]}" stroke-dasharray="2 4"/>')
    pts = []
    n = 600
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        pts.append((cx + rx * math.sin(3 * a + math.pi / 2), cy - ry * math.sin(2 * a)))
    d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(n))
    b.append(f'<path d="{d}" fill="none" stroke="{c["faint"]}" stroke-width="1" stroke-opacity="0.6"/>')
    b.append(f'<path d="{d}" fill="none" stroke="{c["accent"]}" stroke-width="1.6" stroke-linecap="round" '
             f'stroke-dasharray="{length*0.18:.1f} {length*0.82:.1f}">'
             f'<animate attributeName="stroke-dashoffset" from="{length:.1f}" to="0" dur="9s" repeatCount="indefinite"/></path>')
    b.append(t(cx + rx + 16, cy + ry + 14, "x = sin(3t + π/2)   y = sin(2t)", 12, c["muted"], anchor="end"))
    return svg(W, H, "".join(b), f"Davi (@{USER}) — systems, graphics & language tooling")


def section(c, num, name, note):
    W, H = 1200, 64
    b = [t(0, 40, num, 14, c["accent"]), t(40, 40, name.upper(), 15, c["text"], weight=600, extra='letter-spacing="3"')]
    x0 = 40 + len(name) * 13.2 + 24
    b.append(f'<path d="M{x0:.0f} 35H{W - 24 - len(note)*7.8:.0f}" stroke="{c["border"]}"/>')
    b.append(t(W, 40, note, 13, c["muted"], anchor="end"))
    return svg(W, H, "".join(b), f"{num} {name}")


def icon(x, y, slug, c, size):
    """O ícone com o canto de cima à esquerda em (x, y)."""
    ic = ICONS[slug]
    if "svg" in ic:
        # Logo colorido do próprio projeto: um <svg> aninhado, com ids prefixados.
        inner = re.sub(r'id="([^"]+)"', rf'id="{slug}-\1"', ic["svg"].replace("xlink:href=", "href="))
        inner = re.sub(r'url\(#([^)]+)\)', rf'url(#{slug}-\1)', inner)
        inner = re.sub(r'href="#([^"]+)"', rf'href="#{slug}-\1"', inner)
        return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{ic["viewBox"]}">{inner}</svg>'
    return (f'<g transform="translate({x},{y}) scale({size / 24:.4f})">'
            f'<path d="{ic["path"]}" fill="{icon_fill(slug, c)}"/></g>')


def chip(c, slug, name, link=True):
    """Uma ferramenta: ícone e nome numa pílula. Sem ícone (as áreas), borda tracejada."""
    H, size = 34, 18
    tw = len(name) * 8.5
    if slug:
        W = round(12 + size + 8 + tw + 14)
        body = icon(12, (H - size) / 2, slug, c, size) + t(12 + size + 8, 22, name, 14, c["text"])
    else:
        W = round(14 + tw + 14)
        body = t(14, 22, name, 14, c["muted"])
    dash = '' if link else ' stroke-dasharray="3 3"'
    edge = f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="{c["panel"]}" stroke="{c["border"]}"{dash}/>'
    return svg(W, H, edge + body, name)


def group_label(c, label, count):
    W, H = 420, 30
    body = (f'<rect x="1" y="11" width="6" height="6" fill="{c["accent"]}"/>'
            + t(16, 19, label, 13, c["muted"], extra='letter-spacing="1.5"')
            + t(16 + len(label) * 9.3 + 10, 19, f"[{count}]", 12, c["faint"]))
    return svg(W, H, body, label)


def link_button(c, kind, text, url):
    H, size = 40, 20
    label = kind
    W = round(14 + size + 10 + len(label) * 8.6 + 14 + len(text) * 8 + 12 + 12 + 14)
    if kind == "linkedin":
        ic = (f'<rect x="14" y="{(H - size) / 2}" width="{size}" height="{size}" rx="4" fill="#0a66c2"/>'
              + t(14 + size / 2, H / 2 + 5, "in", 13, "#ffffff", SANS, 700, anchor="middle"))
    else:  # site: um globo
        cx, cy, r = 14 + size / 2, H / 2, size / 2 - 1
        ic = (f'<g fill="none" stroke="{c["accent"]}" stroke-width="1.4"><circle cx="{cx}" cy="{cy}" r="{r}"/>'
              f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 0.45:.1f}" ry="{r}"/><path d="M{cx - r} {cy}H{cx + r}"/></g>')
    x = 14 + size + 10
    body = ic + t(x, 25, label, 14, c["text"], weight=600)
    x += len(label) * 8.6 + 14
    body += f'<path d="M{x - 7:.0f} 12V28" stroke="{c["border"]}"/>' + t(x, 25, text, 13, c["muted"])
    body += t(W - 14, 25, "↗", 14, c["accent"], anchor="end")
    edge = f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{c["panel"]}" stroke="{c["border"]}"/>'
    return svg(W, H, edge + body, f"{kind}: {text}")


STATUS = {"active": "active", "early": "early stage", "experimental": "experimental",
          "hobby": "hobby", "coursework": "coursework", "lib": "library", "archive": "archive"}


def card(c, theme, name, lang, status, desc, W=590, H=170, size=19, wrap=54):
    b = [frame(W, H, c)]
    b.append(t(24, 44, name, 22, c["text"], weight=600))
    label = STATUS.get(status, status)
    pw = len(label) * 9 + 24
    b.append(f'<rect x="{W-24-pw:.0f}" y="22" width="{pw:.0f}" height="28" rx="14" fill="none" stroke="{c["accent"]}" stroke-opacity="0.7"/>')
    b.append(t(W - 24 - pw / 2, 41, label, 15, c["accent"], anchor="middle"))
    for i, line in enumerate(textwrap.wrap(desc, wrap)[:2]):
        b.append(t(24, 86 + i * 26, line, size, c["muted"], SANS))
    b.append(icon(24, H - 44, LANG_ICON[lang], c, 20))
    b.append(t(54, H - 28, lang, 16, c["muted"]))
    return svg(W, H, "".join(b), f"{name}: {desc}")


def small(c, theme, name, lang, desc):
    W, H = 390, 130
    b = [frame(W, H, c)]
    b.append(t(20, 40, name if len(name) <= 26 else name[:24] + "…", 19, c["text"], weight=600))
    for i, line in enumerate(textwrap.wrap(desc, 38)[:2]):
        b.append(t(20, 74 + i * 24, line, 17, c["muted"], SANS))
    b.append(icon(W - 42, 20, LANG_ICON[lang], c, 22))
    return svg(W, H, "".join(b), f"{name}: {desc}")


def write(theme, fname, content):
    path = os.path.join(HERE, theme, fname)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def pic(fname, alt, width=None, href=None):
    w = f' width="{width}"' if width else ""
    img = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/{fname}">'
           f'<img src="assets/light/{fname}" alt="{escape(alt)}"{w}></picture>')
    return f'<a href="{href}">{img}</a>' if href else img


def stats(kind, theme):
    c = THEMES[theme]
    colors = (f"bg_color={c['bg'][1:]}&title_color={c['text'][1:]}&text_color={c['muted'][1:]}"
              f"&icon_color={c['accent'][1:]}&border_color={c['border'][1:]}&border_radius=8")
    base = "https://github-stats-extended.vercel.app/api"
    if kind == "langs":
        return f"{base}/top-langs?username={USER}&layout=compact&langs_count=8&card_width=360&{colors}"
    return f"{base}?username={USER}&show_icons=true&include_all_commits=true&card_width=480&{colors}"


def stats_pic(kind, alt, height):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{escape(stats(kind, "dark"))}">'
            f'<img src="{escape(stats(kind, "light"))}" alt="{alt}" height="{height}"></picture>')


def chip_id(slug, name):
    return slug or "area-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def readme():
    repo = lambda n: f"https://github.com/{USER}/{n}"
    out = ['<!-- Gerado por assets/build.py: edite os dados lá e rode o script. -->', "",
           f'<p align="center">{pic("header.svg", f"Davi (@{USER}): systems, graphics & language tooling", "100%")}</p>', "",
           '<p align="center">',
           "  " + "&nbsp;\n  ".join(pic(f"link-{k}.svg", f"{k}: {txt}", href=url) for k, txt, url in LINKS),
           '</p>', "", "<br>", "",
           pic("s-stack.svg", "01 Stack", "100%"), ""]
    for gi, (label, items) in enumerate(STACK + [("areas", [(None, a, None) for a in AREAS])]):
        out.append("<p>")
        out.append("  " + pic(f"stack/g{gi}.svg", label) + "<br>")
        for slug, name, url in items:
            out.append("  " + pic(f"stack/{chip_id(slug, name)}.svg", name, href=url))
        out.append("</p>")
    out += ["", "<br>", "", pic("s-work.svg", "02 Selected work", "100%"), "", '<p align="center">']
    for i, (name, *_ , desc) in enumerate(PROJECTS):
        out.append("  " + pic(f"p-{name}.svg", f"{name}: {desc}", "49%", repo(name)) + ("&nbsp;" if i % 2 == 0 else "<br>"))
    out += ["</p>", "", "<br>", "", pic("s-libs.svg", "03 Libraries", "100%"), "", '<p align="center">']
    for i, (name, _, desc) in enumerate(LIBRARIES):
        out.append("  " + pic(f"l-{name}.svg", f"{name}: {desc}", "32.5%", repo(name)) + ("<br>" if i % 3 == 2 else "&nbsp;"))
    out += ["</p>", "", "<br>", "", pic("s-archive.svg", "04 Archive", "100%"), "", '<p align="center">']
    for i, (name, _, desc) in enumerate(ARCHIVE):
        out.append("  " + pic(f"l-{name}.svg", f"{name}: {desc}", "32.5%", repo(name)) + ("<br>" if i % 3 == 2 else "&nbsp;"))
    out += ["</p>", "", "<br>", "", pic("s-metrics.svg", "05 Metrics", "100%"), "", '<p align="center">',
            "  " + stats_pic("stats", "GitHub stats", 165) + "&nbsp;",
            "  " + stats_pic("langs", "Most used languages", 165),
            "</p>", ""]
    with open(os.path.join(HERE, "..", "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))


def main():
    for theme, c in THEMES.items():
        write(theme, "header.svg", header(c, theme))
        write(theme, "s-stack.svg", section(c, "01", "Stack", "languages / libraries / tools"))
        write(theme, "s-work.svg", section(c, "02", "Selected work", "active & recent"))
        write(theme, "s-libs.svg", section(c, "03", "Libraries", "lua"))
        write(theme, "s-archive.svg", section(c, "04", "Archive", "experiments / on hold"))
        write(theme, "s-metrics.svg", section(c, "05", "Metrics", "github-stats-extended"))
        groups = STACK + [("areas", [(None, a, None) for a in AREAS])]
        for gi, (label, items) in enumerate(groups):
            write(theme, f"stack/g{gi}.svg", group_label(c, label, len(items)))
            for slug, name, url in items:
                write(theme, f"stack/{chip_id(slug, name)}.svg", chip(c, slug, name, link=bool(url)))
        for k, txt, url in LINKS:
            write(theme, f"link-{k}.svg", link_button(c, k, txt, url))
        for name, lang, status, desc in PROJECTS:
            write(theme, f"p-{name}.svg", card(c, theme, name, lang, status, desc))
        for name, lang, desc in LIBRARIES + ARCHIVE:
            write(theme, f"l-{name}.svg", small(c, theme, name, lang, desc))
    readme()


if __name__ == "__main__":
    main()
