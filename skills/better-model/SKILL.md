---
name: better-model
description: Use it when somebody has the report of a project made with the new-project guide in Microsoft Fabric, and starts to ask it more - have we sold more than last month, how much this year, what part is of each product, which one goes first, the average of the last days - and to understand a star schema, with facts, dimensions, relationships, a calendar and DAX measures. "¿Hemos vendido más que el mes pasado?", "¿cuánto llevamos este año?", "¿qué parte es de cada producto?", "compáralo con el mes anterior", "quiero un modelo en estrella", "tabla de hechos y dimensiones", "un calendario", "medidas DAX", "star schema", "compare with last month", "year to date", "percentage of the total", "ranking". It looks, shows a plan they approve, makes a second model beside the usual one, and checks its numbers. Not for projects that were not made with new-project, and not to add a simple total to the usual report, which is for new-project.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/better_model.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/better_model.py" *)
---

# A better model: questions that a table of totals cannot answer, guided

The usual model reads one table that is already added up. It says how much, by day and by product. It cannot say if that is more than last month. This guide makes a second model, in a star: a table with each sale, one with the products, one with the days, joined by lines. The usual model, its report and its roles stay as they are.

Everything goes through one script. Do not create, change or delete anything in Fabric in any other way, and do not offer it, not even when they ask: no `fab` and no other tool. What the project did not create is not yours to touch.

```
python "${CLAUDE_SKILL_DIR}/scripts/better_model.py" <command> "<project folder>"
```

Run it exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. A command that needs more time ends by itself a little before, and says NOT FINISHED YET. Nothing is wrong and nothing is lost: say it in one line, and do what its NEXT says, which is almost always the same command again, as many times as it takes. It waits for the same work, does nothing twice, and needs no new yes. A command that was cut in the middle goes on in the same way. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

**For you, Claude:** this guide is new: its notebook and its totals have not run in Fabric yet, and nobody has seen its report in Power BI. If something fails the first time, say it as it is, with what the script says, and stop there. Do not correct it in Fabric. When the report is made, ask them to open it, and to tell you if something is cut, empty or over something else.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Short sentences, everyday words. Translate what the script prints. What is already in their language, copy it word for word.
- The rows are theirs: never open or print the data files. Give the numbers the script prints; never invent or round one.
- Do not promise a comparison with last year: this guide does not make it yet.
- Every line with ASK is a question for the person, not for you.

## 1. Look

You need the folder of their project: the one that the new-project guide created (it has `plan.json`: that is for you, not for them). If they did not say which one, ask for it: its name is enough. Do not look for one on the computer, do not take the current folder as the project, and do not take one from an earlier conversation. If they have no project yet, say that this guide works on one built at least until its semantic model, and offer the new-project guide (`/fabric-starter:new-project`): the café example is enough to try both.

`look "<project folder>"`. It asks Fabric nothing. Show the table of questions, with what the model answers today and what it would answer, and the drawing of the tables. **If all they want is answered today, say it: they do not need another model.** If something prevents it, say what it is and what to do, and stop there.

The words, the first time:

| | What it is | Like |
|---|---|---|
| **Fact table** (*tabla de hechos*) | One row for each thing that happened: a sale, with its day and its amounts | The receipts of the till, one after another |
| **Dimension** (*dimensión*) | One row for each thing that you look at the facts by: a product, with its name and its category | The label of each product: it is written once, and not on every receipt |
| **Relationship** (*relación*) | The line that joins two tables, by a key that both have | The number of the cloakroom: with it, each coat finds its owner |
| **Measure** (*medida*) | A total with a name. It is worked out when somebody looks, with what they are looking at | The total key of the till: it adds up what is in front of it |
| **Calendar** (*calendario*) | One row for each day, also the ones without sales. It is what lets you go one month back | The one on the wall: the days are there, even if nothing is written on them |

Why a star, if they ask: the facts in the middle, and around them what they are looked at by. Each thing is written in one place, and any question can cross them.

## 2. The plan

```
better_model.py draft "<project folder>" [--compare previous change year average share rank] [--by-choice] [--period] [--again]
```

Without options, it proposes the six comparisons: the month before, how much it has changed, how much this year, the average of the last 7 days, what part it is of the total, and its position. With `--compare`, only the ones that they say.

Two more, **only if they ask for them**, because each one is one more thing to learn:

- `--by-choice`: whoever looks chooses how a chart is split, by the product or by the category, with a list. Power BI calls it a field parameter.
- `--period`: a total can be seen as it is now, as it was the month before, or how much it has changed, without another total for each one. Power BI calls it a calculation group. A share of the total only says how it is now: with another month it would mislead, so it stays empty.

