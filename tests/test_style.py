"""The style of the report: what comes out of one color, what is measured of it, the theme of Power BI, the colors of a logo and the page to choose. Run: python -m pytest tests"""
import colorsys
import json
import re
import struct
import zlib

import pytest

import style

HARD = ["#FFFF00", "#FFFFFF", "#000000", "#808080", "#FF0000", "#00FF00", "#0000FF", "#00FFFF", "#FF00FF", "#C6FF00", "#010101", "#FEFEFE", "#777777", "#F5F5DC"]  # the ones that spoil a palette made by eye
WHEEL = ["#" + "".join(f"{round(255 * light):02X}" for light in colorsys.hls_to_rgb(hue / 12, light, strength)) for hue in range(12) for light in (0.15, 0.35, 0.55, 0.85) for strength in (0.3, 1)]
SEEDS = [[color] for color in HARD + WHEEL] + [[one, other] for one, other in zip(HARD, HARD[1:] + HARD[:1])] + [[color, color] for color in HARD] + [WHEEL[number:number + 4] for number in range(0, len(WHEEL), 4)]


def fails(made):
    return [(one["id"], one["value"], one["where"]) for one in style.checks(made) if not one["ok"]]


@pytest.mark.parametrize("color", HARD + WHEEL[::5])
def test_a_color_goes_and_comes_back(color):
    """To make a color darker, it goes to the space of lightness, strength and hue, and it comes back. Without changing anything, it has to be the same one."""
    back = style.mixed(*style.parts(color))
    assert all(abs(int(back[place:place + 2], 16) - int(color[place:place + 2], 16)) <= 1 for place in (1, 3, 5)), back


def test_what_is_measured_is_what_everybody_measures():
    """Black on white is 21, and #767676 is the lightest grey that can be read on white: it is in every guide of accessibility."""
    assert round(style.contrast("#000000", "#FFFFFF"), 2) == 21 and round(style.contrast("#767676", "#FFFFFF"), 2) == 4.54
    assert round(style.apart("#000000", "#FFFFFF")) == 100 and style.apart("#1F5FA8", "#1F5FA8") == 0
    assert style.apart("#D64550", "#1AAB40", "deuteranopia") < style.apart("#D64550", "#1AAB40") / 2, "a red and a green look alike with this color blindness"


@pytest.mark.parametrize("more", [{}, {"mode": "dark"}, {"range": "one"}, {"contrast": "high"}, {"contrast": "high", "range": "one", "mode": "dark"}], ids=str)
def test_any_color_gives_a_style_that_passes(more):
    """The person can say any color: a yellow that nobody can read, white, black, a grey, or the same one twice. What comes out is always read well."""
    wrong = {str(colors): found for colors in SEEDS if (found := fails(style.make({"colors": colors, **more})))}
    assert not wrong


@pytest.mark.parametrize("name", [name for name in style.GALLERY if name != "clean"])
def test_the_gallery_passes_and_keeps_its_color(name):
    for mode in ("light", "dark"):
        made = style.make({"name": name, "mode": mode})
        assert not fails(made) and made["brand"] == style.GALLERY[name]["colors"][0]
        assert len(set(made["data"])) == 8 and made["notes"] == {"en": [], "es": []}


@pytest.mark.parametrize("name", [name for name in style.GALLERY if name != "clean"])
def test_the_colors_of_the_gallery_can_go_everywhere(name):
    """They were adjusted until they did: what is written in styles.json is what is seen, in the band, in the charts and in the letter."""
    made, colors = style.make(name), style.GALLERY[name]["colors"]
    assert (made["brand"], made["ink"], made["data"][0]) == (colors[0],) * 3 and colors[1:] in ([], [made["accent"]])


def test_the_one_of_power_bi_is_as_it_comes():
    """It is not one of ours, so nothing is moved in it. And what is measured of it is told as it is: its yellow is not seen well on white."""
    made = style.make("clean")
    assert made["data"][:2] == ["#118DFF", "#12239E"] and "marks" in [name for name, *_ in fails(made)]
    assert not fails(style.make({"name": "clean", "mode": "dark"})), "in dark it is already one of ours"


def test_the_gallery_is_in_the_two_languages():
    assert len(style.GALLERY) == 12
    for one in style.GALLERY.values():
        assert all(one[lang][part].strip() for lang in ("en", "es") for part in ("name", "for")) and re.fullmatch("[a-z-]+", one["id"])
        assert style.make(one["es"]["name"]) == style.make(one["en"]["name"]) == style.make(one["id"]), "the name that they read is good to ask for it"


