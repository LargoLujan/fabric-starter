# Fabric starter

[Español](README.es.md) · [![Tests](https://github.com/LargoLujan/fabric-starter/actions/workflows/tests.yml/badge.svg)](https://github.com/LargoLujan/fabric-starter/actions/workflows/tests.yml)

Build a small data project in Microsoft Fabric with Claude Code, from scratch. You say what you need in everyday words. Claude proposes the technology and tells you why, shows you a map of the whole project, and builds it one step at a time. You say yes to each step and check it.

It works with your own data. If you do not have any, it comes with the made-up sales of a small café.

**Start here: [the web page](https://manuellujanvilchez.onrender.com/fabric-starter/).** It goes from beginning to end, in seventeen stages, and each step says where you are, what to do, what Claude answers and what to check:

1. **Get everything ready.** You select what you already have, it gives you the commands for what you are missing, and it writes the one that opens your project.
2. **Your first project**, with the sales of the café.
3. **With your own data**: files, a database, SharePoint or an API.
4. **Loads that run by themselves**: only what is new, with a schedule, and an email if it fails.
5. **Live data**: the sales as they arrive.
6. **Who sees what**: one report, and each person sees their part.
7. **Order and trust**: which report is the right one, where it comes from and who to ask.
8. **Your versions, with Git**: see what has changed, and go back to what worked.
9. **From tests to production**: change the report without anyone finding it half done.
10. **A report in your style**: what it tells, with one of ten approaches, and how it looks, with one of twelve styles, the colors of your brand or the ones of your logo.
11. **A model that answers more**: the previous month, the total of the year and what part each thing is, in a report with several pages.
12. **A report to print**: a sheet with your totals that comes out the same each time, as a PDF or on paper.
13. **One rule for everybody**: a list says what each person sees, and changing the list is all that you do.
14. **Ask your data yourself**: the same question in SQL, in KQL and in DAX, and how to save it with a name.
15. **Share your report**: an app with an audience for each group, an email that arrives by itself, and another person who makes their report with your model.
16. **When your model grows**: where the data is when the report asks, how to measure what takes long, the cheap remedies and what cannot be undone.
17. **Data from somewhere else, without a copy**: a shortcut to another lakehouse, who can read what is behind it, and a rule that writes to you when something happens.

The same guide is [here on GitHub](guide/en.md).

Already working with Fabric? The next step is [Claude Code for Microsoft Fabric](https://github.com/LargoLujan/claude-code-for-fabric): Claude in your everyday work with Fabric, with production protected against accidents.

<img src="images/flow-en.svg" width="860" alt="Claude asks a few questions and shows a plan. Then it builds bronze, silver, gold, the semantic model, the report and the pipeline, one step at a time: you say yes to each one, and each one shows its check.">

## What it asks

First, the language: English or Spanish. Then, what you have and what you need:

1. **Where is the data?** A file (CSV, Excel, JSON or Parquet, or several that are the same table, such as one for each month), a web address, a table that is already in Fabric or anything behind a connection: a database, SharePoint, an API... Or the example, to see it work with almost no questions.
2. **What do you need?** Four questions in everyday words: how long you can wait to see new data, what happens to your data over time, who will use the result and whether you want to see the code. Claude proposes the technology, and tells you why that one and how it works.
3. **The map.** The whole project before anything is created. You can change an answer and see how it changes. The web page shows it too, in [step 5 of stage 1](https://manuellujanvilchez.onrender.com/fabric-starter/#step-5).
4. **What do you want to know, where do we build it and what is it called?** You see every name before anything exists, and you can change them.

Claude does not ask again what you have already answered. If you come from the web page, its command brings your answers, and Claude asks only what is left. And when it is time for live data, or for loading only what is new, Claude carries on from there.

For a table in Fabric, names, ids or the address of its page in the browser all work. If the table is in another schema, it tells you where.

With several tables, it joins each one to the main one or to one already joined (sales → products → categories), even when the columns have different names. If two of them have a column with the same name, such as name, it tells you, and each one can have the name of its table: product_name and category_name.

<img src="images/conversation-en.svg" width="520" alt="A conversation: Claude asks where the data is, shows the plan with every name, builds bronze, shows that 371 rows came in and 371 arrived, and waits for a yes before silver.">

## Connections, step by step

A connection is the address of a source together with its sign-in, and Fabric keeps both. This is where many people get stuck at the beginning, so Claude goes through it with you:

<img src="images/connection-en.svg" width="860" alt="Connections step by step: Claude looks for yours, asks Fabric what the type needs, creates it if it has no password or gives you the steps if it does, and you choose the tables.">

1. It looks for the ones you already have.
2. If there is none, it asks Fabric what that type needs (there are more than 300), and explains each field.
3. If the source needs no sign-in, it creates the connection. If it does, it gives you the steps and you write the password in Fabric, never in the chat.
4. It shows you the tables behind it, and you choose.

No source to practice with? There is a public one, without a password, and Claude knows its address.

It opens these by itself: SQL Server, Azure SQL and SQL database in Fabric, PostgreSQL, MySQL, Oracle, OData, web (CSV, Excel, JSON), SharePoint (files and lists), Azure Blob and Data Lake, lakehouse and warehouse. For the others, Claude writes the query and shows it to you. What I have tried from beginning to end is SQL Server and SQL database in Fabric (with my own account, and with a user and a password through a gateway), OData, the web (a CSV, and an API that returns JSON) and a SharePoint list. And, without a connection, CSV, Excel, JSON and Parquet files, a CSV on a website and tables in Fabric. The others use the same path, but I have not had one to try: if one fails, [open an issue](https://github.com/LargoLujan/fabric-starter/issues).

An API that returns JSON is read with all its pages. If the answer has the address of the next page, it follows it by itself. If not, Claude writes in the address the part that changes from page to page: `page={1+1}`, `offset={0+100}` or `cursor={next}`. All their pages are read, for example, in these public APIs: Northwind (OData), Rick and Morty, PokeAPI, JSONPlaceholder, GitLab and Bluesky. If a page comes again, or there are more than 1000, it stops and saves nothing. Always check how many rows come in: with only the first page, data is missing and there is no error.

## What you get

| Step | What it is |
|---|---|
| Bronze | The data as it came |
| Silver | The same data, clean: no repeated rows, and each column with its type |
| Gold | One small table with the answer, in the place you chose |
| Semantic model | Names for the totals, for Power BI |
| Report | One page with the totals and their charts |
| Pipeline | All of it again with one button |

Each step shows its own check: how many rows came in, how many went out and why, and whether the totals are the same from one layer to the next. With files, they are also compared with the ones worked out on your computer, without Fabric.

## Before you start

- A computer with Windows.
- A workspace in Fabric with capacity. The free trial works.
- To share the report with other people, and for the sheet that you print, a Power BI license: a paid one, such as Power BI Pro, or its free trial.
- A paid Claude plan, or a Claude Console account. The free plan does not include Claude Code.
- [Visual Studio Code](https://code.visualstudio.com/), which is free, with [the Claude Code extension](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code), by Anthropic. The chat is there.
- The program [Claude Code](https://code.claude.com/docs), which installs this guide, and Git, which it uses to download it.
- Python, from 3.10 to 3.14, and the Fabric CLI: `pip install ms-fabric-cli`, and then `fab auth login`.

Missing something? [Step 2 of the web page](https://manuellujanvilchez.onrender.com/fabric-starter/#step-2) gives you the commands to install it.

## Install it

In the VS Code terminal (menu **Terminal → New Terminal**):

```
claude plugin marketplace add LargoLujan/fabric-starter
claude plugin install fabric-starter@fabric-starter
```

Open a folder for your projects (**File → Open Folder**), click **Claude Code** at the bottom right, and paste in the chat:

```
/fabric-starter:new-project
```

That is the sure way. You can also just say "guide me to build something in Fabric", but the smallest models do not always notice it. If it asks for permission to run the guide's script, allow it for the whole session.

## Loading only what is new

When the project is built, a second command takes care of the data that arrives later: it changes the project so that each load brings only what is new (an incremental load): a new file, the rows added or changed, the rows deleted in the source. Paste it in the chat with Claude:

```
/fabric-starter:new-data
```

It asks three questions for each table (what is new, whether a row can change, whether rows can be deleted), shows a plan, rewrites the notebooks and the pipeline, and does the first load, which brings everything. From then on, each load shows what each layer had, what arrived and what there is now, and the same data written in the three ways:

| | Overwrite | Append | Merge (upsert) |
|---|---|---|---|
| What it does | Writes it all again | Adds the new rows at the end | Adds the new rows, changes the ones that changed, and can delete the ones that are gone |
| Where | Gold, while it is small | Bronze: the history of what arrived | Silver: one row for each key, in its latest version |

With an API, its address can also ask only for what is new, such as `updated_since=...`, so that nothing else travels.

A table whose rows change can also keep its history (SCD type 2): a change closes the version that was valid and opens a new one, with its dates, and nothing is deleted. Gold then puts each row with the version that was valid on its day: if a product changes category today, earlier sales keep the category they had.

With the example, the café gets a second day: six new sales and a correction to one from the day before. Merge leaves the right total; append counts the corrected sale twice; overwrite with only the new file loses the first day. A second run finds nothing new and writes nothing. Gold can be in the lakehouse, a warehouse or a SQL database: in the last two, the days that changed go through a `MERGE` in T-SQL.

## Data that keeps arriving

Some data does not come once a day: sales, orders, sensors. A third command adds a second way in for it, with Spark Structured Streaming, without changing the usual load. It goes in the chat too:

```
/fabric-starter:live-data
```

It starts with the question that decides everything: how long can you wait to see new data? (if you answered it at the beginning, it does not ask again). If once a day is enough, it says so, and you do not need it. If not, it asks when each event happened, what never repeats, and how late one can arrive. Then it adds a notebook with its own tables, which works in two ways:

| | Catch up (`run`) | Stay on (`on`) |
|---|---|---|
| What it does | Takes what has arrived since last time, and switches itself off | Looks for new files every few seconds |
| When it switches off | When it ends | After the number of minutes you choose, or sooner if nothing arrives |
| Good for | Every few minutes, or every hour | Looking at it while it happens. It uses capacity all that time |

With the example, the café sends its sales little by little. One comes late and still counts, one comes when its five minutes are already closed, one comes twice and one without its time. Each run says what went in, what did not and why, and checks it against the files, without Fabric. Along the way, you see what a checkpoint, a window and a watermark are, with your own numbers.

<img src="images/live-en.svg" width="860" alt="Three ways. One: files in a folder, a Spark notebook and the tables of the lakehouse. Two: an application, an Eventstream that leaves the events in bronze, and the Spark notebook. Three: an application, an Eventstream and an Eventhouse, which cleans and adds up by itself.">

The events can arrive in three ways. As files that something leaves in a folder, which is the simplest. Or through an **Eventstream**, when an application, a device or another service sends them one by one: it leaves them in bronze within seconds, without code, and Spark carries on from there. While events come in, it uses capacity. `pause` closes it, and what is sent waits, one day at most; if things are still being sent, it uses capacity too. Or through that Eventstream to an **Eventhouse**, a KQL database: it cleans each event as it comes in, keeps it once and adds up the windows each time someone asks, so there is no notebook to turn on, and a late event always counts. It is for asking many questions about the last few minutes, with millions of events.

## After it is built

Each load leaves more files in the tables. Over the months they get slower to read and take up more space. A fourth command looks after them, and it goes in the chat like the others:

```
/fabric-starter:table-care
```

It looks at each table and says how many files it has, how many are small and how much space the old ones take. If nothing is needed yet, it says so. If it is, it shows you a plan and adds a notebook that joins the small files (`OPTIMIZE`), gives gold the order that Power BI reads best (V-Order) and deletes what no recent version uses (`VACUUM`), with the numbers before and after. The rows do not change.

It can also have Fabric run this, the pipeline or the live data by itself, at the time you say, and tell you what has failed in the project, since when and why.

## Looking after it: permissions, versions and production

Once it works, and other people look at it, there are three more commands. Each one looks first, and changes nothing in Fabric until you ask for it. **They have been tested in Fabric,** except for what the guide says at the start of each stage.

**Who sees what.** One report, and each person sees their part. Paste it in the chat, like the others:

```
/fabric-starter:data-rules
```

Claude puts the roles inside the model, and asks it what each one sees. You share it yourself, in Fabric: it gives you the steps, in order and with their links. It also gives a description to each piece and to each total.

**Your versions.** The code of each piece, saved with Git on your computer. In the chat too:

```
/fabric-starter:save-versions
```

It shows you the line that has changed, and goes back to the version that worked. The data does not go in Git: after going back, the load runs again. If you want, it uploads a copy to a private repository on GitHub.

**From tests to production.** The same project in another workspace, for the people who use it. And in the chat too:

```
/fabric-starter:to-production
```

The first time, it builds Production. After that, it takes each change there, once you have looked at it. It compares the totals, and checks that no piece in Production reads the data of Tests.

## Making it better: your style, a model that answers more, a sheet to print, one rule for everybody, your own questions, an app to share it, what to do when your model grows and data from somewhere else without a copy

**This is new, and it has not been tried in Fabric yet.** What Claude does works on my computer, with a program that imitates Fabric. What you do with buttons comes from the pages of Microsoft, and what is missing is to click them. If something does not come out, [open an issue](https://github.com/LargoLujan/fabric-starter/issues).

**A report in your style.** It looks at your data, and tells you which numbers are worth it. There are ten approaches: in-store sales, online sales, marketing, finance, people, safety at work, students, operations, customer support and inventory. Each one brings its charts. Then you choose how it looks: twelve styles, the colors of your brand or the ones of your logo. Paste it in the chat, like the others:

```
/fabric-starter:report-style
```

Your data does not change. Is a number missing? It tells you which data it needs. And it measures that the text is easy to read and that the colors can be told apart, with color blindness too.

<img src="images/approaches-en.svg" width="720" alt="Four of the ten pages, in small: Workplace safety, Online sales, Finance and Students. Each one has other charts, in another order.">

**A model that answers more.** Do you sell more than last month? What part of it is coffee? It builds a second model, in a star, and a report with several pages that answers it. The usual one stays as it is. Paste it in the chat:

```
/fabric-starter:better-model
```

Its totals are compared with the ones of your usual model, and each new total is checked apart.

**A report to print.** Your totals on a sheet, with the dates that you ask for, and a PDF that is the same each time. In Fabric it is called a paginated report. Paste it in the chat:

```
/fabric-starter:print-report
```

It checks that the sheet adds up to the same as your model. And it gives you the link of a PDF, ready to use: “the one of November, only the drinks”.

**One rule for everybody.** With many people, nobody can look after a role for each group. Here there is only one role, and a list in an Excel says what each person sees. It is not a new command: you ask `/fabric-starter:data-rules` for it. The emails are not in the chat, or in your project. And you can ask it if your report is really closed.

**Ask your data yourself.** One day they ask you something that the report does not say. Here you write the question yourself, in the three languages of Fabric: SQL for the tables, KQL for what arrives live and DAX for the model. It is the same one in the three, with the number that has to come out. There is no new command. Claude writes it for you if you want, and explains each line before you run it.

**Share your report.** You put the report and the sheet in an app: only one link, and an audience for each group. There is no command here, because these are buttons of Fabric and you click them. The guide tells you which ones, which license each case takes and what each person sees. Also how to have the report arrive by email, what each file of your project is, and how to let another person make their report with your model.

**When your model grows.** The café is fast with 370 sales. The guide tells you what to look at when there are millions: where the data is, what the refresh button really does, how much fits in your capacity and how to measure which chart takes long. There is no command here, and with the café you only look. Then come five cheap remedies, the same sum written in two ways, and three things for large models: reloading only the new days, the large format and putting together tables from two places.

**Data from somewhere else, without a copy.** You make a lakehouse that reads the list of products of another one, without copying it, and you check it from SQL and from a notebook. There is no command here, because these are buttons of Fabric and you click them. The guide tells you when it is better to copy and when it is not, what happens if somebody deletes the original, who can read what is behind it and what it costs to mirror a whole database. Also how to set a rule that writes to you when a load ends.

## Good to know

- Your project is not built until you say yes to the plan.
- The script does not change or delete any piece it did not create, and the guide asks the same of Claude.
- To delete the project, ask Claude. The guide tells it to show you the list first, and to wait for your yes. Each piece is deleted whole, with everything inside it, including anything that you put there. Production is deleted separately, and first.
- In a lakehouse, a warehouse or a database that you already had, it only adds its table. If there is already one with that name, it stops.
- The script does not ask for passwords, and the guide tells Claude not to ask for them. It does not create gateways, and it only makes a schedule if you ask for it. For a server inside your company, someone must have installed a gateway.
- To look behind a connection, before the plan, it creates a notebook in your workspace, runs it and deletes it. It uses a part of Fabric that is still in preview, and each query has about four minutes.
- It is for learning and for small projects: up to 100 MB for each table that comes from files. Each run loads everything again, until you use `/fabric-starter:new-data`.
- The pipeline button reads the files that are already uploaded. If you have a new one, ask Claude to upload it first.
- Loading only what is new needs a column that grows when a row changes, such as the date of its last change, in a table in Fabric or behind a connection. Without one, everything is read each time, and merge still writes only what changed.
- Claude sees the names of your columns, their types, the counts and the totals. If something fails, the message of the error too. When you split the report, the values of the columns that you can split it by, and how many people get into your workspace, but not who. The script does not print your rows, and the guide asks Claude not to read them: it is a rule, not a wall. Do not open your files in VS Code or drag them to the chat. And what Claude reads goes through Anthropic: if it is data from work, ask for permission first.

Your project is a folder with `plan.json`, which is what you agreed, and `fabric/`, the files of each piece. You can change them and ask for that step again. Your versions are right there, and Production has its own folder, next to it.

## For more

Microsoft has the complete version: [skills-for-fabric](https://github.com/microsoft/skills-for-fabric), with many more workloads. This one is the way in.

MIT license, except the pixel art and the pixel font in `site/public`, which come from the author's website. Independent project, not affiliated with Microsoft or Anthropic.
