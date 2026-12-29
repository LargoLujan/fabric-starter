---
name: report-style
description: Use it to choose what the report of a project made with the new-project guide in Microsoft Fabric tells, and how it looks - which KPIs are the best ones for the data, on a page made for an area (in-store sales, online sales, marketing, finance, people, workplace safety, students, operations, customer service, stock) - and its colors, font, light or dark, with one of twelve styles, the colors of a brand or the ones of a logo. "¿Qué KPIs me pongo?", "un cuadro de mando de recursos humanos", "un informe de accidentes para prevención", "enfócalo a ventas", "ponle los colores de mi empresa", "saca los colores de mi logo", "ponlo en oscuro", "which KPIs should I use", "make it a marketing dashboard", "use my brand colors", "dark mode", "Power BI theme". It draws their report in each approach and in each style, writes a plan they approve, and writes again only what changes. Not for projects that were not made with new-project.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/report_style.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/report_style.py" *)
---

# Report style: what the report tells, and how it looks, guided

The report that the new-project guide makes is the same for any data, on purpose: some totals, a chart by date and bars by group. This guide changes two things, together or one at a time:

- **What it tells: an approach.** A page made for one area, with the numbers that this area looks at (its *KPIs*), the charts that answer its questions, and an order to read them. There are ten: in-store sales, online sales, marketing, finance, people, workplace safety, students, operations, customer service and stock.
- **How it looks: a style.** Colors that go together, a font, and a band with its title. There are twelve, or theirs.

Everything goes through one script. Do not create, change or delete anything in Fabric in any other way, and do not write charts, formulas or colors by hand in the files of the report.

```
python "${CLAUDE_SKILL_DIR}/scripts/report_style.py" <command> "<project folder>"
```

Run it exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. A command that says NOT FINISHED YET lost nothing: do the same command again. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Short sentences, everyday words. Translate what the script prints. Say what a *KPI* is the first time: a number that says if something is going well. Say *theme* only once, with what it is: the file where Power BI keeps the colors of a report.
- Every line with ASK is a question for the person, not for you. Ask one thing at a time.
- Do not choose for them by taste. If they ask for advice about the approach, the first one of the table is the one that fits their data best: say why with the KPIs that come out of it. About the style, look at what their data is about and at the column "good for".
- Never make up a KPI, a column or a target. If a KPI does not come out of their data, say what is missing: the script says it.

## 1. Look

You need the folder of their project: the one that the new-project guide created. If they did not say which one, ask for it: its name is enough. Do not look for one on the computer, and do not take one from an earlier conversation. With no project yet, offer the new-project guide (`/fabric-starter:new-project`).

`look "<project folder>"`. It prints the approaches that fit **their** data, with the KPIs that come out of it and what the others need, and the twelve styles. It leaves a page, `styles.html`, with their report drawn in each approach and in each style. Give them the tables and the path of that page. It opens in the browser, with a double click in the folder of the project. If their data is in files on this computer, the numbers are theirs; if not, the page says that they are made up. It is a drawing: Power BI can show it a little differently.

If they only came for the colors, go to them. If not, first **what it tells**:

1. Ask which approach they want, or none.
2. `look "<project folder>" --focus <id>` prints its KPIs one by one: what each one answers, how it is worked out with their columns, and what to keep in mind. Show the tables word for word, and ask if they want those KPIs and if a column was understood wrong. The lines with `For --kpi` and `For --column` are for you.
3. Ask if they have a **target** for one of them: the number from which they are happy, such as 3% or 200 a day. On the wrong side of it, the report shows that KPI in red. A target is theirs: never propose one, and without it the page works the same.

Then **how it looks**. An approach comes with a style that goes well with it: ask if they like that one, or want another one:

- **One of the twelve**, by its name.
- **The colors of their brand**: one is enough, and two are better. They are codes such as `#1F5FA8`. If they do not know them, whoever made their logo or their web page does.
- **Their logo**, a PNG or an SVG that they have on this computer: its colors are taken from it. The logo is read here, and it goes nowhere.

## 2. The plan