def test_the_same_colors_give_always_the_same_style():
    assert style.make(["#1F5FA8", "#E07B26"]) == style.make({"colors": ["1f5fa8", "#e07b26"]}) == json.loads(json.dumps(style.make(["#1F5FA8", "#E07B26"])))
    assert style.make("#ABC")["brand"] == "#AABBCC" and style.make("1F5FA8") == style.make("#1F5FA8") == style.make({"colors": ["#1F5FA8"], "mode": None, "font": None}) == style.make({"colors": "#1F5FA8"})


def test_a_plan_from_before_the_styles_stays_as_it_was():
    assert style.make(None) == style.make("clean") and style.theme(style.make(None), "x") is None


def test_one_color_is_told_apart_on_paper():
    """Printed in black and white, there is only light and dark: each color is quite lighter or quite darker than the one before."""
    lightness = [style.parts(color)[0] for color in style.make("one-color")["data"]]
    assert all(abs(one - other) > 0.14 for one, other in zip(lightness, lightness[1:]))


def test_a_yellow_stays_in_the_band_and_says_where_it_does_not():
    made = style.make("#FFE600")
    assert (made["brand"], made["on_brand"]) == ("#FFE600", "#000000") and made["ink"] != "#FFE600" and made["data"][0] != "#FFE600"
    for lang, darker in (("en", "darker"), ("es", "más oscuro")):
        [said] = made["notes"][lang]
        assert darker in said and all(color in said for color in ("#FFE600", made["ink"], made["data"][0]))
    [said] = style.make({"colors": ["#14284B"], "mode": "dark"})["notes"]["es"]
    assert "más claro" in said


def test_a_color_that_can_go_everywhere_needs_no_words():
    made = style.make(["#1F5FA8", "#B85C00"])
    assert made["data"][:2] == ["#1F5FA8", "#B85C00"] and made["accent"] == "#B85C00" and made["ink"] == "#1F5FA8" and not made["notes"]["en"]


def test_two_colors_that_look_alike_are_moved_apart_and_it_says_so():
    made = style.make(["#1F5FA8", "#2060A9"])
    assert made["data"][0] == "#1F5FA8" and "#2060A9" not in made["data"] and "#2060A9" in made["notes"]["es"][0] and made["data"][1] in made["notes"]["es"][0]


@pytest.mark.parametrize("wanted, words", [
    ("corporate blue-ish", "corporate-blue"), ("#12345", "is not a color"), (["#1F5FA8", "red"], "'red' is not a color"), ([], "from one to four"),
    (["#111111", "#222222", "#333333", "#444444", "#555555"], "from one to four"), ({"name": "earth", "mode": "sepia"}, "light or dark")])
def test_what_is_not_a_style_is_said_with_what_can_be_done(wanted, words):
    with pytest.raises(ValueError, match=re.escape(words)):
        style.make(wanted)


SERVICE_FONTS = {"Segoe UI", "Cambria", "Calibri", "Trebuchet MS", "Arial", "Verdana", "Georgia", "Tahoma"}  # Power BI has them also when it saves a report as PDF: https://learn.microsoft.com/typography/fonts/windows_11_font_list


def inside(piece):
    """Every text of a theme, wherever it is."""
    return [piece] if isinstance(piece, str) else [text for part in (piece.values() if isinstance(piece, dict) else piece if isinstance(piece, list) else []) for text in inside(part)]


