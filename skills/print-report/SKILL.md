---
name: print-report
description: Use it to have on paper, or in a PDF, the numbers of a project made with the new-project guide in Microsoft Fabric - a sheet for a meeting, a PDF to send or to file, a long table that goes on in the next page with its titles, a total for each group, the same each time (a paginated report) - and to get the link that opens it with some dates or a category already chosen. "Quiero imprimir el informe", "un informe para imprimir", "necesito una hoja para la reunión", "sácame un PDF con los totales", "el PDF de septiembre, solo las bebidas", "que salga igual cada mes", "informe paginado", "print the report", "a PDF for the meeting", "a report to print", "paginated report". It looks at the model, shows a plan they approve, puts one piece in Fabric, and checks its total against the one of the model. Not for projects that were not made with new-project, and not to change the report that is looked at on a screen.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/print_report.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/print_report.py" *)
---

# A report to print, guided

The report that they have is for looking at on a screen. This one is for paper: the name of the project and the dates on each sheet, a table that goes on in the next one with its titles, a total for each group, and a PDF that comes out the same each time. In Fabric it is called a *paginated report* (*informe paginado*).

Everything goes through one script. Do not create, change or delete anything in Fabric in any other way, and do not offer it, not even when they ask: no `fab` and no other tool. What the project did not create is not yours to touch.

```
python "${CLAUDE_SKILL_DIR}/scripts/print_report.py" <command> "<project folder>"
```

Run it exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. A command that needs more time ends by itself a little before, and says NOT FINISHED YET. Nothing is wrong and nothing is lost: say it in one line, and do what its NEXT says, which is almost always the same command again, as many times as it takes. It waits for the same work, does nothing twice, and needs no new yes. A command that was cut in the middle goes on in the same way. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

**For you, Claude:** this guide is new, and nobody has opened one of its papers in the real Fabric yet. If something fails the first time, say it as it is, with what the script says, and stop there. Do not correct it in Fabric.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Short sentences, everyday words. Translate what the script prints. Say *the paper* or *the report to print* (*el informe para imprimir*).
- The rows are theirs: never open or print the data files. Give the numbers the script prints; never invent or round one.
- Every line with ASK is a question for the person, not for you. A NOTE or a WARNING, you tell it in one short sentence.

What they ask for says where to start, also when it comes in the same line as the command:

- Nothing else, "I want to print it", "a PDF for the meeting": in 1.
- What it has to have, already decided ("sales by shop, on its side"): `look`, only to know the columns, and then 2 with those options.
- "Give me the PDF of September, only the drinks", when there is a paper already: in 4.
- "Does the paper say the same as the report?": `check`, in 3.
- "Send it by email every Monday": in 5.

## 1. Look

You need the folder of their project: the one that the new-project guide created (it has `plan.json`: that is for you, not for them). If they did not say which one, ask for it: its name is enough. Do not look for one on the computer, do not take the current folder as the project, and do not take one from an earlier conversation. If they have no project yet, say that this guide works on one built at least until its semantic model, and offer the new-project guide (`/fabric-starter:new-project`): the café example is enough to try both.

`look "<project folder>"`: what the model adds up to now, the columns that the paper can have, and if there is one already. Say it in two or three lines. A NOTE about the license goes first: without a paid one of Power BI, Fabric will most likely not take the paper, and they decide if they go on. If they are not sure of what they need:

| | The report that they have | The report to print |
|---|---|---|
| For | Looking at it, clicking, asking it another thing | Printing it, signing it, sending it, keeping it |
| A long table | The part that fits, and the rest by scrolling | All its rows, on as many sheets as it takes |
| Charts | Yes | No, only the table |
| Each time | As each person leaves it | The same sheet, with the dates that were asked for |

If they only want to look at it on the phone or on the computer, it is the one that they have: say it, and do not make another piece.

## 2. The plan

Do not ask anything before it: `draft` proposes a whole sheet, and it is easier to correct something that they can see.

```
print_report.py draft "<project folder>" [--group COLUMN] [--rows COLUMN] [--totals TOTAL ...] [--ask COLUMN ...] [--landscape | --portrait] [--size a4|letter] [--name NAME] [--again]
```

