"""What the person needs, and the pieces of the project that come from it.

The questions, the pieces and the rules are in route.json, in English and in Spanish, and the web page of the guide reads
the same file. A new question or a new piece is written there, and nowhere else.
"""
import json
import pathlib

ROUTE = json.loads((pathlib.Path(__file__).resolve().parents[1] / "route.json").read_text(encoding="utf-8"))
QUESTIONS = {question["id"]: question for question in ROUTE["questions"]}
DEFAULT = {name: question["default"] for name, question in QUESTIONS.items()}
ORIGIN = ROUTE["origin"]
LANGUAGES = {"en": "English", "es": "Español"}
LETTERS = "ABCD"
DESTINATION = {"report": "lakehouse", "sql": "warehouse", "app": "sqldatabase"}


def read(answers):
    """The answers written as name=value, or with the letter of the option. What was not answered has the simplest answer."""
    needs = dict(DEFAULT)
    for answer in answers or []:
        name, _, value = answer.partition("=")
        if name in QUESTIONS and len(value) == 1:  # the letter that the person said: nobody has to translate it
            value = next((option["id"] for letter, option in zip(LETTERS, QUESTIONS[name]["options"]) if letter == value.upper()), value)
        if name not in QUESTIONS or value not in [option["id"] for option in QUESTIONS[name]["options"]]:
            raise ValueError(f"'{answer}' is not an answer. They are: " + "; ".join(f"{name}={'|'.join(option['id'] for option in question['options'])}" for name, question in QUESTIONS.items()))
        needs[name] = value
    return needs


def fits(when, needs):
    """If a rule of route.json is true. "?" is what nobody has said yet, such as where the data is."""
    if "any" in when:
        return any(fits(one, needs) for one in when["any"])
    return all(needs.get(name, "?") in values for name, values in when.items())


def pieces(needs):
    return [piece for piece in ROUTE["pieces"] if fits(piece.get("when", {}), needs)]


def later(needs):
    """The pieces that another guide of this plugin adds, once gold exists."""
    return [piece for piece in pieces(needs) if "guide" in piece]


def said(needs, name, lang="en", part="label"):
    """The answer to one question, as the person read it, or its technical name."""
    return next(option[lang][part] for option in QUESTIONS[name]["options"] if option["id"] == needs[name])


def heard(words):
    """What came with the command, written by the web page of the guide: lang, from, project, workspace and the four needs. What is wrong is as if it was not said."""
    known = {"lang": list(LANGUAGES), "from": [option["id"] for option in ORIGIN["options"]], **{name: [option["id"] for option in question["options"]] for name, question in QUESTIONS.items()}}
    answers, strange = {}, []
    for word in words:
        name, _, value = word.partition("=")
        name, value = name.strip().lower(), value.strip()
        if len(value) > 1 and value[0] + value[-1] in ('""', "''", "\u201c\u201d"):  # the quotes of the command, and not an apostrophe that is part of the name
            value = value[1:-1].strip()
        if name in ("project", "workspace") and value or value in known.get(name, []):
            answers[name] = value
        else:
            strange.append(word)
    return answers, strange


def way(answers):
    """How the data comes in, when the answers leave only one way. Nothing if the person has to choose it: route.json asks it then."""
    origin = answers.get("from")
    if answers.get("code") == "yes" or origin == "web":
        return "notebook"
    if origin and answers.get("code") == "no" and not any(ask["id"] == "way" and fits(ask["when"], answers) for ask in ROUTE["asks"]):
        return "copy" if origin in ("example", "file", "fabric") else "dataflow"


