"""What the person needs, and the pieces of the project that come from it.

The questions, the pieces and the rules are in route.json, in English and in Spanish, and the web page of the guide reads
the same file. A new question or a new piece is written there, and nowhere else.
"""
import json
import pathlib

ROUTE = json.loads((pathlib.Path(__file__).resolve().parents[1] / "route.json").read_text(encoding="utf-8"))
QUESTIONS = {question["id"]: question for question in ROUTE["questions"]}
DEFAULT = {name: question["default"] for name, question in QUESTIONS.items()}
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
    if "any" in when:
        return any(fits(one, needs) for one in when["any"])
    return all(needs[name] in values for name, values in when.items())


def pieces(needs):
    return [piece for piece in ROUTE["pieces"] if fits(piece.get("when", {}), needs)]


def later(needs):
    """The pieces that another guide of this plugin adds, once gold exists."""
    return [piece for piece in pieces(needs) if "guide" in piece]


def said(needs, name, lang="en"):
    """The answer to one question, as the person read it."""
    return next(option[lang]["label"] for option in QUESTIONS[name]["options"] if option["id"] == needs[name])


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


def print_piece(needs, name, lang):
    """The story of one piece, for when its turn comes."""
    words = ROUTE["words"][lang]
    for piece in pieces(needs):
        if piece["id"] == name:
            print(f"About {piece[lang]['name']}, to tell the person before their yes: " + " ".join(f"{words[part]}: {piece[lang][part]}." for part in ("need", "tech", "why", "how", "result")))
