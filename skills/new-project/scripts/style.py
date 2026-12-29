"""The style of the report: its colors and its letter, from a name of the gallery or from the colors of the person.

The gallery is in styles.json, in English and in Spanish. From one or two colors, all the others are worked out here, and always the same ones: the eight
of the charts, the letter, the lines, good and bad, and the scale from low to high. Nobody chooses them by eye: checks measures them, with numbers.
"""
import collections
import datetime
import functools
import html
import json
import math
import pathlib
import re
import struct
import zlib

import definitions
import sources

ROOT = pathlib.Path(__file__).resolve().parents[1]
GALLERY = {style["id"]: style for style in json.loads((ROOT / "styles.json").read_text(encoding="utf-8"))["styles"]}
LETTER, MARKS, HIGH = 4.5, 3, {"letter": 7, "marks": 4.5}  # how much a letter, and a bar or a line, has to stand out from what is behind it (WCAG 2, AA). HIGH: in the style of high contrast
NEIGHBORS, BLIND, GOOD_BAD = 15, 8, 15  # how different two colors that touch have to look, for most people and for the ones who do not tell some colors apart
SPARE = 1.03  # everything is worked out a little above what is asked, so that no rounding leaves it below

# From the three lights of a screen to a space where the same distance looks the same difference (OKLab, Björn Ottosson, 2020), and back
TO_CONES = ((0.4122214708, 0.5363325363, 0.0514459929), (0.2119034982, 0.6806995451, 0.1073969566), (0.0883024619, 0.2817188376, 0.6299787005))
TO_LAB = ((0.2104542553, 0.7936177850, -0.0040720468), (1.9779984951, -2.4285922050, 0.4505937099), (0.0259040371, 0.7827717662, -0.8086757660))
FROM_LAB = ((1, 0.3963377774, 0.2158037573), (1, -0.1055613458, -0.0638541728), (1, -0.0894841775, -1.2914855480))
FROM_CONES = ((4.0767416621, -3.3077115913, 0.2309699292), (-1.2684380046, 2.6097574011, -0.3413193965), (-0.0041960863, -0.7034186147, 1.7076147010))
# How a screen is seen with each kind of color blindness, at its strongest (Machado, Oliveira and Fernandes, 2009)
EYES = {"protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
        "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
        "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900))}
# Good, bad and neither: blue green and brick red, one lighter than the other, so that nobody has to tell a red from a green. They do not change with the color of the person
GOOD_BAD_LIGHT, GOOD_BAD_DARK, GOOD_BAD_HIGH = ((0.53, 0.12, 212), (0.43, 0.19, 36), (0.52, 0, 0)), ((0.82, 0.12, 195), (0.66, 0.19, 38), (0.75, 0, 0)), ((0.42, 0.13, 245), (0.38, 0.17, 36), (0.42, 0, 0))
# The hues that the charts can have besides the ones of the person, with the strength that looks well in each one
WHEEL = ((250, 0.13), (55, 0.14), (190, 0.10), (80, 0.13), (300, 0.13), (150, 0.12), (20, 0.14), (350, 0.14), (225, 0.11))


CHECKS = {
    "letter": {"en": "The text is easy to read", "es": "La letra se lee bien"},
    "marks": {"en": "Bars and lines stand out from the background", "es": "Las barras y las líneas destacan del fondo"},
    "neighbors": {"en": "Two colors side by side are told apart", "es": "Dos colores juntos se distinguen"},
    "blind": {"en": "They are told apart with color blindness too", "es": "También los distingue quien tiene daltonismo"},
    "good_bad": {"en": "Good and bad do not depend on red and green", "es": "Lo bueno y lo malo no dependen del rojo y el verde"},
}


def times(matrix, values):
    return [sum(weight * value for weight, value in zip(row, values)) for row in matrix]


@functools.lru_cache(maxsize=None)
def lights(color):
    """The red, the green and the blue light of a color, each one from 0 to 1."""
    values = [int(color[place:place + 2], 16) / 255 for place in (1, 3, 5)]
    return tuple(value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in values)


@functools.lru_cache(maxsize=None)
def lab(color, eyes=None):
    """A color by how it looks: its lightness, and two numbers that are its hue. eyes: as somebody with that color blindness sees it."""
    seen = [min(1, max(0, light)) for light in times(EYES[eyes], lights(color))] if eyes else lights(color)
    return tuple(times(TO_LAB, [cone ** (1 / 3) for cone in times(TO_CONES, seen)]))


def apart(one, other, eyes=None):
    """How different two colors look, from 0, the same one, to 100, black and white."""
    return 100 * math.dist(lab(one, eyes), lab(other, eyes))


def contrast(one, other):
    """How much a color stands out from the one behind it, from 1 to 21, as the rules of the web measure it (WCAG 2)."""
    dark, light = sorted(sum(weight * light for weight, light in zip((0.2126, 0.7152, 0.0722), lights(color))) for color in (one, other))
    return (light + 0.05) / (dark + 0.05)


def parts(color):
    """The lightness, the strength and the hue of a color (OKLCH): so one of them can change and the other two stay."""
    light, a, b = lab(color)
    return light, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def mixed(light, strength, hue):
    """The color with that lightness, strength and hue. If a screen cannot show it, with all the strength that it can: the lightness and the hue stay."""
    def seen(strength):
        angle = math.radians(hue)
        return times(FROM_CONES, [cone ** 3 for cone in times(FROM_LAB, (light, strength * math.cos(angle), strength * math.sin(angle)))])

    def fits(strength):
        return all(-0.0005 <= one <= 1.0005 for one in seen(strength))
    if not fits(strength):
        weak, strong = 0, strength
        for _ in range(16):
            middle = (weak + strong) / 2
            weak, strong = (middle, strong) if fits(middle) else (weak, middle)
        strength = weak
    values = [min(1, max(0, one)) for one in seen(strength)]
    return "#" + "".join(f"{round(255 * (12.92 * one if one <= 0.0031308 else 1.055 * one ** (1 / 2.4) - 0.055)):02X}" for one in values)


def moved(color, steps):
    """The same color some steps lighter, or darker if they are below 0. A yellow that gets darker looks like mud: it goes a little towards orange, as gold does."""
    light, strength, hue = parts(color)
    if steps < 0 and 75 < hue < 112:
        hue = max(75, hue + steps)
    return mixed(min(1, max(0, light + steps / 100)), strength, hue)


def readable(color, papers, least, dark):
    """The color itself or, if it does not stand out enough from what is behind it, its nearest step that does: a darker one on a light page, a lighter one on a dark page."""
    steps, found = 0, color
    while min(contrast(found, paper) for paper in papers) < least and steps < 100:
        steps += 1
        found = moved(color, steps if dark else -steps)
    return found


def hexadecimal(text):
    """A color as #RRGGBB, however the person wrote it: with # or without it, in capitals or not, with three digits or with six."""
    digits = str(text).strip().lstrip("#")
    if not re.fullmatch(r"[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6}", digits):
        raise ValueError(f"'{text}' is not a color. Write its code, such as #1F5FA8: # and six digits, from 0 to 9 and from A to F.")
    return "#" + ("".join(digit * 2 for digit in digits) if len(digits) == 3 else digits).upper()


def called(text):
    """The style of the gallery with that name, in any of the two languages. None if there is none."""
    word = str(text).strip().lower()
    return next((style for style in GALLERY.values() if word in (style["id"], style["en"]["name"].lower(), style["es"]["name"].lower())), None)


def written_so(wanted):
    """What the plan says about the style, as a dictionary: it can be a name of the gallery, a color or some of them, or a dictionary with name, colors, mode and font.
    None is a plan that says nothing, as the ones from before the styles: Power BI as it comes."""
    if isinstance(wanted, str):
        wanted = [wanted] if re.match(r"\s*#|\s*[0-9A-Fa-f]{6}\s*$", wanted) else {"name": wanted}
    return {"name": "clean"} if wanted is None else dict(wanted) if isinstance(wanted, dict) else {"colors": list(wanted)}


def asked(wanted):
    """What the plan says about the style, always with the same parts."""
    said = written_so(wanted)
    base = called(said["name"]) if said.get("name") else None
    if said.get("name") and not base and not said.get("colors"):
        raise ValueError(f"There is no style called '{said['name']}'. They are: {', '.join(GALLERY)}. Or give from one to four colors, such as #1F5FA8.")
    given = said.get("colors") or []
    own = list(dict.fromkeys(hexadecimal(color) for color in ([given] if isinstance(given, str) else given)))  # the same color twice is one color
    if not base and not own or len(own) > 4:
        raise ValueError("A style needs a name of the gallery, or from one to four colors.")
    if (said.get("mode") or "light") not in ("light", "dark"):
        raise ValueError(f"The mode of a style is light or dark, and not '{said['mode']}'.")
    about = {**(base or {"mode": "light", "font": "Segoe UI"}), **{part: said[part] for part in ("mode", "font", "range", "contrast") if said.get(part)}}
    if own or base and about["mode"] != base["mode"]:
        about.pop("power_bi", None)  # the one of Power BI is as it comes, or it is another one
    return about | {"id": base["id"] if base and not own else "own", "colors": own or about["colors"], "own": own}


def paper(hue, tint, dark, high):
    """The page, the cards, the letter and the lines: greys with a drop of the color of the person."""
    if dark:
        steps = {"page": (0.12, 0), "card": (0.16, 0), "text": (1, 0), "soft": (0.9, 0), "line": (0.62, 0)} if high else {"page": (0.175, 0.014), "card": (0.225, 0.018), "text": (0.95, 0.008), "soft": (0.78, 0.018), "line": (0.36, 0.022)}
    else:
        steps = {"page": (1, 0), "card": (1, 0), "text": (0, 0), "soft": (0.3, 0), "line": (0.55, 0)} if high else {"page": (0.972, 0.006), "card": (1, 0), "text": (0.26, 0.025), "soft": (0.47, 0.025), "line": (0.895, 0.012)}
    return {name: mixed(light, strength * tint, hue) for name, (light, strength) in steps.items()}


def told_apart(one, other):
    """If two colors can be side by side: 1 is just enough, with the eyes for which it is worst."""
    return min(apart(one, other) / NEIGHBORS, *(apart(one, other, eyes) / BLIND for eyes in EYES))


def limit(papers, least, dark, strength=0, hue=0):
    """The lightest step of a color that still stands out on a light page, or the darkest one on a dark page."""
    return parts(readable(mixed(0.3 if dark else 0.9, strength, hue), papers, least, dark))[0]


def ramp(first, papers, least, dark):
    """Eight steps of one color. Side by side there is always a light one and a dark one, so they are told apart also on paper, in black and white."""
    first = readable(first, papers, least, dark)
    light, strength, hue = parts(first)
    edge = limit(papers, least, dark, strength, hue)
    lowest, highest = (edge, max(0.96, min(1, edge + 0.42))) if dark else (max(0, min(0.2, light, edge - 0.42)), edge)  # with less room than this, two of the eight would look alike
    steps = [lowest + (highest - lowest) * number / 7 for number in range(8)]
    found = [readable(mixed(step, strength * (0.7 if step > 0.75 else 1), hue), papers, least, dark) for step in steps]

    def order(done):
        if len(done) == 8:
            return done
        return next((all_of_them for number in range(8) if number not in done and abs(number - done[-1]) >= 3 and (all_of_them := order([*done, number]))), None)
    ordered = [found[number] for number in order([min(range(8), key=lambda number: abs(steps[number] - light))])]
    return [first if told_apart(first, ordered[1]) >= SPARE else ordered[0], *ordered[1:]]


def eight(colors, papers, least, dark):
    """The eight colors of the charts, in the order in which they are used, and what each color of the person became. First theirs, as they are or in a step that is seen well.
    Then the ones of the wheel that look most different from the ones before. A dark one and a light one take turns: it is what tells them apart with any eyes, and what helps in a print without colors."""
    found, became = [], []
    for color in colors:
        mark = readable(color, papers, least, dark)
        if found:
            near = (moved(mark, steps * side) for steps in range(60) for side in (1, -1))
            mark = next((one for one in near if min(contrast(one, paper) for paper in papers) >= least and told_apart(one, found[-1]) >= SPARE and all(apart(one, other) >= 5 for other in found)), None)
        became.append(mark)
        found += [mark] if mark else []
    edge, vigor = limit(papers, least, dark), min(1, max(0.76, parts(colors[0])[1] / 0.13))  # a grey or a quiet color of the person asks for quiet colors beside it, but not for more greys
    tiers = (edge + 0.02, edge + 0.2) if dark else (edge - 0.01, edge - 0.2)
    while len(found) < 8:
        before = parts(found[-1])
        tier = max(tiers, key=lambda light: abs(light - before[0]))
        options = [readable(mixed(tier + more, strength * vigor, hue), papers, least, dark) for more in (0, 0.03, -0.01) for hue, strength in WHEEL]
        options = [one for one in options if told_apart(one, found[-1]) >= SPARE]
        if not options:
            return ramp(colors[0], papers, least, dark), became
        found.append(max(options, key=lambda one: (min(18, *(apart(one, other) for other in found)), min(50, turn(parts(one)[2], before[2])), min(apart(one, other) for other in found))))
    return found, became


def turn(one, other):
    """How far two hues are from each other, from 0 to 180 degrees."""
    return min(abs(one - other), 360 - abs(one - other))


def strongest(text, strength, hue, least, dark):
    """The strongest step of a color on which the letter can still be read: the end of the scale from low to high, which goes behind the numbers of a table."""
    light = 0.8 if dark else 0.2
    while contrast(text, found := mixed(light, min(strength, 0.14), hue)) < least and 0 < light < 1:
        light += -0.01 if dark else 0.01
    return found


def make(wanted):
    """The whole style, from what the plan says: see asked. The color of the person is the one of the band and of what is big. For the letter and the edge of a table there is
    another one, ink, which is the same or its nearest step that is read well. Nothing here is by chance: the same colors give always the same style."""
    about = asked(wanted)
    about_it = {"id": about["id"], "mode": about["mode"], "font": about["font"], "contrast": about.get("contrast", "normal")}
    if "power_bi" in about:
        return {**about_it, **about["power_bi"], "theme": False, "notes": {"en": [], "es": []}}
    dark, high, colors = about["mode"] == "dark", about.get("contrast") == "high", about["colors"]
    letter, marks = how_much(about_it)
    first = brand = colors[0]
    if max(contrast(brand, "#FFFFFF"), contrast(brand, "#000000")) < letter:  # it only happens in high contrast: in a grey of the middle neither white nor black are read well enough
        brand = min((moved(first, steps * side) for steps in range(60) for side in (1, -1)), key=lambda one: (max(contrast(one, "#FFFFFF"), contrast(one, "#000000")) < letter * SPARE, apart(one, first)))
    _, strength, hue = parts(brand)
    style = paper(hue, min(1, strength / 0.04), dark, high)
    papers = (style["card"], style["page"])
    one_color = about.get("range") == "one"
    data, became = (ramp(brand, papers, marks * SPARE, dark), []) if one_color else eight(colors, papers, marks * SPARE, dark)
    top, base = strongest(style["text"], strength, hue, letter * SPARE, dark), parts(style["card"])[0]
    low = mixed(base + 0.05 if dark else 0.965, min(strength, 0.025), hue)  # it is also what is behind the heads of a table
    style |= {"brand": brand, "on_brand": "#FFFFFF" if contrast(brand, "#FFFFFF") >= letter else max("#000000", "#FFFFFF", key=lambda one: contrast(brand, one)),
              "accent": became[1] if became[1:] and became[1] else readable(moved(brand, 20 if lab(brand)[0] < 0.45 else -20), papers, marks * SPARE, dark),  # with only one color, another step of it: nobody asked for a second one
              "ink": readable(brand, (*papers, low), letter * SPARE, dark), "data": data,
              **{name: readable(mixed(*color), papers, letter * SPARE, dark) for name, color in zip(("good", "bad", "neutral"), GOOD_BAD_DARK if dark else GOOD_BAD_HIGH if high else GOOD_BAD_LIGHT)},
              "low": low, "middle": mixed((parts(top)[0] + base + (0.05 if dark else -0.035)) / 2, min(strength, 0.1) * 0.7, parts(top)[2]), "high": top}
    return {**about_it, **style, "theme": True, "notes": remarks(about["own"], became, style, dark)}


def remarks(own, became, style, dark):
    """What a person has to know about their colors: one sentence for each one that could not go everywhere as it is. In English and in Spanish."""
    said = {"en": [], "es": []}
    for number, (color, mark) in enumerate(zip(own, became or [style["data"][0]] * len(own))):
        more = {"en": "lighter", "es": "más claro"} if dark else {"en": "darker", "es": "más oscuro"}
        if number == 0 and color != style["brand"]:
            said["en"].append(f"{color} goes as {style['brand']} in the band, so that its title is easy to read.")
            said["es"].append(f"{color} va como {style['brand']} en la banda, para que su título se lea bien.")
        elif number == 0 and mark != color:
            said["en"].append(f"{color} goes as it is in the band. In the charts it goes as {mark}, and in the text as {style['ink']}: the same color, {more['en']}, so that it is easy to see.")
            said["es"].append(f"{color} va tal cual en la banda. En los gráficos va como {mark}, y en la letra, como {style['ink']}: el mismo color, {more['es']}, para que se vea bien.")
        elif number == 0 and style["ink"] != color:
            said["en"].append(f"{color} goes as it is in the band and in the charts. In the text it goes as {style['ink']}: the same color, {more['en']}, so that it is easy to read.")
            said["es"].append(f"{color} va tal cual en la banda y en los gráficos. En la letra va como {style['ink']}: el mismo color, {more['es']}, para que se lea bien.")
        elif number and not mark:
            said["en"].append(f"{color} does not go in the charts: it would be taken for the ones before it.")
            said["es"].append(f"{color} no va en los gráficos: se confundiría con los anteriores.")
        elif number and mark != color:
            said["en"].append(f"{color} goes as {mark} in the charts, so that it is easy to see and is not taken for the one before it.")
            said["es"].append(f"{color} va como {mark} en los gráficos, para que se vea bien y no se confunda con el anterior.")
    return said


def how_much(style):
    """How much the letter, and the bars and the lines, have to stand out in a style."""
    return (HIGH["letter"], HIGH["marks"]) if style["contrast"] == "high" else (LETTER, MARKS)


def checks(style):
    """What makes a style be read well, with numbers: how much there is in its worst case, how much is asked for, and between which two colors. The letter and the marks are measured
    in times (4.5 to 1), and the difference between two colors from 0 to 100."""
    letter, marks = how_much(style)
    papers, neighbors = ("card", "page"), list(zip(style["data"], style["data"][1:]))
    behind = [("on_brand", "brand"), *((name, back) for name in ("text", "soft", "ink") for back in papers), *(("text", back) for back in ("low", "middle", "high")), ("ink", "low")]
    measured = {
        "letter": (letter, [(contrast(style[name], style[back]), style[name], style[back]) for name, back in behind]),
        "marks": (marks, [(contrast(color, style[back]), color, style[back]) for color in (*style["data"], style["accent"], style["good"], style["bad"], style["neutral"]) for back in papers]),
        "neighbors": (NEIGHBORS, [(apart(*pair), *pair) for pair in neighbors]),
        "blind": (BLIND, [(apart(*pair, eyes), *pair) for pair in neighbors for eyes in EYES]),
        "good_bad": (GOOD_BAD, [(apart(style["good"], style["bad"], eyes), style["good"], style["bad"]) for eyes in (None, *EYES)]),
    }
    return [{"id": name, **CHECKS[name], "value": round(min(cases)[0], 2), "least": asked_for, "ok": min(cases)[0] >= asked_for, "where": list(min(cases)[1:])} for name, (asked_for, cases) in measured.items()]


def theme(style, name):
    """The theme of Power BI with these colors and this letter: the file that dresses the whole report, also what somebody adds to it later. None in the style that is Power BI as it comes.
    Every name in it is one of the public schema of the themes: Power BI does not take a theme with a name that it does not know."""
    if not style["theme"]:
        return None

    def color(part):
        return {"solid": {"color": style.get(part, part)}}

    def letter(size, part, **more):  # as most of the cards of the theme ask for it
        return {"fontFamily": style["font"], "fontSize": size, "fontColor": color(part), **more}

    def table_letter(size, part, **more):
        return {"fontFamily": style["font"], "fontSize": size, "fontColor": color(part), "backColor": color("card"), **more}

    def field_letter(size, part, **more):  # the slicers call the size of the letter in another way
        return {"fontFamily": style["font"], "textSize": size, "fontColor": color(part), **more}
    high = style["contrast"] == "high"
    axis = {"show": True, "fontFamily": style["font"], "fontSize": 11, "labelColor": color("soft"), "titleColor": color("soft"), "showAxisTitle": False}
    lines = {"gridlineShow": True, "gridlineColor": color("line"), "gridlineStyle": "solid", "gridlineThickness": 1}
    legend = {"position": "Top", "fontFamily": style["font"], "fontSize": 11, "labelColor": color("text")}
    numbers = {"fontFamily": style["font"], "fontSize": 11}  # without a color: the one that is read beside a bar is not read inside a dark one
    bars = {"categoryAxis": [{**axis, "gridlineShow": False, "innerPadding": 35}], "valueAxis": [{**axis, **lines}], "legend": [legend], "labels": [numbers]}
    beside = {**bars, "valueAxis": [{**axis, "show": False, "gridlineShow": False}], "labels": [{**numbers, "show": True, "labelPosition": "OutsideEnd", "labelDisplayUnits": 1, "color": color("text")}]}  # each bar with its number, whole, so no axis is needed
    grid = {"gridHorizontal": True, "gridHorizontalColor": color("line"), "gridHorizontalWeight": 1, "gridVertical": False, "rowPadding": 4, "outlineColor": color("ink"), "outlineWeight": 1}
    table = {"grid": [grid], "columnHeaders": [table_letter(11, "ink", bold=True, backColor=color("low"))],
             "values": [{"fontFamily": style["font"], "fontSize": 11, "fontColorPrimary": color("text"), "backColorPrimary": color("card"), "fontColorSecondary": color("text"), "backColorSecondary": color("page")}]}
    bare = {"*": {"background": [{"show": False}], "border": [{"show": False}]}}  # a text, a shape or a picture over the page is not a card
    one = {"$id": "default"}
    return {
        "$schema": "https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/main/Report%20Theme%20JSON%20Schema/reportThemeSchema-2.160.json",
        "name": name,
        "dataColors": style["data"],
        "foreground": style["text"], "foregroundNeutralSecondary": style["soft"], "foregroundNeutralTertiary": style["soft"],
        "background": style["card"], "backgroundLight": style["line"], "backgroundNeutral": style["line"], "tableAccent": style["ink"], "hyperlink": style["ink"], "visitedHyperlink": style["soft"],
        "good": style["good"], "neutral": style["neutral"], "bad": style["bad"], "maximum": style["high"], "center": style["middle"], "minimum": style["low"], "null": style["neutral"],
        "textClasses": {
            "callout": {"fontFace": style["font"], "fontSize": 30, "color": style["ink"]},
            "title": {"fontFace": style["font"], "fontSize": 14, "color": style["text"]},
            "header": {"fontFace": style["font"], "fontSize": 12, "color": style["text"]},
            "label": {"fontFace": style["font"], "fontSize": 11, "color": style["text"]},
        },
        "visualStyles": {
            "*": {"*": {
                "background": [{"show": True, "color": color("card"), "transparency": 0}],
                "border": [{"show": True, "color": color("line"), "radius": 0 if high else 8, "width": 1}],
                "dropShadow": [{"show": False}],
                "title": [letter(14, "text", bold=True, titleWrap=True)],
                "subTitle": [letter(11, "soft")],
                "visualHeader": [{"background": color("card"), "foreground": color("soft"), "border": color("line"), "transparency": 0}],
                "visualTooltip": [{"background": color("card"), "titleFontColor": color("text"), "valueFontColor": color("text"), "fontFamily": style["font"], "fontSize": 10}],
                # The filters pane goes here, as Microsoft says, and not in "page", which is only for the pages that are made later
                "outspacePane": [{"backgroundColor": color("card"), "foregroundColor": color("text"), "inputBoxColor": color("card"), "checkboxAndApplyColor": color("ink"), "border": True, "borderColor": color("line"), "fontFamily": style["font"], "transparency": 0}],
                "filterCard": [{"$id": used, "backgroundColor": color(back), "foregroundColor": color("text"), "inputBoxColor": color("card"), "border": True, "borderColor": color("line"), "fontFamily": style["font"], "transparency": 0} for used, back in (("Applied", "low"), ("Available", "card"))],
            }},
            "page": {"*": {
                "background": [{"color": color("page"), "transparency": 0}],  # without the 0 it is there, but nobody sees it
                "outspace": [{"color": color("page"), "transparency": 0}],
            }},
            "cardVisual": {"*": {  # each total is a card of its own, so the box around all of them goes away
                **bare["*"],
                "layout": [{**one, "backgroundShow": False}],  # without this, a box of the color of the cards is seen behind them, bigger than all of them together
                "fillCustom": [{**one, "show": True, "fillColor": color("card"), "transparency": 0}],
                "outline": [{**one, "show": True, "lineColor": color("line"), "weight": 1, "transparency": 0}],
                "shapeCustomRectangle": [{**one, "tileShape": "rectangleRoundedByPixel", "rectangleRoundedCurve": 0 if high else 8}],
                "accentBar": [{**one, "show": True, "position": "Left", "color": color("accent"), "width": 5, "transparency": 0}],
                "value": [{**one, **letter(30, "ink", bold=True, horizontalAlignment="left")}],
                "label": [{**one, **letter(12, "soft", position="aboveValue")}],
            }},
            "lineChart": {"*": {"lineStyles": [{"strokeWidth": 3 if high else 2, "lineChartType": "linear"}], "categoryAxis": [{**axis, "gridlineShow": False}], "valueAxis": [{**axis, **lines}], "legend": [legend], "labels": [numbers]}},
            "clusteredBarChart": {"*": beside},
            **{kind: {"*": bars} for kind in ("clusteredColumnChart", "barChart", "columnChart")},
            "tableEx": {"*": {**table, "total": [table_letter(11, "text", bold=True, backColor=color("low"))]}},
            "pivotTable": {"*": {**table, "rowHeaders": [table_letter(11, "text")], "subTotals": [table_letter(11, "text", bold=True, backColor=color("low"))]}},
            "slicer": {"*": {
                "header": [field_letter(12, "text", bold=True, background=color("card"))], "items": [field_letter(11, "text", background=color("card"))],
                "date": [field_letter(11, "text", background=color("card"))], "slider": [{"color": color("ink")}],
            }},
            **{kind: bare for kind in ("textbox", "image", "actionButton", "pageNavigator", "bookmarkNavigator")},
            "shape": {"*": {**bare["*"], "visualHeader": [{"show": False}], "general": [{"keepLayerOrder": True}]}},  # the band stays behind its title, also when somebody clicks on it
            "group": {"*": {"background": [{"show": False}]}},
        },
    }


def called_as(style, plan):
    """The name that the theme of a style has in Power BI, for the people who open the report there: the one of the gallery or, with the colors of the person, the one of the project."""
    return GALLERY[style["id"]][plan["language"]]["name"] if style["id"] in GALLERY else plan["project"]


def named(wanted, language):
    """How a style is called, for people: "Earth", "Earth, in dark", or "Your colors: #1F5FA8"."""
    one, words = make(wanted), WORDS[language]
    usual = GALLERY.get(one["id"])
    name = usual[language]["name"] if usual else f"{words['own']}: {', '.join(asked(wanted)['own'])}"
    return name if one["mode"] == (usual["mode"] if usual else "light") else f"{name}, {words['in'][one['mode']]}"


LETTERS = ("Segoe UI", "Arial", "Verdana", "Tahoma", "Trebuchet MS", "Georgia", "Calibri", "Cambria")  # the ones that almost every computer has. Who does not have the one of a report sees another one


def wrong(wanted):
    """What is wrong with the style of a plan, in one line each."""
    try:
        font = make(wanted)["font"]
    except (ValueError, TypeError, KeyError) as error:
        return [f"style: {error}"]
    return [] if font in LETTERS else [f"style: many computers do not have the font '{font}', and the report would be seen with another one. It can be: {', '.join(LETTERS)}."]


NAMED = {"red": "#FF0000", "green": "#008000", "blue": "#0000FF", "navy": "#000080", "teal": "#008080", "maroon": "#800000", "purple": "#800080", "olive": "#808000", "orange": "#FFA500", "gold": "#FFD700", "gray": "#808080", "grey": "#808080", "crimson": "#DC143C", "tomato": "#FF6347", "steelblue": "#4682B4"}
BIG = 4_000_000  # the pixels that are read in a few seconds. A logo of 1,000 by 1,000 is a million


def colors_in(file):
    """The main colors of a logo, from the one that takes most room to the one that takes least: four at most, without white, black or what is transparent. It is read here, on this computer."""
    content = pathlib.Path(file).read_bytes()
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        try:
            counted = pixels(content)
        except ValueError as error:
            raise ValueError(f"{file}: {error}") from None
    elif content.startswith(b"\xff\xd8\xff"):
        raise ValueError(f"{file} is a JPG, and its colors are mixed when it is saved. Open it, save it as PNG and give that one. Or write the code of the color, such as #1F5FA8.")
    elif b"<svg" in content[:20000].lower():
        counted = written_colors(content.decode("utf-8", "replace"))
    else:
        raise ValueError(f"{file} is not a PNG or an SVG. Save the logo as PNG, or write the code of the color, such as #1F5FA8.")
    if found := main_colors(counted):
        return found
    raise ValueError(f"{file} has no colors besides white, black and what is transparent. Write the code of the color, such as #1F5FA8.")


def main_colors(counted):
    """The colors that are seen, out of all the ones that are there. The edges of a drawing have hundreds of steps between its color and the white behind: they are not colors of the logo."""
    groups = []
    for color, times in counted.most_common(20000):
        light, strength, _ = parts(color)
        if light > 0.95 and strength < 0.03 or light < 0.22 and strength < 0.03:
            continue
        near = next((group for group in groups if apart(color, group[0]) < 9), None)
        if near:
            near[1] += times
        elif len(groups) < 60:
            groups.append([color, times])
    whole, found = sum(times for _, times in groups), []
    for color, times in sorted(groups, key=lambda group: -group[1]):
        mixture = any(between(color, other, end) for other in found for end in ("#FFFFFF", "#000000"))
        if times >= whole * (0.12 if mixture else 0.02):
            found.append(color)
    return found[:4]


def between(color, one, other):
    """If a color is what comes out of mixing two others, as it happens in the edge between them."""
    color, one, other = ([int(code[place:place + 2], 16) for place in (1, 3, 5)] for code in (color, one, other))
    way = [end - start for start, end in zip(one, other)]
    share = sum(step * (value - start) for step, value, start in zip(way, color, one)) / (sum(step * step for step in way) or 1)
    return 0 <= share <= 1 and math.dist(color, [start + step * share for start, step in zip(one, way)]) < 14


def written_colors(text):
    """How many times each color is written in an SVG. Only where a color goes: the name of a piece can be #abc too."""
    found = collections.Counter()
    for said in re.findall(r"""(?:fill|stroke|stop-color|flood-color|(?<![\w-])color|background(?:-color)?)\s*[=:]\s*["']?\s*(#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|[a-zA-Z]+)""", text):
        if said.startswith("#"):
            code = said[1:]
            if len(code) in (4, 8) and not code[-(len(code) // 4):].strip("0"):  # its last digits say how transparent it is, and this one is not seen
                continue
            found[hexadecimal(code[:3] if len(code) < 6 else code[:6])] += 1
        elif said.startswith("rgb"):
            values = re.findall(r"([\d.]+)(%?)", said)[:3]
            if len(values) == 3:
                found["#" + "".join(f"{min(255, round(float(value) * (2.55 if percent else 1))):02X}" for value, percent in values)] += 1
        elif said.lower() in NAMED:
            found[NAMED[said.lower()]] += 1
    return found


def pixels(content):
    """How many pixels of a PNG have each color, without the ones that let see what is behind. A PNG is a list of pieces: IHDR says how it is, PLTE has its colors if it has few, and IDAT the pixels."""
    pieces, place = collections.defaultdict(bytes), 8
    while place + 8 <= len(content):
        size, name = struct.unpack(">I4s", content[place:place + 8])
        pieces[name] += content[place + 8:place + 8 + size]
        place += size + 12
    try:
        width, height, depth, kind, _, _, woven = struct.unpack(">IIBBBBB", pieces[b"IHDR"][:13])
        channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[kind]
        if woven or depth not in (1, 2, 4, 8, 16) or not 0 < width * height <= BIG:
            raise ValueError("this PNG is too big, or it is saved in a way that is not read here. Open it with Paint, make it smaller (1,000 pixels are enough) and save it again as PNG. Or write the code of the color, such as #1F5FA8.")
        row, step = (width * channels * depth + 7) // 8, max(1, channels * depth // 8)
        data = zlib.decompressobj().decompress(pieces[b"IDAT"], (row + 1) * height)
        if len(data) < (row + 1) * height:
            raise KeyError("it is cut")
    except (KeyError, struct.error, zlib.error):
        raise ValueError("this PNG is broken: it cannot be read. Save it again, or write the code of the color, such as #1F5FA8.") from None
    found, before = collections.Counter(), bytes(row)
    for number in range(height):
        start = number * (row + 1)
        before = unfiltered(data[start], bytearray(data[start + 1:start + 1 + row]), before, step)
        line = before[::2] if depth == 16 else before if depth == 8 else bytes(byte >> shift & (1 << depth) - 1 for byte in before for shift in range(8 - depth, -1, -depth))[:width]
        found.update(zip(*(line[channel::channels] for channel in range(channels))))
    clear, palette, counted = pieces[b"tRNS"], pieces[b"PLTE"], collections.Counter()
    for values, times in found.items():
        if kind == 3:
            solid, light = clear[values[0]:values[0] + 1] in (b"", b"\xff"), palette[values[0] * 3:values[0] * 3 + 3]
        elif kind in (0, 4):
            solid, light = kind == 0 or values[1] > 250, [values[0] * (255 // ((1 << depth) - 1) if depth < 8 else 1)] * 3
        else:
            solid, light = kind == 2 or values[3] > 250, values[:3]
        if solid and len(light) == 3:
            counted["#" + "".join(f"{one:02X}" for one in light)] += times
    return counted


def unfiltered(way, line, before, step):
    """A row of a PNG as it was. It is not saved as it is, but as what changes from the pixel on its left, from the one above or from both: like that it takes less."""
    if way == 1:
        for place in range(step, len(line)):
            line[place] = line[place] + line[place - step] & 255
    elif way == 2:
        line = bytearray(one + up & 255 for one, up in zip(line, before))
    elif way == 3:
        for place in range(len(line)):
            line[place] = line[place] + ((line[place - step] if place >= step else 0) + before[place] >> 1) & 255
    elif way == 4:
        for place in range(len(line)):
            left, up, corner = (line[place - step], before[place], before[place - step]) if place >= step else (0, before[place], 0)
            guess = left + up - corner
            far = abs(guess - left), abs(guess - up), abs(guess - corner)
            line[place] = line[place] + (left if far[0] <= far[1] and far[0] <= far[2] else up if far[1] <= far[2] else corner) & 255
    return line


PAGE, BAND, EDGE, GAP = (1280, 720), 72, 24, 16  # the page of the report, in the units of Power BI: its size, how high its band is, and the air around its pieces and between them


def places(totals, dates, groups):
    """Where each piece of the first page goes: the band with the title, a card for each total, the chart by dates if there is one, and the bars of each group."""
    def row(kind, count, top, height):
        width = (PAGE[0] - 2 * EDGE - GAP * (count - 1)) / count
        return [(kind, EDGE + number * (width + GAP), top, width, height) for number in range(count)]
    found, top = [("band", 0, 0, PAGE[0], BAND), *row("total", totals, BAND + GAP, 104)], BAND + 2 * GAP + 104
    if dates:
        height = 224 if groups else PAGE[1] - EDGE - top
        found, top = found + row("dates", 1, top, height), top + height + GAP
    return found + (row("group", groups, top, PAGE[1] - EDGE - top) if groups else [])


COFFEE = {
    "en": {"title": "Coffee sales", "sales": ["sales.csv", "sales_day_2.csv"], "products": "products.csv", "columns": ("date", "product_id", "units", "price", "product", "category"), "totals": ("Sales", "Units", "Sales lines"), "by": ("date", "product", "category")},
    "es": {"title": "Ventas café", "sales": ["ventas.csv", "ventas_dia_2.csv"], "products": "productos.csv", "columns": ("fecha", "id_producto", "unidades", "precio", "producto", "categoria"), "totals": ("Ventas", "Unidades", "Líneas de venta"), "by": ("fecha", "producto", "categoría")},
}
MONTHS = {"en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), "es": "ene feb mar abr may jun jul ago sep oct nov dic".split()}
WORDS = {
    "en": {"title": "Choose the style of your report", "intro": "This is how the first page of {} would look with each style. Tell Claude the name of the one that you like, or give your own colors.",
           "dark": "Any of them can be asked for in dark too.", "made_up": "The numbers are made up: here only the look counts. It is a drawing, and Power BI can show it a little differently.", "drawing": "It is a drawing: Power BI can show it a little differently.",
           "own": "Your colors", "in": {"light": "in light", "dark": "in dark"}, "own_for": "What comes out of {}", "charts": "The colors of the charts, in this order", "others": "To say if something goes well or badly, and from less to more", "good": "Good", "neutral": "Neither", "bad": "Bad", "low": "Less", "high": "More",
           "colors": "2. With which colors", "passes": "It passes the checks", "fails": "It does not pass all the checks", "least": "at least", "by": "by", "shows": "The first page of the report in this style"},
    "es": {"title": "Elige el estilo de tu informe", "intro": "Así quedaría la primera página de {} con cada estilo. Dile a Claude el nombre del que te guste, o dale tus colores.",
           "dark": "Cualquiera se puede pedir también en oscuro.", "made_up": "Las cifras son inventadas: aquí solo cuenta el aspecto. Es un dibujo, y Power BI puede enseñarlo un poco distinto.", "drawing": "Es un dibujo: Power BI puede enseñarlo un poco distinto.",
           "own": "Tus colores", "in": {"light": "en claro", "dark": "en oscuro"}, "own_for": "Lo que sale de {}", "charts": "Los colores de los gráficos, en este orden", "others": "Para decir si algo va bien o mal, y de menos a más", "good": "Bien", "neutral": "Ni bien ni mal", "bad": "Mal", "low": "Menos", "high": "Más",
           "colors": "2. Con qué colores", "passes": "Pasa las comprobaciones", "fails": "No pasa todas las comprobaciones", "least": "mínimo", "by": "por", "shows": "La primera página del informe con este estilo"},
}


def written(value, decimals, language):
    """A number as people write it in each language: 19,004.1 or 19.004,1."""
    text = f"{value:,.{decimals}f}"
    return text if language == "en" else text.translate(str.maketrans(",.", ".,"))


def coffee(language):
    """The first page of the example, the café, with its real numbers: they are read from its files, so they are always the ones of the guide."""
    words, folder = COFFEE[language], ROOT / "example" / language
    date, product_id, units, price, product, category = words["columns"]
    files = [str(folder / file) for file in words["sales"]]
    facts, products = sources.look(files[0]), str(folder / words["products"])
    rows = sources.clean(files, {"key": facts["key"], "required": [units], "columns": facts["columns"]})
    names = {row[product_id]: row for row in sources.clean(products, {"key": [product_id], "required": [], "columns": sources.look(products)["columns"]})}

    def added(group):
        found = {}
        for row in rows:
            found[group(row)] = found.get(group(row), 0) + row[units] * row[price]
        return found

    def bars(column):
        return [(name, value, written(value, 1, language)) for name, value in sorted(added(lambda row: names[row[product_id]][column]).items(), key=lambda one: -one[1])]
    sales, by = words["totals"][0], WORDS[language]["by"]
    totals = [written(sum(added(lambda row: 0).values()), 1, language), written(sum(row[units] for row in rows), 0, language), written(len(rows), 0, language)]
    return {"title": words["title"], "totals": list(zip(words["totals"], totals)), "dates": {"title": f"{sales} {by} {words['by'][0]}", "months": False, "points": sorted(added(lambda row: row[date]).items())},
            "groups": [{"title": f"{sales} {by} {name}", "bars": bars(column)} for name, column in zip(words["by"][1:], (product, category))], "made_up": False}


def invented(plan):
    """The first page of a plan, with its names and the same pieces as the report. Its numbers do not exist yet, so they are made up: always the same ones, and the page says so."""
    language, gold, kinds = plan["language"], plan["gold"], definitions.gold_columns(plan)
    dates = [name for name in gold["by"] if kinds[name] == "date"][:1]
    groups = [name for name in gold["by"] if kinds[name] != "date"][:2]
    first, by, months = gold["measures"][0]["name"], WORDS[language]["by"], gold.get("time") == "month"
    totals = [(measure["name"], written(value, 0 if definitions.number_format(plan, measure) == "#,0" else 2, language)) for measure, value in zip(gold["measures"], (48250.75, 12840, 3615, 920.5))]
    days = [(datetime.datetime(2026, 1 + number if months else 1, 1) + datetime.timedelta(0 if months else number), 100 + 26 * math.sin(number / 4) + 17 * math.sin(number * 1.7) + number * (4 if months else 0.5)) for number in range(12 if months else 90)]

    def bars(name):
        return [(f"{name} {letter}", value, written(value, 0, language)) for letter, value in zip("ABCDE", (15820, 12460, 9310, 6740, 3920))]
    named = {name: definitions.label(plan, definitions.TEXTS[language]["month"] if months and name in dates else name) for name in dates + groups}
    return {"title": plan["project"], "totals": totals, "dates": {"title": f"{first} {by} {named[dates[0]].lower()}", "months": months, "points": days} if dates else None,
            "groups": [{"title": f"{first} {by} {named[name].lower()}", "bars": bars(named[name])} for name in groups], "made_up": True}


def theirs(plan, rows):
    """The first page of a plan with what the rows of their files add up to, worked out on this computer. None if this drawing cannot show it: a chart that goes below zero, or that has nothing."""
    import focus  # here: it is made with the files of the approaches, and they use this one
    page, usual = invented(plan), {**plan, "gold": {**plan["gold"], "measures": plan["gold"]["measures"][:4]}}
    usual.pop("focus", None)
    numbers, first, kinds = focus.Numbers(usual, rows), plan["gold"]["measures"][0]["name"], definitions.gold_columns(plan)
    formats = {measure["name"]: definitions.number_format(plan, measure).partition(".")[2] for measure in usual["gold"]["measures"]}
    page["totals"] = [(name, written(numbers.total(name, {}) or 0, len(digits), plan["language"])) for name, digits in formats.items()]
    page["made_up"] = False
    dates, groups = ([name for name in plan["gold"]["by"] if (kinds[name] == "date") == dated][:most] for dated, most in ((True, 1), (False, 2)))
    added = lambda column: {value: numbers.total(first, {column: value}) or 0 for value in numbers.having(column) if value is not None}
    if dates:
        found = added(definitions.TEXTS[plan["language"]]["month"] if page["dates"]["months"] else dates[0])
        page["dates"]["points"] = [(datetime.datetime(*map(int, f"{value}-1".split("-")[:3])) if isinstance(value, str) else value, number) for value, number in sorted(found.items())]
    for piece, column in zip(page["groups"], groups):
        most = sorted(added(column).items(), key=lambda one: -one[1])[:8]  # the report has them all, with a bar to move along
        piece["bars"] = [(str(name), value, written(value, len(formats[first]), plan["language"])) for name, value in most]
    charts = [[value for _, value in page["dates"]["points"]] if dates else [1], *([value for _, value, _ in piece["bars"]] for piece in page["groups"])]
    return page if all(values and max(values) > 0 and min(values) >= 0 for values in charts) else None


def wide(text, size, font):
    """About how wide a text is. Nobody knows it until it is drawn, and in a drawing a text does not go to the next line: it goes over what is beside it."""
    room = sum(0.31 if letter in "iljtfrI.,:;'|!() " else 0.88 if letter in "mwMW@%" else 0.67 if letter.isupper() else 0.56 for letter in text)
    return size * room * {"Verdana": 1.2, "Calibri": 0.92, "Cambria": 0.97}.get(font, 1)


def high(size, font):
    """How high a line of a text is. It is always more than its letter, and each font says how much: with the same letter, a line of Segoe UI needs more room than one of Trebuchet MS."""
    return size * {"Segoe UI": 1.33, "Verdana": 1.22, "Tahoma": 1.21, "Trebuchet MS": 1.16, "Georgia": 1.14, "Calibri": 1.22, "Cambria": 1.17}.get(font, 1.15)


def cut(text, room, size, font):
    """The text or, if it does not fit, its beginning and three dots."""
    if wide(text, size, font) <= room:
        return text
    while text and wide(text + "…", size, font) > room:
        text = text[:-1]
    return text.rstrip() + "…"


def drawing(style, page, language):
    """The first page of the report in a style, drawn as its theme leaves it, in SVG: it needs no program, and it is seen well at any size."""
    font, corner, stroke = style["font"], 0 if style["contrast"] == "high" else 8, 3.5 if style["contrast"] == "high" else 2.5

    def text(x, y, said, size, color, room, weight=400, anchor="start"):
        return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{html.escape(cut(said, room / (1 if weight == 400 else 1.08), size, font))}</text>'

    def box(x, y, width, height, color, corner=0, line=None):
        edge = f' stroke="{line}"' if line else ""
        return f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height:.1f}" rx="{corner}" fill="{color}"{edge}/>'

    def card(x, y, width, height):
        return box(x, y, width, height, style["card"], corner, style["line"])

    def rule(x, y, to_x, color):
        return f'<line x1="{x:.0f}" y1="{y:.1f}" x2="{to_x:.0f}" y2="{y:.1f}" stroke="{color}"/>'

    def total(place, name, value):
        x, y, width, height = place
        bar = f'<path d="M{x + corner:.1f} {y} a{corner} {corner} 0 0 0 -{corner} {corner} v{height - 2 * corner} a{corner} {corner} 0 0 0 {corner} {corner} z" fill="{style["accent"]}"/>' if corner else box(x, y, 6, height, style["accent"])
        return card(*place) + (bar if style["theme"] else "") + text(x + 24, y + 35, name, 18, style["soft"], width - 40) + text(x + 24, y + 82, value, 40, style["ink"], width - 40, 600)

    def dates(place, title, months, points):
        x, y, width, height = place
        left, right, top, bottom = x + 80, x + width - 24, y + 52, y + height - 34
        most, step = max(value for _, value in points), 0
        step = next(size * 10 ** power for power in range(-3, 12) for size in (1, 2, 2.5, 5) if most / (size * 10 ** power) <= 3)
        lines = range(int(-(-most // step)) + 1)
        high = step * lines[-1]
        found = card(*place) + text(x + 20, y + 32, title, 19, style["text"], width - 40, 600)
        for number in lines:
            level = bottom - (bottom - top) * step * number / high
            found += rule(left, level, right, style["line"]) + text(left - 10, level + 5, written(step * number, 0 if step >= 1 else 3, language), 15, style["soft"], 64, anchor="end")
        each = (right - left) / len(points)
        middles = [left + each * (number + 0.5) for number in range(len(points))]
        levels = [bottom - (bottom - top) * value / high for _, value in points]
        if months:
            found += "".join(box(middle - each * 0.31, level, each * 0.62, bottom - level, style["data"][0], min(corner, 3)) for middle, level in zip(middles, levels))
        else:
            found += f'<polyline points="{" ".join(f"{middle:.1f},{level:.1f}" for middle, level in zip(middles, levels))}" fill="none" stroke="{style["data"][0]}" stroke-width="{stroke}" stroke-linejoin="round"/>'
        for number in range(0, len(points), max(1, len(points) // 8)):
            day, month = points[number][0], MONTHS[language][points[number][0].month - 1]
            found += text(middles[number], bottom + 22, month if months else f"{month} {day.day}" if language == "en" else f"{day.day} {month}", 15, style["soft"], 80, anchor="middle")
        return found

    def group(place, title, bars):
        x, y, width, height = place
        names, numbers = min(width * 0.3, max(wide(name, 16, font) for name, *_ in bars) + 4), max(wide(said, 16, font) for *_, said in bars) + 12
        left, right, top, each = x + 20 + names + 10, x + width - 20 - numbers, y + 48, (height - 64) / len(bars)
        found = card(*place) + text(x + 20, y + 32, title, 19, style["text"], width - 40, 600)
        for number, (name, value, said) in enumerate(bars):
            middle, long = top + each * (number + 0.5), (right - left) * value / bars[0][1]
            thick = min(44, each * 0.65)
            found += text(left - 10, middle + 5, name, 16, style["soft"], names, anchor="end") + box(left, middle - thick / 2, long, thick, style["data"][0], min(corner, 3)) + text(left + long + 8, middle + 5, said, 16, style["text"], numbers + 8)
        return found
    drawn = [box(0, 0, *PAGE, style["page"])]
    pieces = {"total": iter(page["totals"]), "group": iter(page["groups"])}
    for kind, *place in places(len(page["totals"]), page["dates"], len(page["groups"])):
        if kind == "band":
            strip = box(0, BAND - 6, PAGE[0], 6, style["accent"]) if style["theme"] else rule(0, BAND, PAGE[0], style["line"])
            drawn += [box(*place, style["brand"]), strip, text(EDGE, 45, page["title"], 30, style["on_brand"], PAGE[0] - 2 * EDGE, 600)]
        elif kind == "total":
            drawn.append(total(place, *next(pieces["total"])))
        elif kind == "dates":
            drawn.append(dates(place, **page["dates"]))
        else:
            drawn.append(group(place, **next(pieces["group"])))
    return f'<svg viewBox="0 0 {PAGE[0]} {PAGE[1]}" role="img" aria-label="{html.escape(WORDS[language]["shows"])}" font-family="{html.escape(font)}, sans-serif">{"".join(drawn)}</svg>'


LOOK = """:root{color-scheme:light}*{box-sizing:border-box}body{margin:0;background:#F3F4F6;color:#22262B;font:16px/1.5 "Segoe UI",system-ui,sans-serif}main{max-width:1320px;margin:0 auto;padding:36px 20px 60px}
h1{font-size:30px;line-height:1.2;margin:0 0 10px}h2{font-size:21px;line-height:1.25;margin:0}main>h2{font-size:25px;margin:44px 0 8px}.all.wide{grid-template-columns:1fr}h3{font-size:21px;line-height:1.25;margin:0}p{margin:0 0 6px;max-width:75ch}.small{color:#565C64;font-size:14px}.all{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,560px),1fr));gap:26px;margin-top:26px}
article{background:#fff;border:1px solid #D9DCE1;border-radius:12px;overflow:hidden}header,.about{padding:16px 18px}.about{padding-top:14px}svg{display:block;width:100%;height:auto;border-block:1px solid #D9DCE1}
.strip{display:flex;margin:4px 0 14px;border:1px solid #D9DCE1;border-radius:6px;overflow:hidden}.strip span{flex:1;min-width:0;padding:16px 2px 4px;font-size:11px;line-height:1.3;text-align:center;overflow:hidden}ul{list-style:none;margin:6px 0 0;padding:0;font-size:14px}li{display:flex;gap:8px;padding:2px 0}li b{margin-left:auto;font-weight:400;color:#565C64;white-space:nowrap}
.yes{color:#0B6B4F}.no{color:#A03000}.note{border-left:4px solid #D9DCE1;padding-left:10px;font-size:14px}
@media(max-width:600px){.strip:has(:nth-child(8)){display:grid;grid-template-columns:repeat(4,1fr)}}"""


def preview(styles, plan, file, language=None, page=None, drawn=None, above=None):
    """A page to choose: the first page of the report of the person in each style, with its colors and what is measured of them. It is one file, and it asks for nothing on the internet.
    styles: what make takes, one or some of them, or None for the whole gallery. plan: the one of the person, or None to see the café of the example. page: what theirs gives, if their numbers are known.
    drawn: for a report with an approach, what draws its page in a style. above: what goes before the styles, (the title of the page, its content), if there is more to choose."""
    language = plan["language"] if plan else language or "en"
    words, page = WORDS[language], page or (invented(plan) if plan else coffee(language))
    head = "h3" if above else "h2"
    say = html.escape

    def strip(colors):
        cells = (f'<span style="background:{color};color:{max("#FFFFFF", "#000000", key=lambda ink: contrast(ink, color))}">{say(said)}</span>' for color, said in colors)
        return f'<div class="strip">{"".join(cells)}</div>'

    def check(one):
        times, mark = 1 if one["least"] % 1 or one["value"] < 10 else 0, ("yes", "✓") if one["ok"] else ("no", "✗")
        return f'<li><span class="{mark[0]}">{mark[1]}</span>{say(one[language])}<b>{written(one["value"], times, language)} ({words["least"]} {written(one["least"], 1 if one["least"] % 1 else 0, language)})</b></li>'

    def article(wanted):
        style = make(wanted)
        about, measured = GALLERY.get(style["id"]), checks(style)
        name, used = (about[language]["name"], about[language]["for"]) if about else (words["own"], words["own_for"].format(", ".join(asked(wanted)["own"])))
        name += "" if style["mode"] == (about["mode"] if about else "light") else ", " + words["in"][style["mode"]]
        good = all(one["ok"] for one in measured)
        return f"""<article><header><{head}>{say(name)}</{head}><p class="small">{say(used)}.</p></header>
{drawn(style) if drawn else drawing(style, page, language)}
<div class="about">{"".join(f'<p class="note">{say(note)}</p>' for note in style["notes"][language])}
<p class="small">{words["charts"]}</p>{strip([(color, color) for color in style["data"]])}
<p class="small">{words["others"]}</p>{strip([*((style[part], words[part]) for part in ("good", "neutral", "bad", "low")), (style["middle"], ""), (style["high"], words["high"])])}
<strong class="{"yes" if good else "no"}">{words["passes"] if good else words["fails"]}</strong><ul>{"".join(map(check, measured))}</ul></div></article>"""
    chosen = list(GALLERY) if styles is None else [styles] if isinstance(styles, (str, dict)) else styles
    title = words["intro"].format("«" + page["title"] + "»" if language == "es" else "“" + page["title"] + "”")
    top = f'<h1>{say(above[0])}</h1>{above[1]}<h2>{words["colors"]}</h2>' if above else f'<h1>{words["title"]}</h1>'
    definitions.write(pathlib.Path(file), f"""<!DOCTYPE html>
<html lang="{language}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{say(above[0]) if above else words["title"]}</title><style>{LOOK}</style></head>
<body><main>{top}<p>{say(title)} {words["dark"]}</p><p class="small">{words["made_up"] if page["made_up"] else words["drawing"]}</p>
<div class="all">{"".join(map(article, chosen))}</div></main></body></html>
""")
    return file
