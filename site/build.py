"""Build the web page of the guide from guide/en.md and guide/es.md, with the pictures of images/.

Usage: pip install markdown && python site/build.py
"""
import html
import pathlib
import re
import shutil

import markdown

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "site/public"
REPO = "https://github.com/LargoLujan/fabric-starter"
AUTHOR = "https://manuellujanvilchez.onrender.com/"
WEB = AUTHOR + "fabric-starter/"  # where site/public is published
# The videos live next to the published site, in videos/, so that cloning this repository stays small
YOUTUBE = {"en": "https://youtu.be/ljSnYqM11Oo", "es": "https://youtu.be/d8v23h_BSXk"}
# Only its own files: no inline scripts or styles, no other servers
POLICY = "default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; media-src 'self'; base-uri 'none'; form-action 'none'"
TEXT = {
    "en": dict(start="Start with step 1", code="See the code", copy="Copy", copied="Copied", nav="Steps", author="Website of Manuel Luján Vílchez", language="Language",
               video="Watch it first", length="Three minutes: what it does, how to install it and how a project goes, step by step. The voice is mine, generated with AI.", youtube="Watch it on YouTube",
               alt="A conversation: Claude asks where the data is, shows the plan with every name, builds bronze, shows that 371 rows came in and 371 arrived, and waits for a yes before silver.",
               foot="Made by", rights="MIT license, except the pixel art and the pixel font. Not affiliated with Microsoft or Anthropic."),
    "es": dict(start="Empezar por el paso 1", code="Ver el código", copy="Copiar", copied="Copiado", nav="Pasos", author="Web de Manuel Luján Vílchez", language="Idioma",
               video="Míralo en vídeo", length="Tres minutos: qué hace, cómo se instala y cómo va un proyecto, paso a paso. La voz es la mía, generada con IA.", youtube="Verlo en YouTube",
               alt="Una conversación: Claude pregunta dónde están los datos, enseña el plan con cada nombre, monta bronze, enseña que entraron 371 filas y llegaron 371, y espera un sí antes de silver.",
               foot="Hecho por", rights="Licencia MIT, salvo el pixel art y la letra pixel. Sin relación con Microsoft ni Anthropic."),
}


def page(lang):
    t = TEXT[lang]
    up = "" if lang == "en" else "../"
    source = (ROOT / f"guide/{lang}.md").read_text(encoding="utf-8")
    source = re.sub(r"\n!\[[^\]]*\]\(\.\./images/conversation-\w+\.svg\)\n", "\n", source)  # it is already at the top of the page
    source = source.replace("](../images/", f"]({up}art/")
    title, rest = re.match(r"# (.+?)\n\n(.*)", source, re.S).groups()
    intro, body = rest.split("\n## ", 1)
    nav, sections = [], []
    for number, part in enumerate(body.split("\n## ")):
        heading, text = part.split("\n", 1)
        step = re.match(r"(\d+)\. (.+)", heading)
        anchor = f"step-{step[1]}" if step else f"part-{number}"
        content = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
        content = content.replace("<table>", '<table class="stack">')
        content = re.sub(r'<img alt="([^"]*)" src="([^"]*)" />', r'<img src="\2" alt="\1" loading="lazy">', content)
        name = step[2] if step else heading
        nav.append(f'<a href="#{anchor}">{step[1] + " · " if step else ""}{html.escape(name)}</a>')
        sections.append(f'<section id="{anchor}" class="band"><div class="row"><h2>{f"<b>{step[1]}</b>" if step else ""}<span>{html.escape(name)}</span></h2><div class="text">{content}</div></div></section>')
    other = f'{up}{"es/" if lang == "en" else ""}index.html'
    here = ' aria-current="true"'
    languages = "".join(f'<a lang="{code}" href="{"#top" if code == lang else other}"{here if code == lang else ""}>{code.upper()}</a>' for code in ("es", "en"))
    media = f"{up}../videos/fabric-starter-{lang}"
    video = f'''<div class="band video"><div class="row"><div><h2><span>{t["video"]}</span></h2><p>{t["length"]}</p><p><a href="{YOUTUBE[lang]}">{t["youtube"]}</a></p></div>
<video controls playsinline preload="none" width="1920" height="1080" poster="{up}art/video-{lang}.webp"><source src="{media}.mp4" type="video/mp4"><track kind="captions" srclang="{lang}" label="{"English" if lang == "en" else "Español"}" src="{media}.vtt"></video></div></div>
'''
    lead, *more = intro.strip().split("\n\n")  # the first paragraph describes the page; the rest, such as a link to the other guide, goes below it
    first = re.sub(r"\s+", " ", lead).strip()
    also = markdown.markdown("\n\n".join(more)).replace("<p>", '<p class="intro">')
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{POLICY}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(first)}">
<meta name="author" content="Manuel Luján Vílchez">
<link rel="canonical" href="{WEB}{"es/" if lang == "es" else ""}">
<link rel="alternate" hreflang="en" href="{WEB}">
<link rel="alternate" hreflang="es" href="{WEB}es/">
<meta name="theme-color" content="#0b1020">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(first)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{WEB}{"es/" if lang == "es" else ""}">
<meta property="og:image" content="{WEB}art/cover-{lang}.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}art/icon.png" type="image/png">
<link rel="preload" href="{up}fonts/pixel.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{up}style.css">
</head>
<body id="top" data-copy="{t["copy"]}" data-copied="{t["copied"]}">
<div class="progress" aria-hidden="true"><span></span></div>
<header class="bar"><a class="brand" href="{AUTHOR}" aria-label="{t["author"]}"><img src="{up}art/icon.png" alt="" width="28" height="28">MLV</a>
<nav aria-label="{t["nav"]}">{"".join(nav)}</nav>
<div class="lang" role="group" aria-label="{t["language"]}">{languages}</div></header>
<div class="band hero"><canvas id="scene" width="480" height="270" aria-hidden="true"></canvas><div class="row">
<div><h1>{html.escape(title)}</h1><p class="intro">{html.escape(first)}</p>{also}
<p class="go"><a class="main" href="#step-1">{t["start"]}</a><a href="{REPO}">{t["code"]}</a></p>
<div class="desk" aria-hidden="true"><img src="{up}art/desk.webp" alt=""></div></div>
<figure><img src="{up}art/conversation-{lang}.svg" alt="{html.escape(t["alt"])}" width="804" height="560"></figure></div></div>
{video}<main>{"".join(sections)}</main>
<footer class="band"><p>{t["foot"]} <a href="{AUTHOR}">Manuel Luján Vílchez</a>. {t["rights"]}</p></footer>
<script src="{up}art/scene-data.js"></script>
<script src="{up}art/scene.js"></script>
<script src="{up}guide.js"></script>
</body>
</html>
'''


if __name__ == "__main__":
    (OUT / "es").mkdir(parents=True, exist_ok=True)
    for picture in (ROOT / "images").glob("*.svg"):
        if not picture.name.startswith("cover-"):
            shutil.copyfile(picture, OUT / "art" / picture.name)
    for lang, path in (("en", "index.html"), ("es", "es/index.html")):
        (OUT / path).write_text(page(lang), encoding="utf-8", newline="\n")
    print("Built", OUT)
