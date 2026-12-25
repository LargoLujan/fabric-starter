# Your first project in Microsoft Fabric, step by step

Go from a source to a Power BI report, through bronze, silver and gold, with Claude Code at your side. Claude builds each piece, and you say yes to each step and check it. For people who are starting with Fabric.

When your first project works and you want to use Claude Code on Fabric at work, with production protected, the next guide is [Claude Code for Microsoft Fabric](https://manuellujanvilchez.onrender.com/claude-code-fabric/).


## 1. See what you have

The easiest way is [the web page of this guide](https://manuellujanvilchez.onrender.com/fabric-starter/): you tick what you have, it gives you only what you are missing, and at the end it writes the command that starts your project. This page has the same steps, in the same order.

Everything happens in **Visual Studio Code** (VS Code), a free program. Your folders are on the left, the chat with Claude is in the middle and, at the bottom, there is a terminal, where you paste the install commands.

![A drawing of the VS Code window, with four places. One: your folders, on the left. Two: the chat with Claude, in the middle. Three: the terminal, at the bottom, only to install. Four: the Claude Code button, at the bottom right, which opens the chat.](../images/vscode-en.svg)

- **Visual Studio Code.** If you do not have it, [download it](https://code.visualstudio.com/), install it and open it. If it asks you to sign in, choose **Continue without Signing In**: you do not need it here.
- **The chat with Claude.** It is an extension, an add-on for VS Code. On the left, click **Extensions**, the four squares. Search for `Claude Code`, and click **Install** on [the one by Anthropic](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code). If you have it already, the bottom right says **Claude Code**. If it asks whether you trust the publisher “Anthropic”, say yes. The Claude Code program is something else: it comes in step 2.
- **A Fabric workspace with capacity.** It is where everything is built. Capacity is the power that Fabric works with, and the [free trial](https://learn.microsoft.com/fabric/fundamentals/fabric-trial) includes it. The trial lasts 60 days, and you sign in with a work or school account. Only have a personal email? [Start here](https://learn.microsoft.com/en-us/fabric/fundamentals/free-trial-account-personal-email). If it does not let you start the trial, ask whoever looks after Fabric at your company.
- **No workspace yet? Create it.** At [app.fabric.microsoft.com](https://app.fabric.microsoft.com), click **Workspaces** and then **New workspace**. Give it a name and, in **Advanced**, choose the type **Fabric Trial**. Finish with **Apply**.
- **A paid Claude plan or a Claude Console account.** Claude is an AI assistant, made by a company called Anthropic. The Pro plan is enough; the free one does not include Claude Code. With Claude Console, you pay for what you use.
- **If you use data from work, permission from your company.** Claude sees the names of your columns and the counts, not your rows. The guide comes with its own data to practise with.
- **Four programs, on Windows.** In VS Code, open the menu **Terminal → New Terminal**. If you do not see that menu, it is under the three dots at the top. Paste this line there and press Enter. It tells you which ones you have:

```powershell
'claude','git','python','fab' | ForEach-Object { $v = try { & $_ --version 2>$null | Select-Object -First 1 } catch {}; "{0}: {1}" -f $_, $(if ($v) { "you have it ($v)" } else { 'missing' }) }
```

| Program | What it does here |
|---|---|
| Claude Code, the program (`claude`) | Installs this guide. The extension does not count: it only adds the chat |
| Git (`git`) | Claude Code uses it to download this guide |
| Python, 3.10 or newer (`python`) | Runs the guide's script |
| Fabric CLI (`fab`) | Creates, runs and deletes the items in your workspace |

This guide is not only for reading: you also install it. It is an add-on for Claude Code, and with it Claude knows how to do these steps.

## 2. Install what is missing

Paste each block in the VS Code terminal with **Ctrl+V**, press **Enter** and wait. It has finished when the line that starts with `PS` comes back. If VS Code warns you that you are pasting several lines, click **Paste**, not **Paste as one line**.

First, the programs. If you already have one of them, take it out of the line:

```powershell
winget install Anthropic.ClaudeCode Git.Git Python.Python.3.12
```

- If it asks you to accept some terms, type `Y` and press Enter.
- If Windows asks for permission in another window, say yes. If it asks for an administrator password, tell your IT team.
- When it finishes, close VS Code completely and open it again: until then, it cannot find what you have just installed. Then open another terminal, and carry on.

Then, the Fabric CLI, this guide and your sign-in to Fabric:

```powershell
pip install ms-fabric-cli
claude plugin marketplace add LargoLujan/fabric-starter
claude plugin install fabric-starter@fabric-starter
fab auth login
```

- At the end it asks how to sign in to Fabric: with the arrow keys, choose **Interactive with a web browser** and press Enter.
- A window opens to choose your account: use the one you use in Fabric. If you do not see the window, look behind VS Code.
- If there is no error, you are signed in.

To check it, paste the line from step 1 again: all four have to say “you have it”.

Do you use Fabric at more than one company with the same account? Say which one with its tenant id: `fab auth login --tenant <id>`. You will find it in Fabric, under the **?** at the top, in **About**: it is what comes after `ctid=`.

## 3. Describe your project

You do not have to write anything yet: you fill it in on [the web page](https://manuellujanvilchez.onrender.com/fabric-starter/#step-3), or Claude asks you in step 5.

Your project needs three things: a **name**, the **workspace** where it goes and **where your data is now**: a file (up to 100 MB), a database, SharePoint, a web address, an API, a table that is already in Fabric, or the example: the made-up sales of a small café.

If you do not know something yet, leave it empty.

## 4. Say what you need

Four questions, and none of them is about technology: you say what you need, and the technology follows from that. There is nothing to write here either: you choose on [the web page](https://manuellujanvilchez.onrender.com/fabric-starter/#step-4), or Claude asks you in step 5.

Each answer has an everyday comparison and its technical name:

| **How long can you wait to see new data?** | |
|---|---|
| I load it when I want | Like checking the letterbox when you feel like it. *Load on demand* |
| Every day, or every few hours | Like the newspaper: it is there when you get up. *Batch load with a schedule* |
| A few minutes | Like a bus: it comes every few minutes and picks up whoever is waiting. *Micro-batches with Spark Structured Streaming* |
| I want it live | Like a match on television: you see it while it happens. *Streaming with Eventstream and Eventhouse* |

| **What happens to your data over time?** | |
|---|---|
| There is not much: load it all | Like a shopping list: you throw the old one away and write it again. *Full load (overwrite)* |
| Only new rows arrive | Like a diary: you write at the end, and what is written stays as it is. *Incremental load that adds (append)* |
| Old rows change too | Like your contacts: someone changes their number, and you keep only the right one. *Incremental load that updates (merge or upsert)* |
| It changes, and I want to remember what it was like | Like the addresses where you have lived: you keep the current one, and the old ones with their dates. *History of changes (slowly changing dimension, SCD type 2)* |

| **Who will use the result?** | |
|---|---|
| Only the Power BI report | Like food in your own fridge: close at hand, and nothing else to look after. *Lakehouse* |
| People who work with SQL | Like a library: everybody comes to look things up, in a language they know. *Warehouse* |
| An application too | Like a shop counter: many small things in and out, all day. *SQL database* |

| **Do you want to see the code?** | |
|---|---|
| Yes, I want to learn it | Like cooking with the recipe in front of you. *Notebook* |
| I would rather not | Like ordering from the menu. *Copy or Dataflow Gen2* |

## 5. Open it

Your answers give you **the map**: the whole project, piece by piece, with what you need, what it uses and why. Nothing has been created yet. First come the six steps that are always there. Then, what your answers add: loading only what is new, live data, a schedule or table care.

1. **Your folder.** In VS Code, open the menu **File → Open Folder**. The window opens in your user folder: click **New folder**, call it `fabric-projects`, and click **Select Folder**. If VS Code asks whether you trust the authors of the files, click **Yes, I trust the authors**: you have just created it.
2. **The chat.** At the bottom right, click **Claude Code**. The first time, it asks how to sign in: **Claude.ai Subscription** if you have a paid plan, or **Anthropic Console**. Your browser opens: accept, and go back to VS Code. Then it asks whether you trust the folder: click **Trust folder**. If the Copilot chat opens on the right, close it: it is not that one.
3. **Your command.** In the chat, paste the command that [the web page](https://manuellujanvilchez.onrender.com/fabric-starter/#step-5) wrote with your answers, such as this one, and press Enter:

```
/fabric-starter:new-project lang=en project="Coffee sales" workspace="Tests" from=file fresh=day change=fix who=report code=yes
```

What starts with `/` goes in the chat. Everything else goes in the terminal.

Claude checks your computer and your workspace, tells you if something is missing, and asks only what it still needs to know: which file it is, what you want to know, which column never repeats. If you would rather answer everything there, write only `/fabric-starter:new-project`.

If it asks for permission to run the guide's script, allow it for the whole session. Your project shows up on the left, in a new folder inside the one you have opened, with the plan (`plan.json`) and the code of each piece (`fabric`).

![A conversation: Claude asks where the data is, shows the plan with every name, builds bronze, shows that 371 rows came in and 371 arrived, and waits for a yes before silver.](../images/conversation-en.svg)

**Another day**, open VS Code: your folder and your conversation come back by themselves. Do not paste the command again. If your folder is not there, **File → Open Recent**. If the chat is empty, click **Session history**, the clock at the top, and choose the last conversation.

Would you rather use the terminal? That works too: `cd "$HOME\fabric-projects"`, and then `claude`.

## While it is being built

### A connection

A connection is the address of a source together with its sign-in. Fabric keeps both, and that is how it reads a database, SharePoint or an API. This is where many people get stuck, so Claude goes through it with you:

1. It looks for the connections you already have.
2. If there is none, it asks Fabric what that type needs, and explains each field.
3. If the source needs no password, Claude creates the connection. If it does, it gives you the steps, and you write the password in Fabric: the gear at the top right, **Manage connections and gateways**, and then **New**.
4. It shows you the tables behind the connection, and you choose.

![Connections step by step: Claude looks for yours, asks Fabric what the type needs, creates it if it has no password or gives you the steps if it does, and you choose the tables.](../images/connection-en.svg)

If the database is on one of your company's servers, it needs a gateway: ask your IT team.

To practise, ask for the public source. It is a small shop with orders, customers and products, and it needs no password.

> Never write a password in the chat. If you do by mistake, change it.

### Four ways to bring the data

They all leave the same rows in bronze. What changes is how you work with them:

| | When to choose it | From where, in this guide |
|---|---|---|
| Notebook | You want to read and change the code, the source is an API, or later you want to load only what is new | Everything |
| Copy job | You want the tables of a database as they are, without code | SQL databases |
| Copy in a pipeline | You already work with pipelines, or you have files and do not want code | Files, tables in Fabric and SQL databases |
| Dataflow Gen2 | You know Power Query from Excel or Power BI, or you do not want code | Any connection |

The Copy job and the Dataflow Gen2 need one more connection, with your sign-in. Claude gives you the steps, and you create it once.

### Data in several places

Each project has one source. If your sales are in a database, your prices in an Excel file and another list in SharePoint, make one project for each place. Then make one more, and give it the silver tables of the others. They are already in Fabric, so it needs no connection. You write each one like this: `workspace/lakehouse/silver/table`.

The report comes from that last project. The others do not need one. If you load them by hand, you can stop at silver. If you want them to load by themselves, go on as far as the pipeline, without the model or the report. The last project always loads after the others.

### Where the result goes

| Place | For whom |
|---|---|
| The same lakehouse | The simplest: nothing else to look after |
| A warehouse | For people who work with SQL |
| A SQL database | For when an application will also read it or write to it |

It can be a new one, or one that you already have in that workspace. In one that you already have, it only adds its own table, and if there is already one with that name, it stops.

### The plan

Before anything exists, Claude shows you a table with every step and every name: the lakehouse, the notebooks, the tables, the model, the report and the pipeline. You can change any name. What your answers add is at the end of the table, without names: it gets its own plan when its turn comes.

It may ask you one more thing: which column never repeats, such as the order number. With it, silver keeps one row for each value. If you are not sure, say that there is none: then it only removes rows that are the same in every column.

**Nothing is created until you say yes to the plan.**

### Bronze, silver and gold

These are the three layers of the medallion architecture. Each step takes a few minutes. Then it stops, shows its check and waits for your yes.

| Layer | What it does | What to check |
|---|---|---|
| Bronze | Brings the data as it came | The rows in the source and in bronze are the same |
| Silver | Removes repeated and empty rows, and gives each column its type | Rows read, minus the ones removed, equals rows saved |
| Gold | Adds up the totals the way you chose | The totals are the same in silver and in gold |

Each step gives you a link. A lakehouse is where Fabric keeps your files and your tables; a schema is a folder of tables. In the lakehouse, open **Tables**, then the schema, and then the table.

![Claude asks a few questions and shows a plan. Then it builds bronze, silver, gold, the semantic model, the report and the pipeline, one step at a time: you say yes to each one, and each one shows its check.](../images/flow-en.svg)

### Model, report and pipeline

- **Semantic model.** It gives a name to each total, for Power BI. Check: the totals in the model are the same as in gold.
- **Report.** One page with the totals at the top and a chart for each thing you chose. Check: the big numbers are the same as in the model, with two decimals if they have them.
- **Pipeline.** All the steps again, with one button. Check: in its last run, every box is green.

The pipeline has no schedule: it runs when you start it, until you [give it one](#look-after-the-tables-and-schedule-it).

New data? If it is in a file, ask Claude to upload it first. Then open the pipeline with the link that Claude gave you, click **Run**, and the report shows the new numbers.

## Once it works

### Load only what is new

> This, live data and table care are the pieces of the map that your answers add. If you asked for them at the beginning, Claude carries on with them after the pipeline, and does not repeat the questions. If not, you can add them whenever you want, each with its own command.

So far, each run loads everything again. While your data is small, that is fine. When it grows, or a file arrives every day, this command brings in only what changed. Paste it in the chat with Claude:

```
/fabric-starter:new-data
```

It asks you, table by table, what is new, whether a row can change and whether it can be deleted. Then it shows you the plan. When you say yes, it rewrites the notebooks, in about two minutes, and does the first load, which brings everything. From then on, only what is new comes in.

There are three ways to write to a table, and the example shows them well. The café gets a second day, with six new sales and a correction to one from the day before:

| Way | What it does | The total with the example |
|---|---|---|
| Update (merge) | Adds the new rows and changes the corrected ones | 19,004.1. The right one |
| Append | Puts the new rows at the end | 19,067.9. The corrected sale counts twice |
| Overwrite | Deletes what there was and leaves only what arrived | 316.0. The first day is lost |

That is why each layer uses its own: bronze appends, so it keeps the history of what arrived; silver updates; and gold, while it is small, is written again from silver.

**What to check:** ask for the load twice in a row. The second one finds nothing new, and writes nothing.

### Data that keeps arriving

Sales, orders, sensors: some data arrives at all hours. This command opens another way in for it in your project, and the usual load does not change. Paste it in the chat with Claude:

```
/fabric-starter:live-data
```

One question decides almost everything: **how long can you wait to see new data?** If you answered it at the beginning, it is not asked again.

| If this is enough | What fits |
|---|---|
| Every day, or every few hours | The usual load, or [only what is new](#load-only-what-is-new). It is the simplest and the cheapest, and Claude tells you so |
| Every few minutes | This: it takes what has arrived since last time, and switches itself off |
| Live, while you look at it | This, on for a while. While it is on it uses capacity, even when nothing arrives |

If you go on, the events can arrive in three ways. To learn, start with files:

![Three ways. One: files in a folder, a Spark notebook and the tables of the lakehouse. Two: an application, an Eventstream that leaves the events in bronze, and the Spark notebook. Three: an application, an Eventstream and an Eventhouse, which cleans and adds up by itself.](../images/live-en.svg)

| | When to choose it | What it uses |
|---|---|---|
| Files | To learn, or when something can leave a file in a folder | Nothing while the notebook is off |
| Eventstream | An application sends each event when it happens, and you want the tables in your lakehouse | Capacity while events come in, and for up to two hours after the last one |
| Eventstream and Eventhouse | You will ask many questions about the last few minutes, with millions of events. You ask in KQL | Capacity while events come in or someone asks, and for up to two hours more. Then it stops by itself |

You cannot change the way later, so Claude asks you before it creates anything.

#### The event that comes late

Gold adds up by windows of time: from 9:00 to 9:05, from 9:05 to 9:10. But a sale from 9:03 can arrive at 9:16, because the till lost its connection. How long do we wait for it? That is the **watermark**: the time of the newest event, minus the minutes that you say. The windows that ended before that time are closed.

![A timeline from 9:00 to 9:20. The newest event is from 9:16. Minus ten minutes, the watermark is at 9:06, and the window from 9:00 to 9:05 is closed. A sale from 9:03 arrives: it is saved in silver, and gold does not add it up.](../images/window-en.svg)

That is what happens in the example. At the end, silver has 76.8 and gold 61.8: the difference is that sale, for 15.0. It is not a mistake, and Claude tells you how many there are and in which window. With an Eventhouse no window is closed, because gold is added up each time someone asks, and it gives 76.8.

There is another word that you will see often, **checkpoint**: the note of how far it has read. Thanks to it, turning it off and on loses nothing and repeats nothing.

**What to check:** what arrived equals what went into silver, plus what was repeated, plus what was set aside. With the example: 16 = 14 + 1 + 1.

> An Eventstream that is open keeps using capacity while events come in. When you finish, ask Claude to close it. What is sent while it is closed waits for one day at most.

### Look after the tables, and schedule it

A table in Fabric is a folder of files, and each load leaves more of them. Nothing breaks, but over the months it gets slower to read and takes up more space. This command checks it and, if needed, puts it right. Paste it in the chat with Claude:

```
/fabric-starter:table-care
```

| Word | What it does | What to know |
|---|---|---|
| OPTIMIZE | Joins many small files into a few big ones | The rows do not change. It uses capacity while it works |
| V-Order | Writes the files in the order that Power BI reads best | It goes in gold, which is what the report reads |
| VACUUM | Deletes the files that no recent version uses any more | It cannot be undone. The guide keeps at least seven days |

In a project that you have just built, it will probably say that it is not needed yet. Come back when it has been loading for a few weeks.

**To have it run by itself,** tell Claude what, how often and at what time. It can schedule the pipeline, the live data (no more often than every ten minutes) and this care. Fabric does not see the files on your computer: if a new one arrives, upload it before the scheduled time. Before you say yes, keep three things in mind:

1. It runs with your sign-in. If you leave, or change your password, it can stop working.
2. It has an end date: one year, unless you choose another.
3. If it fails, nobody is told until you write an email address in Fabric. Claude gives you the link and tells you where.

**If something has failed,** ask what happened. It tells you which piece is failing now, which one failed and works again, and the reason that Fabric gives.

**What to check:** the rows before and after are the same, and there are fewer files, or the same.

### Change it, or delete it

Your project is a folder with `plan.json`, which is what you agreed, and `fabric/`, the files of each piece. Ask Claude for another total or another way to see it, and it builds that step again.

To delete the project, ask Claude. It shows you the list first, and it only deletes what it created: never a source, and never a table that was already there.

## If you need it

### When something fails

| You see | What to do |
|---|---|
| `Command 'git' not found` when you install the guide | Paste `winget install Git.Git` in the VS Code terminal, close VS Code and open it again, and install the guide again |
| `claude` is not recognized | Close VS Code completely and open it again. If nothing changes, paste `winget install Anthropic.ClaudeCode` in the VS Code terminal, and close and open VS Code once more |
| You are not signed in to Fabric, or it does not accept your sign-in | Run `fab auth login` in the VS Code terminal |
| There is no connection with Fabric | Nothing is lost. When the network is back, ask for the same step again |
| The workspace has no capacity | Start the free trial, or assign a capacity in the workspace settings |
| There is no table with that name | It tells you where there is one with that name, or which ones there are |
| A connection with a sign-in fails | Sign in again in Fabric: **Manage connections and gateways**, the connection, **Edit credentials** |
| `NOT FINISHED YET` | Nothing is wrong: Fabric is taking longer. Claude runs the same step again, and carries on from where it was |
| A step stopped halfway, because the window was closed or the computer was switched off | Nothing is lost, and nothing is created twice. Ask Claude to check how the project is, and to repeat the same step |
| You changed the report or the model in Fabric, and that step stops | Nothing is lost. Claude asks if you want to keep yours, or if the guide writes it again. If it does, it saves a copy of yours first |
| A query of a connection stops after a few minutes | Each query has about four minutes. Choose fewer tables, or a smaller one |

### What has been tested

From beginning to end, in a real workspace: the example in a lakehouse, a warehouse and a SQL database, new and existing ones; the public source through a connection to a new warehouse; a SQL database with a Microsoft account, and another one with a user and a password through a gateway; a SharePoint list; a CSV on the web, and an API that returns JSON with its pages, through a connection; an Excel file with one sheet for each table; and a table that was already in Fabric. In each one, the totals were the same in every layer and in the model.

Also what comes later, with the example: the second day of the café, the live data in the three ways (with an Eventhouse, also when gold is in a warehouse), table care and the schedules. And what can go wrong: a step cut halfway, losing the network, and a piece that somebody changed in Fabric, or gave another name.

Not tested yet: Oracle, Snowflake, an application that sends events with Kafka or AMQP, and the live data that a notebook adds up when gold is in a warehouse, or any of the three ways when gold is in a SQL database. If one of them fails, [open an issue](https://github.com/LargoLujan/fabric-starter/issues).

It works best with Sonnet or Opus. With Haiku, start it with `/fabric-starter:new-project`.
