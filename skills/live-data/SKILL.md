---
name: live-data
description: Use it when data keeps arriving without stopping, or has to be seen a few seconds or minutes after it happens, in a project made with the new-project guide - sales, orders, sensors, clicks - and to understand streaming in Microsoft Fabric with Spark, Eventstream and Eventhouse (KQL) - regular copy or streaming, checkpoints, watermarks, windows, late events. "Datos en directo", "tiempo real", "streaming", "me llegan ventas cada pocos segundos", "live data". It asks a few questions, shows a plan they approve, adds a notebook or a KQL database with its own tables, and shows the numbers. Not for projects that were not made with new-project, and not for one new file each day, which is for new-data.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/live_data.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/live_data.py" *)
---

# Live data: events that keep arriving, guided

A project made with the new-project guide loads when somebody asks. This guide adds a second way in, for events that keep arriving: they enter once, they are added up in windows of a few minutes, and nothing stays on without them knowing it.

Everything goes through one script. Do not create, change or delete anything in Fabric in any other way, and do not offer it, not even when they ask: no `fab` and no other tool. What the project did not create is not yours to touch: an old project, the work of someone else, a whole workspace. If they want it gone, they delete it themselves in Fabric: say where.

```
python "${CLAUDE_SKILL_DIR}/scripts/live_data.py" <command> "<project folder>"
```

Run it exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. A command that needs more time ends by itself a little before, and says NOT FINISHED YET. Nothing is wrong and nothing is lost: say it in one line, and do what its NEXT says, which is almost always the same command again, as many times as it takes. It waits for the same work, does nothing twice, and needs no new yes. A command that was cut in the middle goes on in the same way. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Short sentences, everyday words. Translate what the script prints.
- The rows are theirs: never open or print the data files. Give the numbers the script prints; never invent or round one.
- Every line with ASK is a question for the person, not for you.

## 1. Regular copy or streaming?

You need the folder of their project: the one that the new-project guide created (it has `plan.json`: that is for you, not for them). If they did not say which one, ask for it: its name is enough. Do not look for one on the computer, do not take the current folder as the project, and do not take one from an earlier conversation. If they have no project yet, say that this guide works on one built at least until gold, and offer the new-project guide (`/fabric-starter:new-project`): the café example is enough to try both.

With the folder, start here, before any other question: **how soon do they need to see a new row?** Run `look "<project folder>"` first, with nothing else: it says if they already answered it at the beginning of the project. If they did, do not ask it again: go on with the row that fits.

| They need it | What fits | Why |
|---|---|---|
| Every day, or every few hours | The usual load, or the new-data guide (`/fabric-starter:new-data`) | The simplest and the cheapest. Do not go on with this guide: say it |
| Every few minutes, up to an hour | This guide, with `run` when it is time | It takes what has arrived since last time, and switches itself off |
| Live, while they look at it | This guide: an Eventhouse if something can send each event, or with the example; if not, files and `on` | The Eventhouse adds up by itself. With `on`, the notebook stays on for the minutes they say, and uses capacity also when nothing arrives |

Wanting it "live" is not the same as needing it: ask what they would do differently with the number of a minute ago. If nothing, the first row is right.

Fabric has three pieces for it, and this guide builds any of them. The first one is the proposal; go on with another one when what they say asks for it:

- **Spark Structured Streaming**, in a notebook: the same tables of the lakehouse, with code. It cleans the events and adds them up. Good when the project is already a lakehouse, and when a delay of some seconds is right.
- **Eventstream**: it takes events that are sent one by one, from an application or from many services (Event Hubs, Kafka, changes in databases), and leaves them in a table, without code. Here it is the way in, and Spark goes on from there.
- **Eventhouse, with KQL**: a database made for events, to ask about the last seconds among millions of rows. An Eventstream leaves the events there, and the database cleans them and adds them up by itself: no notebook, and nothing to turn on.

## 2. The questions

The live data has its own tables: the report of the project goes on showing the usual load. Say it before the plan. Run `look "<project folder>" --from "<file>"`, with a file that has some of the events as they will arrive (CSV, Excel, JSON or Parquet). With the example, `--from example`. Ask what it leaves open **one at a time**, with buttons if you can (AskUserQuestion), the proposal first:

1. **When did it happen?** The column with the date and the time of each event. Not the moment it arrives: a sale of 9:04 counts at 9:04, although it comes at 9:20.
2. **What never repeats?** The key. What sends events often sends one twice, and with a key it counts once.
3. **Windows of how many minutes, and how late can one arrive?** Proposal: windows of 5 and 10 minutes late. More waiting loses fewer late events, and keeps the windows open for longer.
4. **How do the events arrive?**

   | | Files (`files`, the proposal) | Eventstream and Spark (`eventstream`) | Eventstream and Eventhouse (`eventhouse`) |
   |---|---|---|---|
   | What sends them | Something that can leave a file in a folder | An application, a device or a service that sends each event when it happens | The same |
   | Good for | Learning, and a few looks each day | The tables of the lakehouse, with events from an application | Many questions about the last minutes, among millions of events |
   | They are in bronze | When the notebook looks | In some seconds, also with the notebook off | In some seconds |
   | They are clean and added up | When the notebook runs | When the notebook runs | At once: when they enter, and when somebody asks |
   | A late event | Not added up if its window is closed | The same | Always added up |
   | What it uses | Nothing while the notebook is off | Capacity while events come. Microsoft says that it charges nothing after two hours without them | The same, and the database, while events come or somebody asks. It stops by itself |
   | What can be lost | Nothing of the files that arrive whole: a broken line is set aside | What is not JSON, without a warning, and what waits for more than one day while it is paused | The same |
   | Language | Spark, in Python | Spark, in Python | KQL |

   It cannot be changed after apply. With no application that sends events, files is right: it is simpler, and learning is the same.
