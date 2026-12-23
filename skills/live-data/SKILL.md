---
name: live-data
description: Use it when data keeps arriving without stopping, or has to be seen a few seconds or minutes after it happens, in a project made with the new-project guide - sales, orders, sensors, clicks - and to understand streaming in Microsoft Fabric with Spark - regular copy or streaming, checkpoints, watermarks, windows, late events. "Datos en directo", "tiempo real", "streaming", "me llegan ventas cada pocos segundos", "live data". It asks a few questions, shows a plan they approve, adds one notebook with its own tables, turns it on and off, and shows the numbers. Not for projects that were not made with new-project, and not for one new file each day, which is for new-data.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/live_data.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/live_data.py" *)
---

# Live data: events that keep arriving, guided

A project made with the new-project guide loads when somebody asks. This guide adds a second way in, for events that keep arriving: they enter once, they are added up in windows of a few minutes, and nothing stays on without them knowing it.

Everything goes through one script. Do not create, change or delete anything in Fabric in any other way, and do not offer it, not even when they ask: no `fab` and no other tool. What the project did not create is not yours to touch: an old project, the work of someone else, a whole workspace. If they want it gone, they delete it themselves in Fabric: say where.

```
python "${CLAUDE_SKILL_DIR}/scripts/live_data.py" <command> "<project folder>"
```

Run it exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Short sentences, everyday words. Translate what the script prints.
- The rows are theirs: never open or print the data files. Give the numbers the script prints; never invent or round one.
- Every line with ASK is a question for the person, not for you.

## 1. Regular copy or streaming?

Start here, before any other question: **how soon do they need to see a new row?**

| They need it | What fits | Why |
|---|---|---|
| Every day, or every few hours | The load of always, or the new-data guide (`/fabric-starter:new-data`) | The simplest and the cheapest. Do not go on with this guide: say it |
| Every few minutes, up to an hour | This guide, with `run` when it is time | It takes what arrived since the last time, and goes off |
| In seconds, while they look at it | This guide, with `on` | It stays on for the minutes they say. While it is on, it uses capacity, also when nothing arrives |

Wanting it "live" is not the same as needing it: ask what they would do differently with the number of a minute ago. If nothing, the first row is right.

Fabric has three ways of doing it. This guide builds the first one; say it if one of the others fits better:

- **Spark Structured Streaming**, in a notebook: the same tables of the lakehouse, with code. Good when the project is already a lakehouse, and when a delay of some seconds is right.
- **Eventstream**: it takes events from many places (Event Hubs, Kafka, databases) and sends them on, with a drawing and without code.
- **Eventhouse, with KQL**: a database made for events, to ask about the last seconds among millions of rows.

## 2. The questions

Run `look "<project folder>" --from "<file>"`, with a file that has some of the events as they will arrive (CSV, Excel, JSON or Parquet). With the example, `--from example`. Ask what it leaves open **one at a time**, with buttons if you can (AskUserQuestion), the proposal first:

1. **When did it happen?** The column with the date and the time of each event. Not the moment it arrives: a sale of 9:04 counts at 9:04, although it comes at 9:20.
2. **What never repeats?** The key. What sends events often sends one twice, and with a key it counts once.
3. **Windows of how many minutes, and how late can one arrive?** Proposal: windows of 5 and 10 minutes late. More waiting loses fewer late events, and keeps the windows open for longer.
4. **Keep it as it came first, or clean it directly?** Recommended: as it came (bronze), and then clean. If the cleaning is wrong, it can be done again. Directly there is one step less, and the only copy as it came is the files.

## 3. The plan

```
live_data.py draft "<project folder>" --from "<file>" --window 5 --late 10 --by <column> --total "Sales=units * price"
```

Also `--key`, `--time`, `--every` (the seconds between one look and the next while it is on) and `--raw yes|no`. The totals use the columns of the events; `--by` can also use the columns of a table of the project that the events point to, such as the category of the product. `draft` only writes the part `live` of `plan.json`, on this computer. After any change by hand in that part, run `plan "<project folder>"`, and repeat until there is no FIX.

