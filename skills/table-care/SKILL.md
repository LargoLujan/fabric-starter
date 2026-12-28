---
name: table-care
description: Use it to look after the tables of a project made with the new-project guide in Microsoft Fabric, once it loads every day - many small files, OPTIMIZE, VACUUM, V-Order, how far back a table can go - to have Fabric run its load by itself with a schedule, and to see what failed and why. "Optimiza las tablas", "mantenimiento", "vacuum", "va lento", "que se cargue solo cada noche", "ha fallado la carga", "table maintenance", "schedule it", "why did it fail". It looks at the tables, shows a plan they approve, adds one notebook, and shows the numbers before and after. Not for projects that were not made with new-project.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/table_care.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/table_care.py" *)
---

# Table care: after it is built, guided

A table in Fabric is a folder of files, and each load leaves more of them. Nothing breaks, but over the months it gets slower to read and takes up more space. This guide looks at the tables, joins and deletes what is needed, has Fabric do it by itself if they want, and says what failed.

Everything goes through one script. Do not create, change or delete anything in Fabric in any other way, and do not offer it, not even when they ask: no `fab` and no other tool. What the project did not create is not yours to touch.

```
python "${CLAUDE_SKILL_DIR}/scripts/table_care.py" <command> "<project folder>"
```

Run it exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. A command that needs more time ends by itself a little before, and says NOT FINISHED YET. Nothing is wrong and nothing is lost: say it in one line, and do what its NEXT says, which is almost always the same command again, as many times as it takes. It waits for the same work, does nothing twice, and needs no new yes. A command that was cut in the middle goes on in the same way. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Short sentences, everyday words. Translate what the script prints.
- The rows are theirs: never open or print the data files. Give the numbers the script prints; never invent or round one, and never promise how much faster it will be.
- Every line with ASK is a question for the person, not for you.

What they ask for says where to start: "it is slow" or "maintenance", in 1. "Run it every night", in 4. "It failed", in 5.

## 1. Look

You need the folder of their project: the one that the new-project guide created (it has `plan.json`: that is for you, not for them). If they did not say which one, ask for it: its name is enough. Do not look for one on the computer, do not take the current folder as the project, and do not take one from an earlier conversation. If they have no project yet, say that this guide works on one built at least until gold, and offer the new-project guide (`/fabric-starter:new-project`): the café example is enough to try both.

`look "<project folder>"`. For each table: how many files it has, how many are small, how much space the files of older versions take, and when it was last looked after. **If no table has eight small files or more, and little space is not used, say it: it does not need care yet.** They can come back in some weeks, or go on to learn.

The words, the first time:

| | What it does | The risk |
|---|---|---|
| **OPTIMIZE** | Joins many small files into a few big ones. No row changes | It takes capacity while it works: that is why it is not done after each load |
| **VACUUM** | Deletes the files that no recent version uses | No way back: the earlier versions cannot be read any more |
| **V-Order** | Writes the files in the order that Power BI reads best | Writing takes longer. It pays off in what Power BI reads: gold |
| **Auto compaction** | The table joins its own small files, when a write leaves it with 50 or more | That write takes longer. For tables that are written all the time |

The loads of the new-data guide already put their rows together before writing them, so each one leaves few files (in the documentation of Microsoft, *optimize write*). Each layer has its own: bronze is only written, so it wants nothing extra. Silver and gold of the live data are written every few seconds: auto compaction. Gold is what the report reads: V-Order. Parts by date (partitions) are for tables of a terabyte or more: in a small one they make it slower. For a big one that is always filtered by the same columns, Microsoft recommends liquid clustering. This guide does neither: say it if they ask.

## 2. The plan

```
table_care.py draft "<project folder>" [--keep DAYS] [--all]
```

`--keep` is how many days back a table can go, 7 or more: with less, a file that something is still reading could be deleted. `--all` also joins tables with two or more small files: only to see it working in a small project.

`draft` only writes the part `care` of `plan.json`, on this computer. After any change by hand in that part, run `plan "<project folder>"`, and repeat until there is no FIX.

Show the plan **word for word as the script prints it**, the table and the lines below. Say that nothing has changed yet, and that with their yes a notebook is added and runs once. **End your message there.**

## 3. Apply

With their yes, `apply "<project folder>"`. It prints each table as it is now, and what changed: files joined, V-Order, old files deleted, and that the rows are the same. `run "<project folder>"` does it again. A table where something was writing at the same time is left for the next time: that is not a failure.

"V-Order comes with its next load" is right for a table of a single file: `OPTIMIZE` does not write it again. "No old file to delete yet" is right in a new project: they go when they are older than the days of the plan.

## 4. That Fabric runs it by itself

```
table_care.py schedule "<project folder>" --what care|load|live --every day|week|hours|minutes [--at HH:MM, always except with minutes] [--on Sunday] [--hours N] [--minutes N] [--until YYYY-MM-DD] [--zone NAME]
table_care.py unschedule "<project folder>" --what care|load|live
```

- **care**: this notebook. One day a week, at night, is enough for most.
- **load**: the pipeline of the project. As often as the source changes, and not more: each run uses capacity.
- **live**: the notebook of the live data. Each run catches up and switches itself off. `--every minutes` is only for this one, from 10 minutes. Leave more time between runs than one takes: two at once would break its checkpoints. `runs` says how long one takes. The first run is that many minutes from now: `--at` is not needed.

Ask what, how often and at what time, one question at a time, with a proposal. Say the three things that nobody expects, before running it:

1. It runs with **their** sign-in. If they leave, or change their password, it can stop working.
2. It has an **end date**: one year, if they do not say another.
3. If it fails, **nobody is told** until they set it up. The script gives the link: button Schedule, and there, in the failure notifications, who gets the email. With Fabric in Spanish they are called *Programación* and *Notificaciones de error*, and a pipeline is a *canalización*: use those names only to help them find the button. Only the person can do that step. And after many failures in a row, Fabric turns the schedule off.

If there is a schedule already that this guide did not make, it stops: two would run it twice.

## 5. What failed

`runs "<project folder>" [--days N]`. For each piece of the project: how many times it ran, how many failed, whether it is failing **now** or it has worked since then, the reason that Fabric gives, how long it takes, and its schedules. Start with what is failing now. Say the reason in plain words with the one thing to do, and who can do it:

- **A sign-in or a permission** has ended: they open the connection in Fabric and sign in again. Never ask for a password.
- **The source has changed**, such as a column with another name: the plan of the project has to change. That is the new-project or the new-data guide.
- **The capacity is full or paused**: whoever manages it knows. Trying again later is right.
- **A notebook and its pipeline** fail together, and one of the two can say very little: the notebook, for example, only that Spark was cancelled. The reason is in the line of the other one.

If the reason is not there, do not guess it: say that you do not know it, and give them the link.

## Where the tables are not in a lakehouse

With gold in a warehouse or in a SQL database, and with live data in an Eventhouse, Fabric joins the files by itself. The guide says it in the plan and does not touch them. In an Eventhouse, what to decide is how many days the events are kept, and that is in the live-data guide.

## When it is finished

**Delete.** The notebook and its schedule go with the project: `python "${CLAUDE_SKILL_DIR}/../new-project/scripts/remove.py" "<project folder>"` shows the list, and `--yes` only after they agree to it. This command is not one of the allowed ones, on purpose. In automatic mode Claude Code may not ask for permission: their yes to the list is what counts. To stop only the schedule, `unschedule`.