@pytest.mark.parametrize("name", [name for name in style.GALLERY if name != "clean"])
def test_the_theme_is_dressed_with_its_style_and_nothing_else(name):
    made = style.make(name)
    theme = style.theme(made, "Ventas café")
    ours = {*made["data"], *(value for value in made.values() if isinstance(value, str))}
    assert (theme["name"], theme["dataColors"], theme["background"], theme["good"]) == ("Ventas café", made["data"], made["card"], made["good"])
    assert {text for text in inside(theme) if text.startswith("#")} <= ours, "a color that does not come from the style has not been measured"
    assert made["font"] in SERVICE_FONTS and {one["fontFace"] for one in theme["textClasses"].values()} == {made["font"]}
    assert all(8 <= one["fontSize"] <= 60 for one in theme["textClasses"].values())


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_every_letter_of_the_theme_is_read_on_what_is_behind_it(mode):
    """What is measured are the colors of the style, two by two. Here, the pairs that the theme really makes: a new one, such as the head of a table, has to be read too."""
    pairs = (("fontColor", "backColor"), ("fontColor", "background"), ("fontColorPrimary", "backColorPrimary"), ("fontColorSecondary", "backColorSecondary"), ("foregroundColor", "backgroundColor"), ("foreground", "background"))
    for wanted in [*({"name": name} for name in style.GALLERY), *({"colors": [color]} for color in HARD)]:
        if not (theme := style.theme(style.make({**wanted, "mode": mode}), "x")):
            continue
        cards = [card for kinds in theme["visualStyles"].values() for parts in kinds.values() for cards in parts.values() for card in cards]
        together = [(card[letter]["solid"]["color"], card[back]["solid"]["color"]) for card in cards for letter, back in pairs if letter in card and back in card]
        assert len(together) > 10 and not [pair for pair in together if style.contrast(*pair) < 4.5], wanted


def test_the_filters_pane_and_the_band_are_dressed_too():
    """The pane goes where Microsoft says, for all the pages: in "page" it would be only for the ones that are made later. And a band that comes to the front when it is clicked would cover the title that it has on it."""
    made = style.make("night")
    kinds = style.theme(made, "x")["visualStyles"]
    assert kinds["*"]["*"]["outspacePane"][0]["backgroundColor"] == {"solid": {"color": made["card"]}} and [card["$id"] for card in kinds["*"]["*"]["filterCard"]] == ["Applied", "Available"]
    assert not {"outspacePane", "filterCard"} & set(kinds["page"]["*"]) and kinds["shape"]["*"]["general"] == [{"keepLayerOrder": True}]


def test_the_background_of_the_page_is_seen():
    """In Power BI the background of a page is transparent until somebody says that it is not: with the color alone, a dark style would have white letters on white."""
    page = style.theme(style.make("night"), "x")["visualStyles"]["page"]["*"]
    assert page["background"] == [{"color": {"solid": {"color": style.make("night")["page"]}}, "transparency": 0}] and page["outspace"][0]["transparency"] == 0


def test_the_one_of_power_bi_has_no_theme():
    assert style.theme(style.make("clean"), "x") is None and style.theme(style.make({"name": "clean", "mode": "dark"}), "x")["dataColors"]


@pytest.fixture
def plan():
    """A plan with the hard things: a name with signs of HTML, four totals, one of them with a very long name, and two groups."""
    columns = {name: {"original": original, "type": kind} for name, original, kind in (("fecha", "Fecha", "date"), ("unidades", "Unidades", "integer"), ("precio", "Precio", "decimal"), ("tienda", "Tienda", "text"), ("turno_de_manana", "Turno de mañana", "text"))}
    measures = [{"name": "Ventas", "sum": "unidades * precio"}, {"name": "Unidades servidas en mesa y para llevar, con sus devoluciones", "sum": "unidades"}, {"name": "Líneas", "count": True}, {"name": "Otro", "sum": "precio"}]
    return {"project": "Bar <Norte & Sur>", "language": "es", "tables": {"ventas": {"columns": columns}}, "gold": {"table": "resumen", "main": "ventas", "joins": [], "by": ["fecha", "tienda", "turno_de_manana"], "time": "day", "measures": measures}}


def seen(file):
    return file.read_text(encoding="utf-8")


@pytest.mark.parametrize("language, numbers", [("es", ["Ventas café", "19.004,1", "8.932", "10.849,2", "8.154,9", "Comida", "Bebida"]), ("en", ["Coffee sales", "19,004.1", "8,932", "10,849.2", "8,154.9", "Food", "Drinks"])])
def test_without_a_plan_it_is_drawn_with_the_cafe(tmp_path, language, numbers):
    """The numbers come out of the files of the example, after its second day: the same ones that the guide shows."""
    page = seen(style.preview(None, None, tmp_path / "styles.html", language))
    assert page.startswith("<!DOCTYPE html>") and f'<html lang="{language}">' in page and page.count("<svg") == len(style.GALLERY)
    assert all(page.count(f">{number}<") == len(style.GALLERY) for number in numbers)
    assert all(f"<h2>{one[language]['name']}</h2>" in page for one in style.GALLERY.values())


def test_the_page_asks_for_nothing_on_the_internet(tmp_path):
    page = seen(style.preview(None, None, tmp_path / "styles.html", "es"))
    assert not re.search(r"https?:|//[a-z]|<script|<link|<img|@import|url\(|src=", page)


