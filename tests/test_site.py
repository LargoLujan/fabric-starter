"""The guide goes in one path, the same in the two languages, and the web pages come from it. Everything happens inside VS Code, and each step says where."""
import html
import importlib.util
import json
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOP = "https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code"
FOLDER = {"en": "fabric-projects", "es": "proyectos-fabric"}
ON_GITHUB = ["README.md", "README.es.md", "guide/en.md", "guide/es.md"]
in_both = pytest.mark.parametrize("lang", ["en", "es"])


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def site():
    """The program that builds the pages."""
    spec = importlib.util.spec_from_file_location("site_build", ROOT / "site/build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def steps(lang):
    """The five steps of the web page, one by one."""
    return re.findall(r'<section id="step-\d".+?</section>', read("site/public/es/index.html" if lang == "es" else "site/public/index.html"), re.S)


def part(lang, number, step=None):
    """A part of the guide, or one of its steps."""
    text = re.split(r"\n## ", read(f"guide/{lang}.md"))[number]
    return text if step is None else re.split(r"\n### ", text)[step]


def the_line(lang):
    """The one that says which programs you have."""
    return re.search(r"```powershell\n('claude'.+)\n```", read(f"guide/{lang}.md"))[1]


def in_order(text, *parts):
    places = [text.index(part) for part in parts]
    assert places == sorted(places), parts


@in_both
def test_the_picture_of_the_window_is_in_the_guide_and_in_the_page(lang):
    picture = read(f"images/vscode-{lang}.svg")
    says = html.unescape(re.search(r'aria-label="([^"]+)"', picture)[1])
    assert read(f"site/public/art/vscode-{lang}.svg") == picture and f">{FOLDER[lang]}</text>" in picture
    assert f"![{says}](../images/vscode-{lang}.svg)" in read(f"guide/{lang}.md")
    src, alt = re.search(r'<img src="([^"]+)" alt="([^"]+)"', steps(lang)[0]).groups()
    assert src.endswith(f"art/vscode-{lang}.svg") and html.unescape(alt) == says


@in_both
def test_first_the_chat_then_the_terminal_and_then_the_line(lang):
    guide, page, line = read(f"guide/{lang}.md"), steps(lang), the_line(lang)
    in_order(guide, "](https://code.visualstudio.com/)", SHOP, "Terminal → New Terminal", line, "\n### 2. ", "\nwinget install", "\nfab auth login", "\n### 3. ")
    in_order(page[0], 'href="https://code.visualstudio.com/"', 'href="vscode:extension/anthropic.claude-code"', "Terminal → New Terminal", html.escape(line, quote=False), 'value="claude"')
    assert html.unescape(re.search(r'<pre class="to-terminal"[^>]*><code>(.+?)</code></pre>', "".join(page))[1]) == line  # the first one to copy
    in_order(read("README.es.md" if lang == "es" else "README.md"), "](https://code.visualstudio.com/)", SHOP, "Terminal → New Terminal", "\nclaude plugin install", "File → Open Folder", "\n/fabric-starter:new-project\n")


@in_both
def test_the_ticks_are_the_programs_of_the_line_and_each_one_has_its_part_in_step_two(lang):
    ticks = re.findall(r'name="have" value="(\w+)"><span><b>([^<]+)</b>', steps(lang)[0])
    assert [name for name, _ in ticks] == ["fabric", "claude_plan", *re.findall(r"'(\w+)'", the_line(lang).split("|")[0]), "guide"]
    assert {name for name, _ in ticks} == set(" ".join(re.findall(r'data-need="([^"]+)"', steps(lang)[1])).split())
    name, apart = {"en": ("Claude Code, the program", "The extension does not count: it only adds the chat"), "es": ("Claude Code, el programa", "La extensión no cuenta: solo pone el chat")}[lang]
    assert dict(ticks)["claude"] == name and apart in steps(lang)[0] and f"| {name} (`claude`) |" in read(f"guide/{lang}.md") and apart in read(f"guide/{lang}.md")


@in_both
def test_winget_installs_the_three_programs_in_one_line(lang):
    """Claude Code too: on a clean Windows, its own installer does not add its folder to the PATH, and claude is not found."""
    programs = {"claude": "Anthropic.ClaudeCode", "git": "Git.Git", "python": "Python.Python.3.12"}
    line, block = "winget install " + " ".join(programs.values()), re.search(r"<code>(winget install.+?)</code></pre>", steps(lang)[1])[1]
    assert f"\n{line}\n" in read(f"guide/{lang}.md") and re.sub("<[^>]+>", "", block) == line
    assert dict(re.findall(r'data-need="(\w+)"> ([\w.]+)<', block)) == programs  # and the page gives only what is missing


@in_both
def test_the_page_has_the_links_that_the_guide_gives_to_begin(lang):
    begin = part(lang, 1, 1) + part(lang, 1, 2)
    links = [link for link in re.findall(r"\]\((https://[^)]+)\)", begin) if link != SHOP and "/fabric-starter/" not in link]  # the page opens the extension in VS Code
    assert len(links) == 5 and all(f'href="{link}"' in "".join(steps(lang)[:2]) for link in links), links


@in_both
def test_the_folder_and_the_chat_open_with_the_mouse_and_then_they_only_paste(lang):
    """As in the video: the folder and the chat are the end of what is done once, and the last step is only the command."""
    guide, page, last = part(lang, 1, 2), steps(lang)[1], steps(lang)[4]
    assert "mkdir" not in guide + page + last and last.count("<pre") == 1 and "File → Open Folder" not in last
    in_order(guide, "\nfab auth login", "\nclaude plugin list", "File → Open Folder", f"`{FOLDER[lang]}`", "Trust folder")
    in_order(page, 'id="login"', "claude plugin list", "File → Open Folder", f"<code>{FOLDER[lang]}</code>", "Trust folder")
    in_order(last, 'id="command">/fabric-starter:new-project ', "File → Open Recent")
    back = {"en": "when-you-come-back-another-day", "es": "cuando-vuelvas-otro-día"}[lang]  # how to come back is in part 2, and the parts that come later send there too
    in_order(part(lang, 2, 11), "File → Open Recent", "Session history")
    assert f'#{back}">' in last and all(f"(#{back})" in part(lang, number) for number in (1, 4, 5))


@in_both
def test_after_part_one_each_answer_goes_on_in_its_place(lang, site):
    """The example goes to part 2, and each source to its own case in part 3."""
    here = ROOT / "site/public" / site.FOLDERS[lang][0]
    for where in ("then", "main"):
        ends = re.findall(rf"""<[ap] class="{where}" data-when='(.+?)'.*?href="([^"#]+)#?([^"]*)">""", steps(lang)[4])
        assert [json.loads(html.unescape(when))["from"] for when, _, _ in ends] == [[one["id"]] for one in site.route.ORIGIN["options"]]
        for (when, page, place), one in zip(ends, site.route.ORIGIN["options"]):
            text = (here / page).read_text(encoding="utf-8")
            assert (page.endswith(site.FOLDERS[lang][2].split("/")[-2] + "/index.html") and not place) if one["id"] == "example" else f'class="pick" id="{place}" data-from="{one["id"]}"' in text, one["id"]


@in_both
def test_an_old_link_goes_to_the_step_that_has_it_now(lang, site):
    """The page had everything in one place. An address that somebody kept goes on working, also when the guide gets more steps."""
    here = ROOT / "site/public" / site.FOLDERS[lang][0]
    moved = json.loads(html.unescape(re.search(r'<main data-moved="([^"]+)"', (here / "index.html").read_text(encoding="utf-8"))[1]))
    assert moved.keys() == site.MOVED[lang].keys() and len(moved) == 14
    for old, address in moved.items():
        page, place = address.split("#")
        found = re.search(rf'<section class="stage" id="{re.escape(place)}">.*?<h2[^>]*>(.+?)</h2>', (here / page).read_text(encoding="utf-8"), re.S)
        assert found and html.unescape(found[1]) == site.MOVED[lang][old], old


@in_both
def test_the_guide_goes_in_stages_because_each_video_has_its_own_parts(lang, site):
    """The second stage, the first project, is “part one” in its video. With the same word for both, a number would mean two things."""
    word, taken = {"en": ("stage", "part"), "es": ("etapa", "parte")}[lang]
    pages = [read(f"site/public/{folder}index.html") for folder in site.FOLDERS[lang]]
    for text in (read(f"guide/{lang}.md"), read({"en": "README.md", "es": "README.es.md"}[lang]), *pages):
        assert re.search(rf"\b{word} \d", text, re.I) and not re.search(rf"\b{taken} \d", text, re.I)


@in_both
def test_the_videos_and_the_guide_are_one_path(lang, site, monkeypatch):
    """Each part goes in the order of its video. The day that the videos are public, each part and each step takes you to its minute. Until then, nothing speaks of them."""
    for number in range(1, 6):
        minutes = [[site.seconds(one) for one in re.findall(r"<!-- video \d ([\d:]+) -->", step)] for step in part(lang, number).split("\n### ")]
        minutes = [one for step in minutes for one in (step[:1] if number == 3 else step)]  # in part 3 each one opens only the place where their data is
        assert minutes == sorted(minutes), number
    alone = [(number, step.split(".")[0]) for number in range(1, 6) for step in part(lang, number).split("\n### ")[1:] if "<!-- video " not in step]
    assert alone == [(2, "11"), (3, "7")]  # the end of the first project, and the plan with your own data, which goes as the one of the café
    monkeypatch.setitem(site.VIDEOS, lang, {})
    assert not any('class="film"' in page or "frame-src" in page for page in (site.cover(lang), *(site.page(lang, number) for number in range(2, 6))))
    monkeypatch.setitem(site.VIDEOS, lang, {number: f"https://video.example/{number}" for number in site.FILMS})
    cover, pages = site.cover(lang), {number: site.page(lang, number) for number in range(2, 6)}
    way = re.findall(r"<li>.*?</li>", re.search(r'<ol class="way">.*?</ol>', cover)[0])
    player = re.search(r"https://[\w.-]+(?=/embed)", read("site/public/guide.js"))[0]  # guide.js opens the minute over the page, and the page has to let it
    assert all(f"frame-src {player}" in page.split("</head>")[0] for page in (cover, *pages.values()))
    first = {number: next(film for film, parts in site.FILMS.items() if number in parts) for number in range(1, 6)}
    assert len(way) == 5 and all(f'href="https://video.example/{first[number]}?t=' in one for number, one in enumerate(way, 1))
    for number, page in pages.items():
        assert f'href="https://video.example/{first[number]}?t=' in page.split("<main")[0]  # at the top of the part
        assert page.split("<main")[1].count('class="film"') == part(lang, number).count("<!-- video ")


@in_both
def test_it_says_how_to_paste_and_how_to_know_that_it_went_well(lang):
    """The button Copy leaves out the last line break: without Enter, the last line does not run."""
    have_it = {"en": "“{}”", "es": "«{}»"}[lang].format(re.search(r'\{ "([^(]+) \(', the_line(lang))[1])  # what the line of step 1 answers
    for first, second in ((part(lang, 1, 1), part(lang, 1, 2)), steps(lang)[:2]):
        first, second = (re.sub(r"\*\*|</?(?:b|strong)>", "", text) for text in (first, second))
        in_order(first, "Ctrl+V", {"en": "press Enter", "es": "pulsa Intro"}[lang], "'claude'")
        in_order(second, "winget install", "PS", "claude plugin install", "Paste as one line", "Interactive with a web browser", have_it)


@in_both
def test_what_starts_with_a_slash_goes_in_the_chat(lang):
    rule = {"en": "What you say to Claude goes in the chat. In the terminal, only what you install.", "es": "Lo que le dices a Claude va en el chat. En el terminal, solo lo de instalar."}[lang]
    assert rule in part(lang, 1, 5) and rule in steps(lang)[4]
    before = re.findall(r"([^\n]+)\n\n```\n/fabric-starter:", read("README.es.md" if lang == "es" else "README.md"))
    assert len(before) == 4 and all("chat" in one for one in before), before
    guide = read(f"guide/{lang}.md")
    commands = list(re.finditer(r"\n```\n/fabric-starter:([\w-]+)", guide))
    assert {one[1] for one in commands} == {one.name for one in (ROOT / "skills").iterdir()}
    for one in commands:  # the last thing said about the place is that it is the chat
        assert "chat" in re.findall(r"\n\*[^*\n]+\*\n|[^\n]*\bchat\b[^\n]*", guide[:one.start()])[-1], one[0]


@in_both
def test_the_data_has_its_three_warnings_where_it_is_chosen(lang):
    allowed, gateway = {"en": ("permission", "gateway"), "es": ("permiso", "puerta de enlace")}[lang]
    in_order(steps(lang)[2], 'name="from"', allowed)
    assert allowed in part(lang, 1, 3) and allowed in part(lang, 3, 0) and "100 MB" in part(lang, 3, 1) and re.search(rf"\n#### 3\. .*{gateway}", part(lang, 3, 2))


def shape(lang):
    """The guide without its words: the parts, the steps, the pictures, the tables, the talks with Claude and the marks for the web."""
    kinds = r"#+ (?=\d)|#+|> \*\*Claude|> \*\*(?:You|Tú)|\*\*(?:What to check|Qué comprobar)|- \*\*|- |\d+\. |!\[|\*(?!\*)|```.*|<!-- \w+(?: \d| [a-z_ ]+)?"
    lines = [line for line in read(f"guide/{lang}.md").split("\n") if line and not line.startswith("> **¿Te sale en inglés?")]  # that one is only for who reads in Spanish
    return ["|" * line.count("|") if line.startswith("|") else re.match(kinds + "|", line)[0].replace("Tú", "You").replace("Qué comprobar", "What to check") if not line.startswith("<!-- group") else "group" for line in lines]


def test_the_two_languages_go_in_the_same_order():
    assert shape("en") == shape("es")


@in_both
def test_each_step_says_where_you_are(lang):
    """In the terminal, in the chat, in Fabric or on the page; or that it is only to read, or only for some."""
    assert not re.search(r"\*[^*\n]+\* \*[^*\n]", read(f"guide/{lang}.md")), "GitHub joins two labels that have only a space between them"
    for number in range(1, 6):
        for step in re.split(r"\n### ", part(lang, number))[1:]:
            places = re.findall(r"^\*([^*\n]+)\*$", step, re.M)
            small = len(re.findall(r"^#### \d+\. ", step, re.M))
            assert places and (len(places) >= small or places[0].startswith(("Only", "Solo"))), step.split("\n")[0]


@in_both
def test_the_numbers_of_the_café_are_the_ones_of_the_example(lang):
    """What the guide says that has to come out is what comes out of the files that it brings."""
    name, sep, comma = {"en": ("sales", ",", "."), "es": ("ventas", ";", ",")}[lang]
    second, live = {"en": ("sales_day_2", "live_sales"), "es": ("ventas_dia_2", "ventas_directo")}[lang]

    def rows(file):
        lines = read(f"skills/new-project/example/{lang}/{file}.csv").lstrip("\ufeff").split("\n")[1:]
        return [line.split(sep) for line in lines if line]

    def total(sales):
        return round(sum(int(units) * float(price.replace(",", ".")) for *_, units, price in sales), 1)

    def say(number):
        return f"{number:,}".translate({ord(","): "." if comma == "," else ",", ord("."): comma})

    came = rows(name)
    kept = {row[0]: row for row in came if row[-2]}
    merged = {**kept, **{row[0]: row for row in rows(second)}}
    first, fourth, fifth = part(lang, 2), part(lang, 4), part(lang, 5)
    assert f"**{len(came)}**" in first and f"{len(came)} − 6 − 1 = {len(kept)}" in first and say(total(kept.values())) in first and say(sum(int(row[-2]) for row in kept.values())) in first
    for one in (merged.values(), [*kept.values(), *rows(second)], rows(second)):  # update, append and overwrite
        assert say(total(one)) in fourth, total(one)
    one, two, three = (rows(f"{live}_{number}") for number in (1, 2, 3))
    everything = {row[0]: row for row in one + two + three if row[1]}
    assert say(total(one)) in fifth and say(total({row[0]: row for row in one + two}.values())) in fifth and say(total(everything.values())) in fifth
    assert f"{len(one + two + three)} = {len(everything)} + 1 + 1" in fifth
    assert {"en": "{}, {} and {} |", "es": "{}, {} y {} |"}[lang].format(len(one), len(two), len(three)) in fifth  # what each batch brings, to add it up


@in_both
def test_the_café_is_there_until_the_last_stage(lang):
    """Stages 4 and 5 go on with it. Before that, who is told how to delete everything is told first to wait. And stage 4 says its name: stage 3 has built another project in the same chat."""
    delete, name = {"en": ("“delete everything”", "“with Coffee sales”"), "es": ("«bórralo todo»", "«con Ventas café»")}[lang]
    word = {"en": "stage", "es": "etapa"}[lang]
    in_order(part(lang, 2, 11), f"{word}s 4 ", delete)
    in_order(part(lang, 4, 14), {"en": "Do nothing", "es": "No hagas nada"}[lang], {"en": "> **You:** Stop the schedule", "es": "> **Tú:** Quita el horario"}[lang], f"[{word} 5](", delete)  # who likes the schedule keeps it
    in_order(part(lang, 4, 4), name, "/fabric-starter:new-data")


@pytest.mark.parametrize("name, step", [("README.md", "/fabric-starter/#step-2)"), ("README.es.md", "/fabric-starter/es/#step-2)")])
def test_the_readme_says_all_that_you_need_and_where_to_install_it(name, step):
    needs = next(part for part in read(name).split("\n## ") if SHOP in part)
    in_order(needs, "Windows", "Claude Console", SHOP, "fab auth login", step)


def test_in_spanish_a_menu_has_its_two_names():
    """VS Code can be in either language."""
    for text, menu in ((read("guide/es.md") + read("README.es.md"), r"\*\*(?:File|Terminal) → [^*]+\*\*(.{10})"), ("".join(steps("es")), r"<strong>(?:File|Terminal) → [^<]+</strong>(.{10})")):
        after = re.findall(menu, text)
        assert len(after) >= 3 and all(re.match(r"(?: \(|, )(?:Archivo|Nuevo)", one) for one in after), after


@pytest.mark.parametrize("name", ON_GITHUB)
def test_github_has_only_links_that_it_opens(name):
    assert SHOP in read(name) and "vscode:" not in read(name)  # that kind of link is for the web page


def test_nobody_is_sent_to_a_powershell_window():
    """Only the text beside the video can name it: it says how the video installs it."""
    for text in [read(name).replace("```powershell\n", "") for name in ON_GITHUB] + steps("en") + steps("es"):
        assert "powershell" not in text.lower() and not re.search(r"\birm\b|install\.ps1", text)
