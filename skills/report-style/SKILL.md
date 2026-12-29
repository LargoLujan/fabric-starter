---
name: report-style
description: Use it to change how the report of a project made with the new-project guide in Microsoft Fabric looks - its colors, its font, a band with its title, light or dark - with one of twelve styles, with the colors of a brand, or with the ones of a logo, and to take that style to other Power BI reports. "Ponle otros colores al informe", "quiero el informe con los colores de mi empresa", "dale un estilo más serio", "saca los colores de mi logo", "ponlo en oscuro", "que se vea bien en el proyector", "change the colors of my report", "use my brand colors", "make it look professional", "dark mode", "Power BI theme". It shows the report in every style in a page, writes a plan they approve, and changes only the look, never a number. Not for projects that were not made with new-project.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/report_style.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/report_style.py" *)
---

# Report style: colors and font, guided

The report that the new-project guide makes is plain on purpose. This guide gives it a style: colors that go together, a font, and a band with its title. The page, its totals and its numbers stay the same.

Everything goes through one script. Do not create, change or delete anything in Fabric in any other way, and do not write colors by hand in the files of the report.

```
python "${CLAUDE_SKILL_DIR}/scripts/report_style.py" <command> "<project folder>"
```

Run it exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. A command that says NOT FINISHED YET lost nothing: do the same command again. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Short sentences, everyday words. Translate what the script prints. Say *theme* only once, with what it is: the file where Power BI keeps the colors of a report.
- Every line with ASK is a question for the person, not for you. Ask one thing at a time.
- Do not choose for them by taste. If they ask for advice, look at what their data is about and at the column "good for", and propose one, with its reason.

## 1. Look

You need the folder of their project: the one that the new-project guide created. If they did not say which one, ask for it: its name is enough. Do not look for one on the computer, and do not take one from an earlier conversation. With no project yet, offer the new-project guide (`/fabric-starter:new-project`).

`look "<project folder>"`. It prints the twelve styles, and what each one is good for, and it leaves a page, `styles.html`, with the first page of **their** report drawn in all of them. Give them the table and the path of that page. It opens in the browser, with a double click in the folder of the project. The numbers in it are not theirs, and it is a drawing: Power BI can show it a little differently. Then ask what they want:

- **One of the twelve**, by its name.
- **The colors of their brand**: one is enough, and two are better. They are codes such as `#1F5FA8`. If they do not know them, whoever made their logo or their web page does.
- **Their logo**, a PNG or an SVG that they have on this computer: its colors are taken from it. The logo is read here, and it goes nowhere.

## 2. The plan

```
report_style.py draft "<project folder>" --style <id>
report_style.py draft "<project folder>" --color "#1F5FA8" ["#E07B26"]
report_style.py draft "<project folder>" --logo "<file>"
```

With any of them, `--dark` or `--light`, and `--font` with one of: Segoe UI, Arial, Verdana, Tahoma, Trebuchet MS, Georgia, Calibri, Cambria. `--none` leaves the report as it was at the beginning.

It only writes the part `style` of `plan.json`, on this computer, and puts the chosen one first in `styles.html`. All the other colors come out of theirs, and they are measured, not chosen by eye: that the text is easy to read, that bars and lines stand out, and that people with color blindness tell them apart. That is why a color can go a little darker in the text: the plan says when.

Show the plan **word for word as the script prints it**, the table and the lines below, and say that nothing has changed yet. **End your message there.** To try another one, run `draft` again as many times as they want.

## 3. Apply

With their yes, `apply "<project folder>"`. It writes the report again, with its style, and gives the link. If they had it open, they have to reload the page.

**"Was changed in Fabric"** means that somebody added or moved something in the report there. This guide writes the report whole, so ask what they want: *keep theirs* and leave it, or *write it again* with `apply "<project folder>" --replace`, only after their yes. It saves first a copy of theirs in `copies/`, in the project folder. There is a third way, that touches nothing: `theme "<project folder>"` leaves the style in a file, and they put it in their report by hand, in Fabric: **Edit**, **View**, **Theme** and, in **Theme settings**, **Import theme**. Then, they save.

## 4. The same style in other reports

`theme "<project folder>"` leaves it in a file, `theme-<id>.json`. In Power BI Desktop: **Design**, **Import theme**. In an older one: **View**, the arrow of **Themes**, **Browse for themes**. The file is theirs, and it works in reports that this guide did not make.

## What this guide does not do

- It does not put the logo itself in the report: only its colors. They can add it by hand, in Fabric: **Edit**, **Insert**, **Image**.
- It does not change which charts there are. For more pages, with months compared and a detail, there is the better-model guide (`/fabric-starter:better-model`).
- The copy in Production takes its style from Tests: change it here, and take it there with the to-production guide (`/fabric-starter:to-production`).

## If something fails

The script prints STOPPED and the reason. Say it in plain words with the one thing to do. If the reason is not there, do not guess it: say that you do not know it, and give them the link. Do not look for another way around it, and do not delete or overwrite anything the project did not create.