5. **Keep it as it came first, or clean it directly?** Recommended: as it came (bronze), and then clean. If the cleaning is wrong, it can be done again. Directly there is one step less, and the only copy as it came is the files.

## 3. The plan

```
live_data.py draft "<project folder>" --from "<file>" --window 5 --late 10 --by <column> --total "Sales=units * price"
```

Also `--key`, `--time`, `--every` (the seconds between one look and the next while it is on), `--raw yes|no`, `--via files|eventstream|eventhouse` and, for an Eventhouse, `--keep` and `--hot`: the days that the events are kept, and the days that they are close at hand. The totals use the columns of the events; `--by` can also use the columns of a table of the project that the events point to, such as the category of the product. The totals of the project with a condition, or with the time between two dates, cannot be used here yet: `draft` leaves them out and says it with a NOTE. Say it to the person. `draft` only writes the part `live` of `plan.json`, on this computer. After any change by hand in that part, run `plan "<project folder>"`, and repeat until there is no FIX.

Show the plan **word for word as the script prints it**, the table and the lines below. If the file of the example has invented rows, they should give another one: what enters stays. Say that nothing has changed yet, and that with their yes everything is made and it catches up for the first time. **End your message there.**

## 4. Apply, and what each word means

With their yes, `apply "<project folder>"`. It uploads the notebook, sends the file of the example as the first one that arrives, and catches up with it. With an Eventstream, it makes it first, and that takes some minutes more. With an Eventhouse there is no notebook: it makes the database, the Eventstream and the queries. Give the numbers and the link. Explain these words the first time, with their numbers:

| Word | What it is |
|---|---|
| Checkpoint | The note of how far each step has read. With it, turning it off and on loses nothing and repeats nothing. Deleting it makes everything be read again |
| Window | A stretch of time that is added up separately: from 9:00 to 9:05, from 9:05 to 9:10 |
| Watermark | The clock of the data: the newest event minus the minutes that a late one is waited for. A window that ended before it is closed |
| Late | An event that comes when its window is closed. It is in silver, and gold does not add it up |
| Micro-batch | What Spark does in each look: it takes what arrived since the one before, all together |

## 5. Data arrives

- **How the values are written**: the plan says it, for the times and the decimals. An application often writes them in its own way (2026-12-31T09:05:00, 1.5), and the file of the example in another. The best example is a file with some events of the application itself, before `apply`.
- **One more file**: `send "<project folder>" --file "<file>"`. It is uploaded, not loaded. What sends events for real can leave its files in the same folder, `Files/landing/live`: JSON, one event in each line, with the same names, and each file with a new name. It has to appear there whole: a file that is still going up when the notebook looks is read half empty, and its name is never read again. So it goes up with a name that begins with `_`, which nobody reads, and then it is renamed. `send` does that.
- **With an Eventstream**, `send` is the same command: it sends the events of the file one by one, and says when they enter in bronze. For that the script reads the key of the Eventstream each time, uses it and forgets it: the plan says so. The next part says how their application sends them.
- **Catch up**: `run`. It takes what has arrived, and switches itself off.
- **Stay on**: `on --minutes 10 --idle 5`. Say before it that it uses capacity while it is on, and ask for their yes with the minutes. It comes back as soon as it is on; `status` says how it goes, and `off` turns it off and gives the numbers. It switches itself off after those minutes, or sooner if nothing arrives in the minutes of `--idle`.
- **Again from the beginning**: `run --full`. It makes silver and gold again from everything that arrived. The late events can enter now, because everything is read at once: say it, the total of gold can grow.

## With an Eventstream

- **Their application**: it sends each event as JSON, with the same names as in the file of the example, and the values written as the plan says, in the protocol of Event Hubs, AMQP or Kafka. The address and the key are in Fabric: they open the Eventstream (the link that `status` gives), choose its source `app`, and look at its details (the panel *Detalles* with Fabric in Spanish). The key is a password: they copy it from there to their application, and never write it here. If they paste it in the chat, do not use it or repeat it, and say that whoever has it can send events.
- **Why everything enters as text**: a lakehouse takes the types of the first event that comes, and later loses the whole event, without a word, if one of its values does not fit. As text, all of them fit, and silver gives them their types and says which ones it could not read. A value that is a list or has more values inside enters empty.
- **Why the windows are added up in Spark**: an Eventstream can add up windows too, without code (Group by), but they go by the time when each event arrives. A sale of 9:03 that comes at 9:20 would count at 9:20.
- **Close it**: `pause`. What is sent waits, one day at most, and then it is lost. `resume` opens it where it was. `on` and `off` are for the notebook: they do not close the Eventstream.
- **Sent and entered**: `run` says how many of the events sent from here are in bronze. If one is missing, it was not JSON, or it is on its way. For what their application sends, only the application knows how many they were.