def print_start(answers, strange, lang):
    """What the person has already chosen on the web page, and only what is left to ask, in its order."""
    words = {**answers, **{name: "yes" if name in answers else "no" for name in ("project", "workspace")}}
    asked = [name for name in QUESTIONS if name not in answers]
    print("\nALREADY ANSWERED on the web page of the guide. Do not ask any of these again:")
    if "lang" in answers:
        print(f"- The language: {LANGUAGES[lang]}")
    if "from" in answers:
        print(f"- {ORIGIN[lang]['ask']} **{next(option[lang]['label'] for option in ORIGIN['options'] if option['id'] == answers['from'])}**")
    print("\n".join(f"- {question[lang]['ask']} **{said(answers, name, lang)}** ({said(answers, name, lang, 'tech')})" for name, question in QUESTIONS.items() if name in answers))
    for name in ("project", "workspace"):
        if name in answers:
            print(f"- The {name}: {answers[name]}")
    if strange:
        print(f"Not understood, so ask it if it matters: {', '.join(strange)}")
    print("\nSTILL TO ASK, one at a time and in this order. Skip what they tell you on the way:")
    left = (["The language, before anything else"] if "lang" not in answers else []) + ([ORIGIN[lang]["ask"]] if "from" not in answers else [])
    if asked:
        left.append("What they need: run route --lang " + lang + ". It prints the questions, word for word" + (". Only these: " + ", ".join(asked) if len(asked) < len(QUESTIONS) else ""))
    print("\n".join(f"- {one}" for one in left + [ask[lang] for ask in ROUTE["asks"] if fits(ask["when"], words)]))
    if notes := [note[lang] for note in ROUTE["notes"] if fits(note["when"], words)] if not asked else []:
        print(f"\n{ROUTE['words'][lang]['good']}, already said on the page:\n" + "\n".join(f"- {note}" for note in notes))
    if not asked:
        print("\nFor the plan: draft --needs " + " ".join(f"{name}={answers[name]}" for name in QUESTIONS) + (f" --load {way(answers)}" if way(answers) else ". The way to bring the data is one of the questions that are left: 'How to bring it'"))
        print("They have seen the map on the page: do not show it again. Say in one or two sentences what you are going to build together, with their answers, and ask the first thing that is left.")


def print_questions(lang):
    print("Ask these four together, with these words and no others. For each option: its letter and its name, | an everyday comparison and the technical name. "
          "Then write what they answered with the letters, such as: route --needs " + " ".join(f"{name}=A" for name in QUESTIONS) + ". Those names are for you: the person never sees them.")
    for number, (name, question) in enumerate(QUESTIONS.items(), 1):
        print(f"\n{number}. {question[lang]['ask']}  [{question[lang]['short']}] ({name})")
        for letter, option in zip(LETTERS, question["options"]):
            words = option[lang]
            print(f"  {letter}. {words['label']} | {words['like']}. {words['tech']}" + ("  (the simplest)" if option["id"] == question["default"] else ""))


def print_map(needs, lang, asked=True):
    """The whole project before anything exists: each piece, what it is for and with what."""
    words, last = ROUTE["words"][lang], None
    print(f"\n{words['title']}\n\n{words['said' if asked else 'simple']}:\n")
    print("\n".join(f"- {question[lang]['ask']} **{said(needs, name, lang)}**" for name, question in QUESTIONS.items()))
    for number, piece in enumerate(pieces(needs), 1):
        part = "later" if "guide" in piece else "first"
        if part != last:
            print(f"\n**{words[part]}**\n\n| | {words['need']} | {words['tech']} | {words['why']} |\n|---|---|---|---|")
            last = part
        text = piece[lang]
        print(f"| {number}. {text['name']} | {text['need']} | {text['tech']} | {text['why']} |")
    if notes := [note[lang] for note in ROUTE["notes"] if fits(note["when"], needs)]:
        print(f"\n**{words['good']}**\n")
        print("\n".join(f"- {note}" for note in notes))
    print("\nNext: copy the map to the person word for word, with its two tables. Nothing exists yet, and they can change an answer. Before that, compare what they said, above, with what they really answered. Ask if the map is right.")


def print_grow(done, lang):
    """What can come once the project is built, each thing with its guide. It is not in the map: nobody has asked for it. done: the ones that the project already has."""
    for piece in ROUTE["grow"]:
        text = piece[lang]
        print(f"from here, {'done' if piece['id'] in done else 'if they want it'}: {text['name']}. {text['need']} ({text['tech']}), with /fabric-starter:{piece['guide']}")


def print_piece(needs, name, lang):
    """The story of one piece, for when its turn comes."""
    words = ROUTE["words"][lang]
    for piece in pieces(needs):
        if piece["id"] == name:
            print(f"About {piece[lang]['name']}, to tell the person before their yes: " + " ".join(f"{words[part]}: {piece[lang][part]}." for part in ("need", "tech", "why", "how", "result")))