def test_with_a_plan_it_has_its_names_and_says_that_the_numbers_are_made_up(tmp_path, plan):
    page = seen(style.preview(["earth", ["#FFE600"]], plan, tmp_path / "styles.html"))
    assert page.count("<svg") == 2 and "Las cifras son inventadas" in page and "Bar &lt;Norte &amp; Sur&gt;" in page and "<Norte" not in page
    assert "Ventas por tienda<" in page and "Ventas por turno de mañana<" in page and "Tienda A" in page and "19.004,1" not in page
    assert re.search("Unidades servidas[^<]*…<", page) and "devoluciones" not in page, "a name that does not fit in its card is cut, so that it does not go over the next one"
    assert "#FFE600 va tal cual en la banda" in page, "what a color cannot do is said beside its drawing"
    assert page == seen(style.preview(["earth", ["#FFE600"]], plan, tmp_path / "again.html")), "made up, but always the same ones"


def test_by_months_it_has_columns_and_one_style_can_go_alone(tmp_path, plan):
    plan["gold"]["time"] = "month"
    page = seen(style.preview("night", plan, tmp_path / "styles.html"))
    assert "<polyline" not in page and page.count("<svg") == 1 and "por mes<" in page and ">ene<" in page


def test_the_page_says_which_ones_are_in_dark(tmp_path):
    page = seen(style.preview(["earth", {"name": "earth", "mode": "dark"}, "night", {"colors": ["#14284B"], "mode": "dark"}], None, tmp_path / "styles.html", "es"))
    assert re.findall("<h2>(.*?)</h2>", page) == ["Tierra", "Tierra, en oscuro", "Noche", "Tus colores, en oscuro"]


def test_only_what_the_plan_has_is_drawn(tmp_path, plan):
    plan["gold"] |= {"by": ["tienda"], "measures": plan["gold"]["measures"][:1]}
    page = seen(style.preview("earth", plan, tmp_path / "styles.html"))
    assert "Ventas por tienda<" in page and "por fecha" not in page and "Unidades" not in page


@pytest.mark.parametrize("totals", [1, 2, 3, 4])
@pytest.mark.parametrize("dates", [None, {}, {"title": ""}])
@pytest.mark.parametrize("groups", [0, 1, 2])
def test_the_pieces_are_inside_the_page_and_do_not_touch(totals, dates, groups):
    pieces = [(x, y, x + width, y + height) for _, x, y, width, height in style.places(totals, dates, groups)]
    assert len(pieces) == 1 + totals + bool(dates) + groups and all(0 <= left < right <= 1280 and 0 <= top < bottom <= 720 for left, top, right, bottom in pieces)
    assert not [1 for number, one in enumerate(pieces) for other in pieces[number + 1:] if one[0] < other[2] and other[0] < one[2] and one[1] < other[3] and other[1] < one[3]]


def test_a_text_that_does_not_fit_is_cut():
    assert style.cut("Ventas", 200, 16, "Segoe UI") == "Ventas"
    short = style.cut("Importe total de las ventas con impuestos incluidos", 200, 16, "Segoe UI")
    assert short.endswith("…") and "Importe total".startswith(short[:7]) and style.wide(short, 16, "Segoe UI") <= 200