## With an Eventhouse

Everything of the Eventstream above is the same, but for the notebook: there is none, so `on` and `off` do not exist. `send`, `pause` and `resume` are the same commands, and `run` only asks for the numbers. Explain these words the first time, with their numbers:

| Word | What it is |
|---|---|
| Update policy | A query that the database runs by itself with each batch of events that enters: here it gives the types and leaves out what cannot be read |
| Materialized view | A query whose answer is always up to date. Here it keeps each event once, the first one that came |
| Function | A query with a name. Gold is one: nothing is saved, and it is added up each time. That is why a late event counts at once |
| External table | The table of the lakehouse that gives the category, seen from the database without copying it. Who asks needs permission to read it there too |
| Retention and cache | How many days the events are kept, and how many of them are close at hand, for quick queries. More days take more space |

- **To ask questions**: `status` gives the link of the queries, ready to run: the windows, the last events, what was set aside, windows that overlap, and a chart. They can change them and add more: the guide does not write that piece again.
- **Why the Eventstream reads the events first**: an Eventstream can also leave them in the database just as they come (direct ingestion). In our tests, one event that was not JSON took with it all the good ones of its same batch. Read first, it is lost alone.
- **`run --full`** makes silver again from bronze, with the way in closed for some minutes. It is only needed after changing the key or a type, and then `apply` does it.
- **It stops by itself** when no events come and nobody asks. A report or a page left open that asks every few seconds keeps it awake, and that uses capacity.

**Never end the conversation, or go on to something else, with it on** without saying it: until when it stays on, and how to turn it off. The same with an Eventstream that is open: it stays open until `pause`.

**A WARNING or a NO in "Match" stops the work.** Say what it means with their data and ask what to do. A late event is not a mistake: the script says how many, and in which windows.

## The example: the café, sale by sale

With the example, offer the demo after apply, which brings the first eight sales, from 9:00 to 9:12:

1. `send --example` and `run`. A sale of 9:04 comes late, and one that had already come. The late one enters, because its window was still open: the clock of the data was at 9:02. The repeated one does not.
2. `send --example` and `run`. A sale of 9:03 comes when the clock is at 9:06: its window, from 9:00 to 9:05, is closed. It stays in silver, and gold does not add it up. One more has no time, and it is set aside.
3. If they want to see it on: `on --minutes 5 --idle 2`, and `off`.

With an Eventhouse, the sale of 9:03 is added up too: there are no closed windows. It is a good moment to compare the two ways.

One `run` after each `send`: if the two files are read together, the late sale enters too, because Spark looks at the clock before each batch, not inside it.

## On all day

This guide turns it on for one hour at most, on purpose. To have it always on, Microsoft recommends a Spark job definition with retries instead of a notebook, because a session ends sooner or later, and somebody has to watch it and pay for it. To catch up every some minutes, a schedule in the notebook itself is enough: the table-care guide makes it (`/fabric-starter:table-care`), from every ten minutes, or the button Schedule in Fabric (*Programación* in Spanish). With `minutes` 0, each run catches up and switches itself off. Two at once would break the checkpoints: leave more time between runs than one takes.

## When it is finished

`status "<project folder>"` says whether it is on, whether the Eventstream is open, the numbers of the last time, and what they asked for at the beginning. If something is not done yet, such as a schedule, say what it is for and, with their yes, go on with the skill that it names, in this same conversation. With an Eventhouse, `run` gives the numbers of now. The live tables are in the same lakehouse, or in the KQL database, to look at them or to use them in a report. The report of the project stays as it was.

**Delete.** The same as always: `python "${CLAUDE_SKILL_DIR}/../new-project/scripts/remove.py" "<project folder>"` shows the list, and `--yes` only after they agree to it. If it is on, it turns it off first. It deletes the whole project. This command is not one of the allowed ones, on purpose. In automatic mode Claude Code may not ask for permission: their yes to the list is what counts.

## If something fails

The script prints STOPPED and the reason. Say it in plain words with the one thing to do. What was read is in the checkpoints, so `run` goes on from there. If the reason is not there, do not guess it: say that you do not know it, and give them the link.

If a change was left in the middle, `status` says it, and which command goes on with it. With an Eventhouse, a change of a type or of the key, or `run --full`, closes the way in of the events while it works: what is sent waits, one day at most, and then it is lost. If that command could not open it again, its last line says so, and `status` too: do what it says now, and never leave it for another day.

Do not delete a checkpoint to fix it, do not look for another way around it, and do not delete or overwrite anything the project did not create.