```
report_style.py draft "<project folder>" --focus <id> --kpi "<name>" "<another>" --target "<name>=3%" --column "<role>=<column>"
report_style.py draft "<project folder>" --focus none
report_style.py draft "<project folder>" --style <id>
report_style.py draft "<project folder>" --color "#1F5FA8" ["#E07B26"]
report_style.py draft "<project folder>" --logo "<file>"
```

`--kpi`, `--target` and `--column` are only for what they want in another way: without them, the page has the KPIs that fit in it. The approach and the style can go in the same command. With any style, `--dark` or `--light`, and `--font` with one of: Segoe UI, Arial, Verdana, Tahoma, Trebuchet MS, Georgia, Calibri, Cambria. `--none` leaves the report without colors of its own, and `--focus none` takes it back to the usual page.

It only writes `plan.json`, on this computer, and `styles.html` again, with what they chose first. If it says ASK, ask it before showing the plan: often it is a word of their data that it did not understand, and the numbers depend on it. All the colors come out of theirs, and they are measured, not chosen by eye: that the text is easy to read, that bars and lines stand out, and that people with color blindness tell them apart. That is why a color can go a little darker in the text: the plan says when.

**A KPI of their own**, that no approach has, goes in `plan.json`, in `focus.kpis`: `{"id": "own", "name": "Sales per hour", "formula": "Sales / Hours", "percent": false, "good": "up"}`. Its formula uses the names of their totals; `good` is `up`, `down` or empty. Then run `plan "<project folder>"`.

Show the plan **word for word as the script prints it**, the table and the lines below, and say that nothing has changed yet. If the approach changes, offer to save a version before (`/fabric-starter:save-versions`): with it, the report of now comes back with one order. **End your message there.** To try another one, run `draft` again as many times as they want.

## 3. Apply

With their yes, `apply "<project folder>"`. It writes again only what is not as the plan says: with other colors or a target, only the report; with other KPIs, the model too; with a total that was not there, the table of gold first. That one takes longer, because it is added up again. If they had the report open, they have to reload the page.

With an approach, it ends with a table of what each KPI says now, asked to the model in Fabric. If their data is in files on this computer, each one is worked out apart with them, and the line with `Match` says if both give the same. Show the table and that line. **A NO stops the work**: say which KPI, and do not give the report as good.

**"Was changed in Fabric"** means that somebody added or moved something in a piece there. It looks at all of them before it writes the first one. This guide writes them whole, so ask what they want: *keep theirs* and leave it, or *write it again* with `apply "<project folder>" --replace`, only after their yes. It saves first a copy of theirs in `copies/`, in the project folder. For the colors there is a third way, that touches nothing: `theme "<project folder>"` leaves the style in a file, and they put it in their report by hand, in Fabric: **Edit**, **View**, **Theme** and, in **Theme settings**, **Import theme**. Then, they save.

When it is done, show them the button **How to read it**, at the top of the report: it takes them to a page that says, for each KPI, what it answers, how it is worked out and what to keep in mind.

## 4. The same style in other reports

`theme "<project folder>"` leaves it in a file, `theme-<id>.json`. In Power BI Desktop: **Design**, **Import theme**. In an older one: **View**, the arrow of **Themes**, **Browse for themes**. The file is theirs, and it works in reports that this guide did not make.

## What this guide does not do

- It does not say if a number is good for their business: that depends on them. The help says how each KPI is worked out, and where its definition comes from.
- One report has one approach. For another one, such as finance and marketing, one project for each.
- The model in a star (`/fabric-starter:better-model`) and the report to print (`/fabric-starter:print-report`) keep their own totals: they do not have these KPIs yet. With an approach, the totals that it added go in them with their own guide.
- It does not put the logo itself in the report: only its colors. They can add it by hand, in Fabric: **Edit**, **Insert**, **Image**.
- It does not decide who sees the report. With data about people, such as a team or students, say it: whoever opens it sees all of it, unless there are roles (`/fabric-starter:data-rules`).
- The copy in Production takes all this from Tests: change it here, and take it there with the to-production guide (`/fabric-starter:to-production`).

## If something fails

The script prints STOPPED and the reason. Say it in plain words with the one thing to do. If the reason is not there, do not guess it: say that you do not know it, and give them the link. Do not look for another way around it, and do not delete or overwrite anything the project did not create.