Show the plan **word for word as the script prints it**, the table and the lines below. If the file of the example has invented rows, they should give another one: what enters stays. Say that nothing has changed yet, and that with their yes the notebook goes up and catches up for the first time. **End your message there.**

## 4. Apply, and what each word means

With their yes, `apply "<project folder>"`. It uploads the notebook, sends the file of the example as the first one that arrives, and catches up with it. Give the numbers and the link. Explain these words the first time, with their numbers:

| Word | What it is |
|---|---|
| Checkpoint | The note of how far each step has read. With it, turning it off and on loses nothing and repeats nothing. Deleting it makes everything be read again |
| Window | A stretch of time that is added up on its own: from 9:00 to 9:05, from 9:05 to 9:10 |
| Watermark | The clock of the data: the newest event minus the minutes that a late one is waited for. A window that ended before it is closed |
| Late | An event that comes when its window is closed. It is in silver, and gold does not add it up |
| Micro-batch | What Spark does in each look: it takes what arrived since the one before, all together |

## 5. Data arrives

- **One more file**: `send "<project folder>" --file "<file>"`. It is uploaded, not loaded. What sends events for real can leave its files in the same folder, `Files/landing/live`: JSON, one event in each line, with the same names, each file whole and with a new name. A file changed under the same name is not read again.
- **Catch up**: `run`. It takes what arrived, and goes off.
- **Stay on**: `on --minutes 10 --idle 5`. Say before it that it uses capacity while it is on, and ask for their yes with the minutes. It comes back as soon as it is on; `status` says how it goes, and `off` turns it off and gives the numbers. It goes off by itself after the minutes, or before if nothing arrives in the minutes of `--idle`.
- **Again from the beginning**: `run --full`. It makes silver and gold again from everything that arrived. The late events can enter now, because everything is read at once: say it, the total of gold can grow.

**Never end the conversation, or go on to something else, with it on** without saying it: until when it stays on, and how to turn it off.

**A WARNING or a NO in "Match" stops the work.** Say what it means with their data and ask what to do. A late event is not a mistake: the script says how many, and in which windows.

## The example: the café, sale by sale

With the example, offer the demo after apply, which brings the first eight sales, from 9:00 to 9:12:

1. `send --example` and `run`. A sale of 9:04 comes late, and one that had already come. The late one enters, because its window was still open: the clock of the data was at 9:02. The repeated one does not.
2. `send --example` and `run`. A sale of 9:03 comes when the clock is at 9:06: its window, from 9:00 to 9:05, is closed. It stays in silver, and gold does not add it up. One more has no time, and it is set aside.
3. If they want to see it on: `on --minutes 5 --idle 2`, and `off`.

One `run` after each `send`: if the two files are read together, the late sale enters too, because Spark looks at the clock before each batch, not inside it.

## On all day

This guide turns it on for one hour at most, on purpose. To have it always on, Microsoft recommends a Spark job definition with retries instead of a notebook, because a session ends sooner or later, and somebody has to watch it and pay for it. To catch up every some minutes, a schedule in the notebook itself is enough, in Fabric: its button Schedule. With `minutes` 0, each run catches up and goes off. Two at once would break the checkpoints: leave more time between runs than one takes.

## When it is finished

`status "<project folder>"` says whether it is on, and the numbers of the last time. The live tables are in the same lakehouse, to look at them or to use them in a report. The report of the project stays as it was.

**Delete.** The same as always: `python "${CLAUDE_SKILL_DIR}/../new-project/scripts/remove.py" "<project folder>"` shows the list, and `--yes` only after they agree to it. If it is on, it turns it off first. It deletes the whole project. Claude Code asks for permission here, on purpose.

## If something fails

The script prints STOPPED and the reason. Say it in plain words with the one thing to do. What was read is in the checkpoints, so `run` goes on from there. If the reason is not there, do not guess it: say that you do not know it, and give them the link. Do not delete a checkpoint to fix it, do not look for another way around it, and do not delete or overwrite anything the project did not create.
