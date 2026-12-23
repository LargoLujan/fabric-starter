---
name: new-data
description: Use it when new data arrives to a project made with the new-project guide and it has to load only what is new (an incremental load) instead of everything each time - new files, new or changed rows, rows deleted in the source - and to understand overwrite, append and merge (upsert) in bronze, silver and gold. "Carga incremental", "que solo cargue lo nuevo", "upsert", "merge", "me llega un fichero nuevo cada día", "load only the new rows". It asks a few questions for each table, shows a plan they approve, rewrites the notebooks and the pipeline, and shows the numbers of each load. Not for projects that were not made with new-project.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/load.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/load.py" *)
---

# New data: load only what is new, guided

A project made with the new-project guide rewrites everything in each load. That is right while it is small. This guide changes it so that each load brings only what is new, and shows, with numbers, what each way of writing does.

Everything goes through one script. Do not create, change or delete anything in Fabric in any other way, and do not offer it, not even when they ask: no `fab` and no other tool. What the project did not create is not yours to touch: an old project, the work of someone else, a whole workspace. If they want it gone, they delete it themselves in Fabric: say where.

```
python "${CLAUDE_SKILL_DIR}/scripts/load.py" <command> "<project folder>"
```

Run it exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Before you know the project, the language they wrote in; if they only typed the command, ask for the folder in English and in Spanish, one short line each. Short sentences, everyday words. Translate what the script prints.
- The rows are theirs: never open or print the data files. Give the numbers the script prints; never invent or round one.
- Every line with ASK is a question for the person, not for you.
- One word for each thing, always the same: the one the plan uses. In Spanish, *área de trabajo*, *cuaderno* and *pipeline*, never *workspace*, *notebook* or *canalización*. Bronze, silver and gold are names: they are not translated. The three ways are *reescribir*, *añadir* and *actualizar*. Their English names (overwrite, append, merge) go once, in the header of the table below, because Fabric uses them. Never say *upsert* or *watermark*: say what it does.
- Do not name what is inside this guide: the script, its commands or its files (`plan.json`, `draft`, `status`...). Say what it is for them: the plan, the project folder, the summary of what each table does. If something was refused or had to be done in another way, say the result, not how.

## The three ways of writing a table

Explain them the first time, with this table, in their language. Everything else is built on it.

| | Overwrite | Append | Merge |
|---|---|---|---|
| What it does | Deletes what there was and writes it all again | Adds the new rows at the end | Looks for each row by its key: adds the new ones, changes the ones that changed, and can delete the ones that went |
| Good for | Small tables, and sources that always send everything | Rows that never change: events, logs, the history of what arrived | Tables with a key whose rows change: a sale corrected, a customer who moves |
| The risk | Slow when the table grows, and what is not in the last load is lost | A row that changes is counted twice, and a file loaded twice too | It needs a key that does not repeat, and a delete has to be seen to be done |

Where each one goes. This part is for you: tell them only what you propose for their tables, one short line each, without the technical names:

- **Bronze** keeps what arrived, as it came: *append*, one batch after another, is its history. *Overwrite* only when everything comes each time.
- **Silver** keeps one row for each key, in its latest version: *merge*. Without a key there is no merge. If the old versions matter too, *history* (a slowly changing dimension of type 2, SCD type 2): a change closes the version that was valid and opens a new one, with `_valid_from`, `_valid_to` and `_current`, and nothing is deleted. Gold then joins each row of the main table with the version that was valid on its date: when a product changes category today, the sales of before keep the category they had.
- **Gold** is the answer, and it is small: *overwrite*, only when silver changed. With a date in gold, *merge* adds up again only the days that changed.

The first load is always complete. From then on, only what is new. When nothing new arrived, a second load leaves silver and gold as they were: that is why it is safe to run it twice.

## 1. The questions

You need the folder of their project: the one that the new-project guide created (it has `plan.json`: that is for you, not for them). If they did not give it, ask for it. Do not look for one on the computer or take one from an earlier conversation: a project deleted in Fabric can still have its folder. If they have no project yet, say that this guide works on one built at least until gold, and offer the new-project guide (`/fabric-starter:new-project`): the café example is enough to try both. If the project is not built until gold, the script says so: offer the same.

Run `look "<project folder>"`. If they already said at the beginning what happens to their data, it says so, and the proposals follow it: do not ask it again, and tell the story of the line that starts with "About" with their data. For each table it says the facts behind three questions. Ask them **one at a time**, with buttons if you can (AskUserQuestion), the proposal first, and skip what the facts already answer. The numbers below are for you: do not number the questions when you ask them, and do not say how many there are. Say only which one is the last. The table of the three ways goes before the first question, in the same message:

