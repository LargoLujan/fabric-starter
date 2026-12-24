"""Everything happens inside VS Code: the guide, the README and the web page say it in the same order, and the picture of the window is in the two languages."""
import html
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


def steps(lang):
    """The five steps of the web page, one by one."""
    return re.findall(r'<section id="step-\d".+?</section>', read("site/public/es/index.html" if lang == "es" else "site/public/index.html"), re.S)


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
    in_order(guide, "](https://code.visualstudio.com/)", SHOP, "Terminal → New Terminal", line, "\n## 2. ", "winget install", "fab auth login", "\n## 3. ")
    in_order(page[0], 'href="https://code.visualstudio.com/"', 'href="vscode:extension/anthropic.claude-code"', "Terminal → New Terminal", html.escape(line), 'value="claude"')
    assert html.unescape(re.search(r"<pre><code>(.+?)</code></pre>", "".join(page))[1]) == line  # the first one to copy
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
    line, block = "winget install " + " ".join(programs.values()), re.search(r"<pre><code>(winget install.+?)</code></pre>", steps(lang)[1])[1]
    assert f"\n{line}\n" in read(f"guide/{lang}.md") and re.sub("<[^>]+>", "", block) == line
    assert dict(re.findall(r'data-need="(\w+)"> ([\w.]+)<', block)) == programs  # and the page gives only what is missing


@in_both
def test_the_page_has_the_links_that_the_guide_gives_to_begin(lang):
    begin = read(f"guide/{lang}.md").split("\n## 1. ")[1].split("\n## 3. ")[0]
    links = [link for link in re.findall(r"\]\((https://[^)]+)\)", begin) if link != SHOP and "/fabric-starter/" not in link]  # the page opens the extension in VS Code
    assert len(links) == 3 and all(f'href="{link}"' in "".join(steps(lang)[:2]) for link in links), links


@in_both
def test_the_last_step_opens_the_folder_and_the_chat_with_the_mouse(lang):
    guide, page = read(f"guide/{lang}.md").split("\n## 5. ")[1].split("\n## ")[0], steps(lang)[4]
    assert "mkdir" not in guide + page and page.count("<pre") == 1
    in_order(guide, "File → Open Folder", f"`{FOLDER[lang]}`", "Trust folder", "\n/fabric-starter:new-project ", "File → Open Recent", f'cd "$HOME\\{FOLDER[lang]}"')
    in_order(page, "File → Open Folder", f"<code>{FOLDER[lang]}</code>", "Trust folder", 'id="command">/fabric-starter:new-project ', "File → Open Recent")


def test_in_spanish_a_menu_has_its_two_names():
    """VS Code can be in either language."""
    for text, menu in ((read("guide/es.md") + read("README.es.md"), r"\*\*(?:File|Terminal) → [^*]+\*\*(.{10})"), ("".join(steps("es")), r"<b>(?:File|Terminal) → [^<]+</b>(.{10})")):
        after = re.findall(menu, text)
        assert len(after) >= 3 and all(re.match(r"(?: \(|, )(?:Archivo|Nuevo)", one) for one in after), after


@pytest.mark.parametrize("name", ON_GITHUB)
def test_github_has_only_links_that_it_opens(name):
    assert SHOP in read(name) and "vscode:" not in read(name)  # that kind of link is for the web page


def test_nobody_is_sent_to_a_powershell_window():
    """Only the text beside the video can name it: it says how the video installs it."""
    for text in [read(name).replace("```powershell\n", "") for name in ON_GITHUB] + steps("en") + steps("es"):
        assert "powershell" not in text.lower() and not re.search(r"\birm\b|install\.ps1", text)
