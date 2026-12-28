"""The style of the report: what comes out of one color, what is measured of it, the theme of Power BI, the colors of a logo and the page to choose. Run: python -m pytest tests"""
import colorsys
import json
import re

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
    assert style.make("#ABC")["brand"] == "#AABBCC"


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


def test_the_background_of_the_page_is_seen():
    """In Power BI the background of a page is transparent until somebody says that it is not: with the color alone, a dark style would have white letters on white."""
    page = style.theme(style.make("night"), "x")["visualStyles"]["page"]["*"]
    assert page["background"] == [{"color": {"solid": {"color": style.make("night")["page"]}}, "transparency": 0}] and page["outspace"][0]["transparency"] == 0


def test_the_one_of_power_bi_has_no_theme():
    assert style.theme(style.make("clean"), "x") is None and style.theme(style.make({"name": "clean", "mode": "dark"}), "x")["dataColors"]