- `--group` is a part for each value, with its total: for a column with few values, such as the category. `--group none`: only one table.
- `--rows` is a row for each value: the product, the month, or the day.
- `--totals` are the ones that go side by side: four on an upright sheet, and six with `--landscape`.
- `--ask` is what it asks before it opens. With the column of the dates, it asks from and to. With any other one, which values. `--ask none`: nothing.
- `--size letter` is the paper of the United States. `--name` can only be chosen before it is in Fabric.

Only what is written changes, and the rest stays. `--again` proposes everything again. The columns and the totals are the ones that `look` prints, in quotes if they have spaces.

`draft` only writes the part `paper` of `plan.json`, on this computer, and shows the plan. After any change by hand in that part, run `plan "<project folder>"`, and repeat until there is no FIX.

Show the plan **word for word as the script prints it**, the table and the lines below. Say that nothing has changed yet, and that with their yes one piece is added. **End your message there.**

## 3. Apply, and check

With their yes, `apply "<project folder>"`. Then `check "<project folder>"`, without asking again: it changes nothing. It takes the paper out of Fabric and adds it up, next to the model. Give them the numbers, and the link.

If Fabric does not let anybody take it out like that, `check` says it, and it is not a failure: some companies have it switched off. Then give them the link and the numbers that it prints, and ask them to look at the last line of the last sheet. They are the ones who say if it matches.

What they will see: above, what it asks, already filled in so that everything comes out. After changing something, **View report** (*Ver informe*). To have it on paper: **Export** (*Exportar*), **PDF**, and they print that file. It can also come out in Excel or in Word.

## 4. Open it with something chosen

```
print_report.py open "<project folder>" [--from YYYY-MM-DD] [--to YYYY-MM-DD] [--only "Category = Food / Drinks"] [--pdf]
```

It gives a link, and changes nothing. With `--pdf`, the link downloads the PDF. They can keep it: the same link gives the same sheet, with the data of that day. The last day goes whole. Only what the paper asks can be chosen: for another column, 2 with `--ask`.

- The link gives **no permission**. Whoever opens it needs the paper shared with them, and to see the data of the model. It is the same as with the report that they have: the data-rules guide (`/fabric-starter:data-rules`) says who sees what, and how it is shared.
- What was chosen is written in the link. If it is the name of a person, whoever has the link reads it.
- Each person reads with their own account. If the model has roles, each one gets on paper only what is theirs. Choosing something in the link is not security: anybody can change it.

## 5. What only they can do, in Fabric

- **Send it by email by itself.** Open the paper, **Subscribe** (*Suscribirse*), and there: who gets it, how often, and the PDF attached. Say this before anything else: **what is sent is what the person who creates it can see**, and not what each one who gets it may see. If each person has to see different rows, one subscription for all of them shows too much.
- **Print by itself.** Fabric does not do it: it gives the PDF, and somebody prints it.
- **Another design**, such as a logo or another font: with Report Builder (*Generador de informes*), a program of Microsoft for Windows. This guide does not use it. What they change there stays: `apply` stops before writing over it. Then ask what they want. To keep theirs, leave it as it is. To have again the one of the guide, `apply "<project folder>" --replace`, which saves first a copy of theirs in `copies/`, in the project folder. Do not promise that the editor of the web opens it.

## When something changes

- **The data.** Nothing to do: the paper asks the model each time that it is opened.
- **The plan**: another total, another column, the name of the project. First, the steps that the new-project guide names. If the paper is from before, `look` and `open` say it: `plan`, their yes, and `apply` again. It is the same piece, with the same link.
- **Production.** The paper does not go there yet with the to-production guide. Say it if they ask.
- **Delete.** It goes with the project: `python "${CLAUDE_SKILL_DIR}/../new-project/scripts/remove.py" "<project folder>"` shows the list, and `--yes` only after they agree to it. This command is not one of the allowed ones, on purpose. In automatic mode Claude Code may not ask for permission: their yes to the list is what counts.