Both go in the model, for the reports that they make. The report of this guide comes without them: say it before they choose. In a report of theirs, each one goes in a slicer, and the first one also in the axis of the chart.

`draft` only writes the part `star` of `plan.json`, on this computer. After any change by hand in that part, run `plan "<project folder>"`, and repeat until there is no FIX. `draft --again` writes the proposal again, and the names of what is already made stay.

Show the plan **word for word as the script prints it**: the drawing, the tables and the lines below. If there is a NOTE, say it too, in their language: it is what the report will not show, or what gives an error to some people. Say that nothing has changed yet, and that with their yes a notebook runs, and a second model is made. **End your message there.**

## 3. Apply

With their yes, `apply "<project folder>"`. In this order: the notebook that makes the tables, its first run with its numbers, the model, its totals next to the ones of the usual model, its report, and at the end the pipeline, which from then on makes these tables too.

- **Every total has to say Match: yes, twice**: with silver, and with the usual model. If one says NO, the script stops before the report and the pipeline. Say it, and do what it says. Never explain a difference away.
- **A row for what has no match.** If a sale has a product that is not in the table of products, it is not lost: it goes to a row that says that nobody knows it. Say how many there are.
- **A table that keeps its history.** Each sale counts with what its product was on that day, as in gold. If a product changed its category, its old sales stay in the old one.
- **Who sees what.** If the project has roles, this model is born with the same ones, and what they do not see there is hidden here too. But the people do not come with them. Copy to the person the lines of WHO SEES IT, word for word, and do not say that it is ready to share until they have done them.
- If it says that somebody changed a piece in Fabric, or its files here, ask what they want. `apply "<project folder>" --replace` writes over what is in Fabric, after keeping a copy. Only with their yes.

Then answer the question that they came with, with its number. That number comes from `check`.

## 4. Check

`check "<project folder>"`. For each month, what each new total says, next to the same sum done apart, on this computer, with the totals of each day that the usual model gives. Then, the same for each product. It says Match: yes or NO. Use it the first time, and whenever somebody doubts a number.

**If the project has roles, it also asks the star as if it were each one,** with a temporary notebook: about two minutes more. There is one line for each role, and its numbers have to be the ones that the usual model has for it, with what is hidden there hidden here too. With NO, or with "not known", say it, and that this report is not to be shared yet. Do not say that a role is right if the script does not say it.

Things that look strange, and are right:

- The first month has no month before, and that is why it is empty. If it began after its first week, the second one is empty too: a whole month and half of one are not compared.
- A month that has ended, but without sales in its last days, counts as one that is halfway: it is compared up to the last day with sales.
- If the last month is halfway, it is compared with the same days of the month before, and not with the whole month. If not, it would always look as if it had gone down.
- The average counts only the days with sales.
- Without choosing a month, "the month before" says nothing: a year has no month before.

## 5. After it

- **Two orders that sound alike.** "Load the star again" (*actualiza la estrella*) is only new data: `run`. "Remake the star" (*rehaz la estrella*) is a change in their project, such as a total, a column or a role: `plan` and, with their yes, `apply`. If you do not know which one they want, ask.
- **After each load.** With a pipeline, its tables are made at the end of each one. Without it, or if the load was not done with the pipeline: `run "<project folder>"`.
- **If the roles change** in the usual model, with the data-rules guide: `apply` again, or this model stays with the ones of before. `look` says it.
- **If a total or a column changes** in the plan of the project: first gold, model and report, and then `plan` and `apply` here. Until then the star has the ones of before: `look` says it, and `run` and `check` stop.
- **If another table starts to keep its history**, or one stops, with the new-data guide: `plan` and `apply` again. Until then the notebook of the star stops, because it was written for the other way. `look` says it, and `apply` of new-data too.
- **If they go back to an earlier version**, with the save-versions guide, the pipeline can be one from before the star, and then nobody makes its tables. `look` says it, and `apply` puts it back.
- **To share it.** Whoever has the usual report does not have this one. The steps are the ones of the data-rules guide (`/fabric-starter:data-rules`), with this model and this report, and with one more thing in step 2: the card has to be able to read these tables too. `apply` says which ones.
- **Production.** The star stays in Tests for now: the to-production guide does not take it.

## Where there is no star yet

Without a date, or with gold in a warehouse or in a SQL database, `look` says it and nothing is made. The usual model works the same. Do not look for a way around it.

## When it is finished

**Delete.** The star goes with the project: `python "${CLAUDE_SKILL_DIR}/../new-project/scripts/remove.py" "<project folder>"` shows the list, and `--yes` only after they agree to it. This command is not one of the allowed ones, on purpose. In automatic mode Claude Code may not ask for permission: their yes to the list is what counts.