1. **What is new?** From files: each file that arrives is a batch. Ask if each file brings only what is new or changed, or everything again. From a table in Fabric or a connection: which column grows each time a row is added or changed (a *watermark*), such as the date of the last change. An id only grows with new rows: the changes would be lost. With no such column, everything is read each time. For an API, `look` says it: ask also if its address has a part that asks only for what is new, such as `updated_since` or `$filter`. Its documentation says it. Then `since_in_address`, below.
2. **Can a row change?** If it has a key, merge keeps its latest version. If rows never change, append is enough. If it changes and the version of before matters, `silver=history`: ask it for the tables joined to the main one whose values change, such as the category of a product or the city of a customer, and explain what changes in gold with an example of their data.
3. **Can rows be deleted in the source?** If each batch brings everything, the rows that are not there any more are deleted (`deletes=full`). If a column marks them (`deletes=flag` and `flag=<column>`), those rows are deleted. If not, deletes are not seen: say it.

If the project brings its tables with a copy or a Dataflow Gen2, they arrive whole each time (`new=all`), and silver finds what changed. With a Copy job this guide does not work: its page in Fabric has its own incremental copy. To bring only what is new, the project has to use a notebook: say it, and that it means making the project again.

Then gold: overwrite (recommended while it is small) or merge, if `look` says it is possible.

## 2. The plan

```
load.py draft "<project folder>" --gold overwrite|merge --set "<table>.<field>=<value>" "<another>"
```

The fields are `new` (files, watermark or all), `watermark`, `deletes` (none, full or flag), `flag`, `bronze` (append or overwrite), `silver` (merge, append, overwrite or history) and, for an API, `since_in_address`: the part of its address that asks for what is above the last value of the watermark, with `{since}` where that value goes, such as `"orders.since_in_address=updated_since={since}"` or `"orders.since_in_address=$filter=OrderDate gt {since}"` (`{since_date}`: only its date). The rows are filtered again when they arrive, so an API that sends a little more does no harm. Without `--set`, the proposal is used. `draft` only writes the part `incremental` of `plan.json`, on this computer. After any change by hand in that part, run `plan "<project folder>"`, and repeat until there is no FIX.

Show the plan **word for word as the script prints it**, the table and the lines below. Say that nothing has changed yet, and that with their yes the notebooks are rewritten and the first load, which is complete, runs. **End your message there.**

## 3. Apply

With their yes, `apply "<project folder>"`. It rewrites the notebooks (and the pipeline, if there is one) and makes the first load. If they changed a notebook by hand, it stops and says which: ask what to do. Give the numbers of each layer and the link of the notebooks.

## 4. A new load

- **A file arrives**: `arrive "<project folder>" --table <table> --file "<file>"`. It is uploaded, not loaded. Then `run "<project folder>"`. Its columns have to be the ones of the table: in another order they are put in order; with one missing or one more, it stops and says which. The same file as the last one is not uploaded again, also with another name. The same as an older one is uploaded, with a NOTE: ask, because its rows put back what newer files changed.
- **Any other source**: `run "<project folder>"`. If the project has a pipeline, it uses it: in Fabric, the button of the pipeline does the same, with `full` false.
- **Everything again, as the first time**: `run "<project folder>" --full`. For a source that has changed a lot, or when the numbers do not match. A table with history is made again from the batches of bronze if bronze still has all of them (append); if not, its history stays, and only the last batch of bronze is compared with it.

One load at a time: if another one of the same project is running, `run` stops and says so. If that other load was cut and is not running any more, the message says which file to delete; it also goes by itself after an hour. `run` prints, for each layer, what was there before, what arrived and what there is now, and if they match. Silver says how many rows were added, changed and deleted; with history, how many versions were opened and closed, and how many are valid now. Gold says how many days were added up again. With merge in the main table, **THE THREE WAYS** says what append, merge and overwrite would leave with that same data: show it, it is the clearest lesson. The totals are compared between silver, gold, the files worked out without Fabric and the report.

**A WARNING or a NO in "Match" stops the work.** Say what it means with their data and ask what to do.

## The example: the café gets a second day

With the example, offer the demo after apply:

1. `arrive "<project folder>" --example`: the file of the next day, with six new sales and one sale of the day before corrected (24 units, not 29).
2. `run "<project folder>"`: merge adds 6, changes 1, and leaves the rest. Show THE THREE WAYS: append counts the corrected sale twice, overwrite with only the new file loses the first day.
3. `run "<project folder>"` again: nothing new, nothing written. That is why it is safe to run it twice.

## When it is finished

`python "${CLAUDE_SKILL_DIR}/../new-project/scripts/build.py" status "<project folder>"` says if something that they asked for at the beginning is left, such as a schedule. Offer it, with the skill that it names.

`status "<project folder>"` says what each table does and the files that arrived. The other steps of the new-project guide still work: `model`, `report`, and `gold` after a change in the totals. Its `bronze` and `silver` are this guide now.

**Delete.** The same as always: `python "${CLAUDE_SKILL_DIR}/../new-project/scripts/remove.py" "<project folder>"` shows the list, and `--yes` only after they agree to it. Claude Code asks for permission here, on purpose.

## If something fails

The script prints STOPPED and the reason. Say it in plain words with the one thing to do. If the reason is not there, do not guess it: say that you do not know it, and give them the link. Do not look for another way around it, and do not delete or overwrite anything the project did not create.