def png(rows, kind=2, depth=8, ways=(0,), palette=b"", clear=b"", woven=0):
    """A PNG made here, byte by byte. ways: how each row is written, from 0, as it is, to 4, as the difference with the pixels around it. Each program that saves a PNG chooses its own."""
    channels, saved, before = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[kind], b"", bytes(len(rows[0]))
    step = max(1, channels * depth // 8)
    for number, row in enumerate(rows):
        way, line = ways[number % len(ways)], []
        for place, value in enumerate(row):
            left, up, corner = row[place - step] if place >= step else 0, before[place], before[place - step] if place >= step else 0
            nearest = min((left, up, corner), key=lambda one: abs(left + up - corner - one))
            line.append(value - (0, left, up, (left + up) // 2, nearest)[way] & 255)
        saved, before = saved + bytes([way, *line]), row
    pieces = [(b"IHDR", struct.pack(">IIBBBBB", len(rows[0]) * 8 // (channels * depth), len(rows), depth, kind, 0, 0, woven)), (b"PLTE", palette), (b"tRNS", clear), (b"IDAT", zlib.compress(saved)), (b"IEND", b"")]
    return b"\x89PNG\r\n\x1a\n" + b"".join(struct.pack(">I", len(content)) + name + content + struct.pack(">I", zlib.crc32(name + content)) for name, content in pieces if content or name == b"IEND")


def logo(tmp_path, content, name="logo.png"):
    (tmp_path / name).write_bytes(content)
    return tmp_path / name


BLUE, ORANGE, WHITE = b"\x1f\x5f\xa8", b"\xe0\x7b\x26", b"\xff\xff\xff"


@pytest.mark.parametrize("ways", [(0,), (1,), (2,), (3,), (4,), (0, 1, 2, 3, 4)], ids=str)
def test_the_colors_of_a_logo(tmp_path, ways):
    """A blue mark with something orange, on white. The edge has steps from the blue to the white, as in any picture: they are not colors of the logo."""
    edge = b"".join(bytes(round(one + (255 - one) * share / 6) for one in BLUE) for share in range(1, 6))
    rows = [WHITE * 8 + BLUE * 20 + edge + WHITE * 7] * 20 + [WHITE * 10 + ORANGE * 16 + WHITE * 14] * 10
    assert style.colors_in(logo(tmp_path, png(rows, ways=ways))) == ["#1F5FA8", "#E07B26"]


@pytest.mark.parametrize("way", range(5))
def test_each_pixel_is_the_one_that_it_was(way):
    """A picture with a different color in almost each pixel: if one row is read badly, all the ones below it go wrong too."""
    rows = [bytes((x * x * 7 + y * 31 + x * y * 13) % 256 for x in range(3 * 23)) for y in range(17)]
    colors = [f"#{row[place:place + 3].hex().upper()}" for row in rows for place in range(0, len(row), 3)]
    assert style.pixels(png(rows, ways=(way,))) == {color: colors.count(color) for color in colors}


def test_what_is_transparent_does_not_count(tmp_path):
    red_that_is_not_seen = b"\xff\x00\x00\x00"
    assert style.colors_in(logo(tmp_path, png([red_that_is_not_seen * 30 + (BLUE + b"\xff") * 10] * 8, kind=6))) == ["#1F5FA8"]
    few = png([b"\x00\x00\x11\x12"] * 6, kind=3, depth=4, palette=b"\xff\x00\x00" + BLUE + ORANGE, clear=b"\x00")
    assert style.colors_in(logo(tmp_path, few)) == ["#1F5FA8", "#E07B26"], "a PNG with a list of colors, and two pixels in each byte"
    assert style.colors_in(logo(tmp_path, png([b"\x60\xff\x00\x00"] * 4, kind=4))) == ["#606060"], "greys with transparency"


def test_the_colors_of_a_drawing(tmp_path):
    """An SVG says its colors with letters. The name of a piece can look like a color, and it is not one."""
    drawing = b"""<svg xmlns="http://www.w3.org/2000/svg"><style>.a{fill:#1f5fa8}.b{stroke: rgb(224, 123, 38)}</style><g id="abc"><path class="a" fill="#1F5FA8"/>
    <use href="#ff0000"/><path fill="url(#00ff00)" stroke="none"/><path fill="#fff"/><path fill="#000000"/><path style="fill:#12345600"/><path fill="teal"/></g></svg>"""
    assert style.colors_in(logo(tmp_path, drawing, "logo.svg")) == ["#1F5FA8", "#E07B26", "#008080"]


@pytest.mark.parametrize("content, words", [
    (b"\xff\xd8\xff\xe0 a photo", "save it as PNG"), (b"GIF89a", "is not a PNG or an SVG"), (png([BLUE * 4] * 4, woven=1), "Open it with Paint"), (png([BLUE * 4] * 4)[:50], "broken"), (png([BLUE * 4] * 4).replace(b"\x00\x00\x00\x04\x08", b"\x00\x00\x00\x00\x08", 1), "Open it with Paint"),
    (png([WHITE * 4] * 4), "has no colors besides"), (b"<svg><path fill='white'/></svg>", "has no colors besides")], ids=["jpg", "gif", "woven", "cut", "of no height", "white", "white svg"])
def test_what_cannot_be_read_says_what_to_do(tmp_path, content, words):
    with pytest.raises(ValueError, match=words) as error:
        style.colors_in(logo(tmp_path, content))
    assert "write the code of the color" in str(error.value).lower() and "logo.png" in str(error.value)
