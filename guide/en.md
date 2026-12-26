# Microsoft Fabric from scratch, step by step

From your data to a Power BI report that updates by itself. You say what you want, Claude builds it with you, and at each step you check the numbers. You do not need to know how to code.

- **Microsoft Fabric.** The Microsoft website where everything ends up: your data, clean and added up, and the report, made with Power BI, its program for reports. *Like a kitchen with everything in it.*
- **Claude Code.** A chat with Claude, an artificial intelligence. You talk to it in your own words, and it does the work with you. *Like a colleague who already knows Fabric.*
- **Visual Studio Code.** A free program for your computer, with that chat and your folders. We call it VS Code. *Like your desk.*

**What you need:** a computer with Windows, a Fabric account (the trial is free, and lasts 60 days) and a paid Claude plan. The programs are free. You get everything in stage 1.

There are five stages, and they go in order. In stage 2 you build an example: the sales of a café. In stage 3 you do the same with your own data: with an Excel file the steps are the same, and with a database there is one more, the connection. In stages 4 and 5 you go back to the café, to make it load by itself and to see it live.

<!-- web films -->
<!-- / -->

| Stage | What you do | What you end up with |
|---|---|---|
| [1. Get everything ready](#1-get-everything-ready) | You install what you are missing, and say what you want to build | A command: the line that you paste in the chat so that Claude starts |
| [2. Your first project](#2-your-first-project) | You build the sales of a café, step by step | A Power BI report |
| [3. With your own data](#3-with-your-own-data) | You bring in an Excel file, a database, SharePoint or an API | The same, with your own data |
| [4. Loads that run by themselves](#4-loads-that-run-by-themselves) | What is new comes in every night, and you get an email if something fails | A report that is brought up to date every night |
| [5. Live data](#5-live-data) | You collect the sales as they arrive | Totals that change every few minutes, or live |

At each step you see what you do, what Claude answers and what you should get. And at the top, a label that tells you where you are:

*VS Code · the terminal*, *VS Code · the chat with Claude*, *Fabric*, *This page*

Something does not work? Go to [Help](#help).

## 1. Get everything ready

You install what you are missing, and say what you want to build. At the end you have a command, ready to paste in the chat with Claude. You do steps 1 and 2 only once. The other three, once for each project.

### 1. See what you have

<!-- web easy -->
The easiest way is [the web page of this guide](https://manuellujanvilchez.onrender.com/fabric-starter/): you select what you have, it gives you only what you are missing, and at the end it writes your command. Here you have the same, in the same order.
<!-- / -->

<!-- video 1 0:44 -->

You are going to work in two places. The first one is **Visual Studio Code** (VS Code), a free program. On the left you have your folders. In the middle, the chat with Claude. And at the bottom you can open the terminal, which is where you paste commands: you use it only to install.

![A drawing of the VS Code window, with four places. One: your folders, on the left. Two: the chat with Claude, in the middle. Three: the terminal, at the bottom, only to install. Four: the Claude Code button, at the bottom right, which opens the chat.](../images/vscode-en.svg)

The second place is **Fabric**, the website where everything that you build ends up. The passwords of your data are typed there, and nowhere else.

#### Your accounts

<!-- video 1 1:28 -->

<!-- web account -->
You need two things. If you do not have them, you get them in step 2:

- **A Fabric workspace, with capacity.** It is the folder in Fabric where your project is kept. Capacity is the power that it works with: the free trial includes it.
- **A paid Claude plan, or a Claude Console account.** The Pro plan is enough; the free one does not include Claude Code. With Claude Console, you pay for what you use.
<!-- / -->

> **Are you going to use data from work?** Ask your company for permission before you start. With the example café, there is no need.

#### On your computer, with Windows

First, VS Code and its chat. Then, a line that looks at which programs you already have.

#### 1. Download Visual Studio Code

<!-- video 1 2:07 -->

*You are in: your browser*

Go to [its website](https://code.visualstudio.com/) and click **Download**. Open the file that downloads, and go on to the end. Do you have it already? Open it.

> **Does it ask you to sign in?** Choose **Continue without Signing In**: you do not need it here.

> **Does a welcome page open?** Close it: you do not need it here.

#### 2. Add the chat with Claude

*You are in: VS Code*

The chat is an extension, an add-on for VS Code.

![The extensions of VS Code, in three steps. One: Extensions, the four squares on the left. Two: search for Claude Code. Three: Install, on the one by Anthropic.](../images/extension-en.svg)

1. On the left, click **Extensions**. It is the four squares.
2. Search for `Claude Code`.
3. On the one by Anthropic, click **Install**.

You can also [open it from this link](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code).

> **Does it ask whether you trust “Anthropic”?** It is the company behind Claude. Click **Trust Publisher & Install**.

**What to check:** at the bottom right of the window, it says **Claude Code**.

#### 3. Open the terminal

*You are in: VS Code*

At the top, open the menu **Terminal → New Terminal**. It opens at the bottom.

**What to check:** at the bottom there is a line that starts with `PS`. That is where you paste.

> **Is that menu not there?** It is under the three dots at the top.

#### 4. See which programs you have

*You are in: VS Code · the terminal*

The guide uses four programs. This line looks at which ones you have: it does not install or change anything. Copy it, paste it in the terminal with **Ctrl+V** and press **Enter**:

```powershell
'claude','git','python','fab' | ForEach-Object { $v = try { & $_ --version 2>$null | Select-Object -First 1 } catch {}; "{0}: {1}" -f $_, $(if ($v) { "you have it ($v)" } else { 'missing' }) }
```

You get something like this:

```text
claude: missing
git: you have it (git version 2.45.2.windows.1)
python: missing
fab: missing
```

If it is your first time, it is normal to be missing nearly all of them.

> **Does it say that “claude” is missing, and you have just installed it?** That is normal. So far you only have the chat. The program is something else, and it comes in step 2.

<!-- web programs -->
| Program | What it does here |
|---|---|
| Claude Code, the program (`claude`) | Installs this guide. The extension does not count: it only adds the chat |
| Git (`git`) | Claude Code uses it to download this guide |
| Python, from 3.10 to 3.14 (`python`) | Runs the guide's program |
| Fabric CLI (`fab`) | Creates, runs and deletes the pieces in your workspace |
<!-- / -->

### 2. Install what you are missing

<!-- video 1 2:53 -->

<!-- web only -->
Do only what you are missing. If you have everything already, go to number 5.
<!-- / -->

#### 1. Start the free trial of Fabric

<!-- need fabric -->

*You are in: Fabric*

It lasts 60 days. You sign in with a work or school account.

1. Open [app.fabric.microsoft.com](https://app.fabric.microsoft.com) and sign in with your account.
2. At the top right, click your picture. Then, **Start trial** or **Free trial**.
3. Accept the terms and click **Activate**.

**What to check:** click your picture again. It says how many days of the trial you have left.

> **Does your company already use Fabric?** You may not need the trial. Ask if there is a workspace with capacity for you.

> **Is that button not there, or does it not work?** Your company may have turned it off: ask whoever looks after Fabric. Microsoft explains [every case here](https://learn.microsoft.com/en-us/fabric/fundamentals/fabric-trial).

> **Do you only have a personal email?** It can be done, but it takes longer. You create an Azure account, which may ask you for a phone number and a way to pay. Inside it you create a user, and you sign in to Fabric with that one. [These are the steps](https://learn.microsoft.com/en-us/fabric/fundamentals/free-trial-account-personal-email). With an account that you have just created, Microsoft does not guarantee the trial: wait until you have it before you pay for Claude.

#### 2. Create your workspace

<!-- need fabric -->

*You are in: Fabric*

1. On the left, click **Workspaces**, and then **New workspace**.
2. Give it a name, such as `Tests`. If somebody is using that one, add yours: `Tests Ana`. Remember it: you are going to tell it to Claude.
3. Open **Advanced** and choose the type **Fabric Trial**, the one for the trial.
4. Click **Apply**.

Anyone with access to your workspace can see the data that you upload to it. To try things out, a new one is best, like this one.

#### 3. Install the programs

<!-- need claude git python -->

*You are in: VS Code · the terminal*

<!-- web winget -->
If you already have one of them, take it out of the line. Paste it in the terminal and press **Enter**:

```powershell
winget install Anthropic.ClaudeCode Git.Git Python.Python.3.12
```
<!-- / -->

- If it asks you to accept some terms, type `Y` and press Enter.
- If Windows asks for permission in another window, say yes.
- If it asks for an administrator password, tell your IT team.

**What to check:** it has finished when a line that starts with `PS` comes back.

#### 4. Close VS Code, and open it again

<!-- need claude git python -->

*You are in: VS Code*

Close VS Code completely and open it. If you do not, it cannot find what you have just installed. Then open the terminal again: **Terminal → New Terminal**.

#### 5. Install the guide, and sign in to Fabric

*You are in: VS Code · the terminal*

The guide is not only for reading: you also install it. It is an add-on for Claude Code, and with it Claude knows how to do these steps.

<!-- web tenant -->
> **Does your account sign in to Fabric at more than one company?** Say which one: `fab auth login --tenant <code>`. The code is in Fabric, under the **?** at the top, in **About**: it is what comes after `ctid=`.
<!-- / -->

<!-- web rest -->
Paste these lines, all together, and press **Enter**:

```powershell
pip install ms-fabric-cli
claude plugin marketplace add LargoLujan/fabric-starter
claude plugin install fabric-starter@fabric-starter
fab auth login
```
<!-- / -->

> **Does VS Code warn you that you are pasting several lines?** Click **Paste**, not **Paste as one line**.

The last one is to sign in to Fabric. It asks you how:

```text
? How would you like to authenticate Fabric CLI?
> Interactive with a web browser
  Service principal authentication with secret
  ...
```

1. With the arrow keys, choose **Interactive with a web browser**, and press **Enter**.
2. A window opens: choose the account that you use in Fabric.

> **Is that window not there?** Look behind VS Code.

<!-- web update -->
> **Did you have the guide already?** Update it with two lines: `claude plugin marketplace update fabric-starter` and `claude plugin update fabric-starter@fabric-starter`. Then open a new chat.
<!-- / -->

#### 6. Check that everything is there

*You are in: VS Code · the terminal*

Paste again the line that looks at your programs. Below it there is another one, which looks for the guide:

```powershell
'claude','git','python','fab' | ForEach-Object { $v = try { & $_ --version 2>$null | Select-Object -First 1 } catch {}; "{0}: {1}" -f $_, $(if ($v) { "you have it ($v)" } else { 'missing' }) }
claude plugin list
```

**What to check:** all four say “you have it”, and `fabric-starter` is on the list.

> **Does one of them still say “missing”?** Close VS Code completely, open it and try again. If nothing changes, look at [If something fails](#if-something-fails).

> **Is `fabric-starter` not there?** Paste again the two lines from before that start with `claude plugin`.

<!-- video 1 3:34 -->

> **What have you just installed?** Four commands, which you type in the chat with Claude. `new-project` builds the project: it is the one in step 5. `new-data` makes it load only what is new, and `table-care` puts it on a schedule and looks after the tables: both are in [stage 4](#4-loads-that-run-by-themselves). And `live-data`, in [stage 5](#5-live-data), is for data that never stops arriving. You do not have to learn them: type `/` in the chat, and Claude shows them to you.

#### 7. Choose a Claude plan

<!-- need claude_plan -->

*You are in: your browser*

It is the only thing that you pay for to get started. That is why it comes now, when everything else is ready.

1. Open [claude.com/pricing](https://claude.com/pricing).
2. Choose **Pro**. In December 2026 it costs about 20 dollars a month, plus tax.

> **Is it for work?** Ask first if your company already has Claude.

> **Would you rather pay only for what you use?** Open a Claude Console account, instead of a plan.

#### 8. Create your folder

<!-- video 1 5:11 -->

*You are in: VS Code*

![Your folder, in three steps. One: the menu File, Open Folder. Two: New folder, and its name, fabric-projects. Three: Select Folder.](../images/folder-en.svg)

1. Open the menu **File → Open Folder**.
2. Go to a place that you will find later, such as Documents.
3. Click **New folder** and call it `fabric-projects`.
4. Click **Select Folder**.

> **Does it ask whether you trust the authors of the files?** Click **Yes, I trust the authors**: you have just created the folder yourself.

> **Do you already have a folder from another project?** The same one works. Open it in **File → Open Recent**.

**What to check:** your folder shows up on the left.

#### 9. Open the chat

*You are in: VS Code*

1. At the bottom right, click **Claude Code**.
2. The first time, it asks you to sign in to Claude. Choose **Claude.ai Subscription** if you have a paid plan, or **Anthropic Console** if your account is a Claude Console one. Your browser opens: accept, and go back to VS Code.
3. When it asks whether you trust the folder, click **Trust folder**: you have just created it yourself.

**What to check:** at the bottom there is a box to write in. That is where you talk to Claude.

> **Has a Copilot chat opened on the right?** Close it: it is not that one.

> **Which model do I choose?** Leave the one it has. If you choose, take Sonnet or Opus: with Haiku it does not go as well.

> **Is it stuck on “Starting Claude Code…”?** It is waiting for you to say whether you trust the folder. Look for that window, and click **Trust folder**.

### 3. Describe your project

<!-- video 1 5:50 -->

*You are in: this page*

<!-- web project -->
You do not have to write anything here: you fill it in on [the web page](https://manuellujanvilchez.onrender.com/fabric-starter/#step-3), or Claude asks you in step 5. It is three things:

- **What it is called.** Everything that Claude creates starts with this name.
- **Which workspace it goes in.** Its name works, and so does the address of its page.
- **Where your data is now.** In a file, a database, SharePoint, a web address, an API, a table that is already in Fabric, or nowhere: you use the example, the made-up sales of a café.

Is it your first time? Choose the example. It is the sales of a café, and it is what you build in stage 2.
<!-- / -->

- **Is it data from work?** Ask your company for permission. The guide asks Claude not to read your rows: only the names of the columns, the counts and the totals.
- **Is it your own data, and not the example?** [Stage 3](#3-with-your-own-data) tells you what you need for each place.

### 4. Say what you need

<!-- video 1 5:59 -->

*You are in: this page*

Four questions, and none of them is about technology. You say what you need, and the technology follows from that. Not sure about one? Leave the first answer: it is the simplest.

<!-- web questions -->
There is nothing to write here either: you choose on [the web page](https://manuellujanvilchez.onrender.com/fabric-starter/#step-4), or Claude asks you in step 5. With the example it does not ask: the café's answers are in the command that you have there. Each answer has a comparison, and then its technical name:

| **How long can you wait to see new data?** | |
|---|---|
| I load it when I want | Like checking the mailbox when you feel like it. *Load on demand* |
| Every day, or every few hours | Like the newspaper: it is there when you get up. *Batch load with a schedule* |
| A few minutes | Like a bus: it comes every few minutes and picks up whoever is waiting. *Micro-batches with Spark Structured Streaming* |
| I want it live | Like a game on TV: you see it while it happens. *Streaming with Eventstream and Eventhouse* |

| **What happens to your data over time?** | |
|---|---|
| There is not much: load it all | Like a shopping list: you throw the old one away and write it again. *Full load (overwrite)* |
| Only new rows arrive | Like a diary: you write at the end, and what is written stays as it is. *Incremental load that adds (append)* |
| Old rows change too | Like the contacts on your phone: someone changes their number, and you keep only the right one. *Incremental load that updates (merge or upsert)* |
| It changes, and I want to remember what it was like | Like the addresses where you have lived: you keep the current one, and the old ones with their dates. *History of changes (slowly changing dimension, SCD type 2)* |

| **Who will use the result?** | |
|---|---|
| Only the Power BI report | Like food in your own fridge: close at hand, and nothing else to look after. *Lakehouse* |
| People who work with SQL | Like a library: everybody comes to look things up, in a language they know. *Warehouse* |
| An application too | Like a store counter: many small things in and out, all day. *SQL database* |

| **Do you want to see the code?** | |
|---|---|
| Yes, I want to learn it | Like cooking with the recipe in front of you. *Notebook* |
| I would rather not | Like ordering from the menu. *Copy or Dataflow Gen2* |

The café answers: every day; it changes, and I want to remember what it was like; only the report; and yes, I want to learn it.
<!-- / -->

### 5. Paste your command

<!-- video 1 6:17 -->

*You are in: VS Code · the chat with Claude*

<!-- web command -->
[The web page](https://manuellujanvilchez.onrender.com/fabric-starter/#step-5) writes it with your answers. This is the one for the café. Paste it in the chat and press **Enter**:

```
/fabric-starter:new-project lang=en project="Coffee sales" workspace="Tests" from=example fresh=day change=hist who=report code=yes
```

If you would rather answer everything there, write only `/fabric-starter:new-project`.
<!-- / -->

What you say to Claude goes in the chat. In the terminal, only what you install.

> **Did you close VS Code, or the chat?** Open VS Code. Your folder is in **File → Open Recent**. Then click **Claude Code**, at the bottom right.

> **Does it ask for permission to run the guide's program?** Click the button that starts with **Yes, allow**, or with **Yes, and don't ask again**. That way it does not ask you each time.

<!-- web asks -->
**What to check:** Claude answers. It looks at your computer and your workspace, tells you if something is missing, and asks only what is left to know about your project.
<!-- / -->

<!-- web map -->
<!-- / -->

<!-- web then -->
Did you choose the example? Go on with [stage 2](#2-your-first-project), and build it step by step. Is it your own data? In [stage 3](#3-with-your-own-data) you see what to answer.
<!-- / -->

Leaving it for another day? See [how to come back](#when-you-come-back-another-day).

## 2. Your first project

You are going to build a small project, from beginning to end: the sales of a café. You start with two files and end up with a Power BI report. Claude builds each piece, shows you its numbers and waits. You look at them and say yes.

Files → Bronze → Silver → Gold → Model → Report

The data is made up and comes with the guide, so you can try things without fear.

**Before you start,** do [stage 1](#1-get-everything-ready). **Have you already pasted your command? Do not paste it again:** Claude is waiting for you. If you have not, it is in [its last step](#5-paste-your-command).

Here you build the café, and each step tells you which number has to come out. Did you choose your own data? Go to [stage 3](#3-with-your-own-data).

### 1. Four words you will see

<!-- video 1 4:13 -->

*Only to read*

Claude is waiting for you: take your time to read steps 1 and 2, and answer in step 3.

Claude creates these pieces for you, in Fabric. You do not have to learn them: it is enough to recognize them.

- **Lakehouse.** Where your data is kept: files and tables. *Like your fridge.*
- **Notebook.** A page of code that runs from top to bottom. Claude writes it. *Like a recipe.*
- **Pipeline.** The list of steps, one after another, with a single button. *Like a to-do list.*
- **Semantic model.** Your formulas, each one with its name, so that Power BI understands them. *For example: Sales = units × price.*

### 2. The three layers: bronze, silver and gold

<!-- video 1 4:46 -->

*Only to read*

Inside the lakehouse, the data goes through three layers. In each one it is a little closer to ready.

- **Bronze.** What arrives, as it arrives. *Like the groceries, still in the bag.*
- **Silver.** The same, without repeated or empty rows. *Like the vegetables, already washed.*
- **Gold.** The answer, already added up. *Like the meal on the table.*

See it with four rows from the café's file:

| SaleId | Product | Units | Does it go to silver? |
|---|---|---|---|
| 17 | Coffee | 54 | ✓ yes |
| 18 | Tea | 17 | ✓ yes |
| 18 | Tea | 17 | ✗ repeated |
| 365 | Coffee | | ✗ without units |

Bronze keeps all four. Silver keeps two. And gold adds up the ones that are left: how much was sold each day, of each product.

### 3. Tell Claude what you want to know

<!-- video 1 6:28 -->

*You are in: VS Code · the chat with Claude*

You have already pasted your command. Claude checks that you have everything, looks at the café's files and asks only what is missing: which totals you want.

> **Claude:** We are going to build the sales of your café. Nothing exists yet. What do you want to know? I suggest these totals, by product and by category:
>
> - Sales: units × price
> - Units
> - Sales lines: how many sales there are
>
> **You:** Yes, those totals, and by day too

Would you rather have something else? Ask for it in your own words, such as “by month is better”.

> **Does it also ask you for the name, or the workspace?** That is because you left them blank. Answer “Coffee sales”, and the name of your workspace.

Claude does not always use the same sentences, so yours will not be the same as these. The numbers will.

> **Does it ask for permission to run a program?** It is the guide's program, the one that creates the pieces in Fabric. Click the button that starts with **Yes, allow**, or with **Yes, and don't ask again**.

### 4. Read the plan, and say yes

<!-- video 1 6:39 -->

*You are in: VS Code · the chat with Claude*

Before it creates anything, Claude shows you the plan: what it is going to create, and what each thing will be called.

**You should get a table like this one,** with a little more detail:

| Step | What it does | Name |
|---|---|---|
| 1. Bronze | Brings the data in | `coffee_sales_1_bronze` |
| 2. Silver | Cleans it | `coffee_sales_2_silver` |
| 3. Gold | Joins and adds up | `coffee_sales_3_gold` |
| 4. Semantic model | Gives names to the totals | `coffee_sales_model` |
| 5. Report | Shows them on a page | `coffee_sales_report` |
| 6. Pipeline | Does it all again with one button | `coffee_sales_pipeline` |
| 7, 8 and 9 | Only what is new, the schedule and table care | Later on |

Look at three things:

1. **The names.** If you want to change one, say so now. Once the piece exists, its name cannot be changed.
2. **How each total is worked out.** It is below the table: Sales = units × price.
3. **The last three steps.** They come from your answers in stage 1, and you build them in [stage 4](#4-loads-that-run-by-themselves). Are they not there? That is fine: you gave other answers, or you pasted the command without them. You build them there all the same.

> **Claude:** This is the plan. Nothing exists in Fabric yet. Is this right, or do you want other names?
>
> **You:** Yes, go ahead

With that yes, the first step begins.

### 5. Bronze: the data comes in

<!-- video 1 6:57 -->

*You are in: VS Code · the chat with Claude*

Claude creates the lakehouse, uploads the two files and loads them with the first notebook. Each step takes a few minutes, and that is normal.

> **Claude:** Bronze is done:
>
> - sales: **371** rows in the file and **371** in bronze
> - products: **4** rows in the file and **4** in bronze
>
> Next is silver: it removes what is repeated and what is empty. Shall I go on?
>
> **You:** Yes, go on

**What to check:** that the two numbers are the same. 371 and 371: everything came in.

Do you want to see it? Open the link that Claude gives you: it is your lakehouse, in Fabric. Click **Tables**, then **bronze** and then **sales**.

> **Does Claude stop halfway?** It is nearly always enough to wait, or to write “go on”. If not, look at [If something fails](#if-something-fails).

### 6. Silver: it gets cleaned

<!-- video 1 7:12 -->

*You are in: VS Code · the chat with Claude*

The second notebook removes the repeated rows, the empty ones and the ones that cannot be added up, such as a sale without units. And it gives each column its type: a date is a date, and a number is a number.

> **Claude:** Silver is done:
>
> - sales: **371** rows, minus **6** repeated and **1** without units, makes **364**
> - products: **4** rows, and none repeated
>
> Next is gold: it joins each sale with its product, and adds up. Shall I go on?
>
> **You:** Yes, go on

**What to check:** the subtraction. 371 − 6 − 1 = 364.

### 7. Gold: it gets added up

<!-- video 1 7:19 -->

*You are in: VS Code · the chat with Claude*

The third notebook joins each sale with its product and adds up. This is the first day in the table `gold.sales_summary`:

| Date | Product | Category | Sales |
|---|---|---|---|
| 2026-09-01 | Coffee | Drinks | 43.5 |
| 2026-09-01 | Tea | Drinks | 25.2 |
| 2026-09-01 | Croissant | Food | 57.2 |
| 2026-09-01 | Sandwich | Food | 54.0 |

> **Claude:** Gold is done. The total of Sales is the same in the three places:
>
> - **18,751.9** in silver
> - **18,751.9** in gold
> - **18,751.9** in the files, added up separately, without Fabric
>
> Next is the model: it gives names to the totals. Shall I go on?
>
> **You:** Yes, go on

**What to check:** that all three are the same. Do not skip this: it is your safety net. If a number does not match, Claude has to stop and tell you. But look at them yourself too.

### 8. The model: each total, with its name

<!-- video 1 7:35 -->

*You are in: VS Code · the chat with Claude*

The semantic model keeps the formulas. They are written once, and every report adds up in the same way.

> **Claude:** The model is done, and it adds up the same as gold:
>
> - Sales: **18,751.9**
> - Units: **8,806**
> - Sales lines: **364**
>
> Next is the report. Shall I go on?
>
> **You:** Yes, go on

**What to check:** that Sales is still 18,751.9.

### 9. The report: open it

<!-- video 1 7:39 -->

*You are in: Fabric*

Claude gives you the link. Open it: it is a Power BI page with the totals at the top, and the sales by day, by product and by category.

![The café's report. At the top, three numbers: Sales, 18,751.9; Units, 8,806; Sales lines, 364. Below, a line with the sales of each day. And two bar charts: by product, with the croissant first, and by category, with food first.](../images/report-en.svg)

**What to check:** the number at the top. It has to be 18,751.9, the same as in gold.

Is it right? Go back to the chat and tell it to go on.

### 10. The pipeline: everything again, with one button

<!-- video 1 7:52 -->

*You are in: VS Code · the chat with Claude*

So far you have gone step by step. The pipeline keeps those steps in order, to repeat them when there is new data. Claude creates it and runs all of it once.

✓ Bronze → ✓ Silver → ✓ Gold

> **Claude:** The pipeline is done, and it has finished all its steps. It has no schedule: it runs when you start it.

**What to check:** open its link and click **View run history**. The last one has to say **Succeeded**.

Do you want to start it yourself? On that same page, click **Run**. Each box turns green when it finishes. At the end, the report shows the new numbers.

> **Have you changed a file on your computer?** The button is not enough: Fabric cannot see your computer. Tell Claude: “I have changed the file, load it again”.

Then Claude offers to go on with what is left: it is [stage 4](#4-loads-that-run-by-themselves). If you are going in order, write “not now”: [stage 3](#3-with-your-own-data) comes first, with your own data. Would you rather go on with the café now? Say yes, and go to [step 4 of stage 4](#4-ask-it-to-load-only-what-is-new).

### 11. You have your first project

*Only to read*

In Fabric you have a lakehouse, three notebooks, a model, a report and a pipeline. And on your computer, a folder with the plan and the code of each piece.

| If you want to… | Do this |
|---|---|
| Show it to somebody | **Share** is not enough: the report reads the data with the account of whoever looks at it, and that person may see it empty. How to give them access goes in stage 6, “Who sees what”, which I am working on: until then, show it on your own screen |
| Change something | Say, for example: “add a total with the sales of each month” |
| Understand a piece | Say: “explain what the silver notebook does” |
| Delete it all | If you are going to do stages 4 and 5, wait: they go on with this café. If not, say: “delete everything”. The guide asks Claude to show you the list first, and to wait for your yes. What it created goes, with [everything inside](#change-it-or-delete-it) |

#### When you come back another day

Open VS Code: your folder and your conversation come back by themselves. Do not paste the command that starts the project again: write in the chat what you want to do.

> **Is your folder not there?** Open the menu **File → Open Recent**.

> **Is the chat not there?** Click **Claude Code**, at the bottom right.

> **Is the chat empty?** Click **Session history**, the clock at the top, and choose the last conversation. If it is not there, look at the very bottom, in **Archived sessions**: they go there after 14 days. Not there either? Open a new chat and write “go on with my project”, with its name: conversations are deleted after 30 days, and your project is not.

#### Where do I go from here?

- Do you want to do it **with your own data**? Go on with [stage 3](#3-with-your-own-data).
- Do you want the café to **load by itself every night**? Go to [stage 4](#4-loads-that-run-by-themselves).

## 3. With your own data

Now, with your own data. The steps are the same as with the café. Only one thing changes: where the data comes from.

Your data → What brings it in → Bronze → Silver → Gold → Report

**Before you start,** build the café in [stage 2](#2-your-first-project): it is the quickest way to understand the rest. **Have you already pasted your command with your own data?** Go on here: Claude is waiting for you. Is it data from work? Ask your company for permission. And think about who else has access to your workspace: they can see the data that you upload to it.

### 1. Say where your data is

<!-- video 1 8:13 -->

*You are in: this page*

That place is called the **source**, and each project has one. Several files or several tables from the same place are one project. If they are in two places, they are two projects, and then [you join them](#3-join-several-places).

**Have you already pasted your command, with your own data chosen?** Open your source, below. If not:

1. Go back to stage 1, [step 3](#3-describe-your-project). Give it another name and choose where your data is.
2. Answer the [four questions](#4-say-what-you-need), now thinking of your own data.
3. In [step 5](#5-paste-your-command) you have your new command. Paste it in the chat with Claude, in the same folder as always. The same chat works.
4. Come back to this page.

Claude asks you about your source. Open yours here, and you will see what to answer:

#### A file on your computer

<!-- pick file -->

<!-- video 1 8:49 -->

It is the easiest one: you do not need a connection. It can be an Excel file (`.xlsx`) or a CSV, which is a table saved as text. A JSON or a Parquet file works too: if you do not know them, you do not need them.

1. Open the file and check that the first row is the one with the column names, with nothing above it. Then close it.
2. Right-click the file, and choose **Copy as path**. The path is the address of the file inside your computer.
3. Paste it in the chat:

> **You:** My sales are in `C:\data\sales.xlsx`
>
> **Claude:** It is an Excel file with two sheets: Sales and Notes. Which one should I use?
>
> **You:** Sales

Claude looks at how many rows there are, whether any of them is repeated or empty, and which column never repeats. Go on with [step 5](#5-choose-how-to-bring-it-in). Did you say yes to seeing the code, and you only want the report? Then there is nothing left to choose: go to [step 7](#7-read-the-plan-and-build-it).

> **Is “Copy as path” not there?** On Windows 10, hold down the **Shift** key while you right-click.

> **And when my Excel file changes?** Save it, close it and write: “I have changed the Excel file, load it again”.

> **Do you have one file per month?** Say: “I have one per month: sales_january, sales_february…”. If they have the same columns, it reads them together, as one table. You will see it written `sales_*.csv`: the asterisk means “all the ones that start like this”.

> **Are the sales in one file, and the products in another?** Give it both. It is one project, like the café.

> **Is it a big file?** Each table can be up to 100 MB. To start, save only a part of it, such as the last year.

> **Is Claude going to see my data?** It sees the first row, the one with the titles, the counts and the totals. If something fails, the message of the error too. The guide asks it not to read your rows. It is a rule, not a wall: do not open the file in VS Code or drag it to the chat.

#### A database

<!-- pick db -->

<!-- video 1 10:02 -->

It is where a company program keeps its data. You need a connection: its address, and how you sign in. Ask whoever looks after it for these three things, and ask too if you need a [gateway](#3-ask-if-you-need-a-gateway):

- **Server.** The computer where the database lives. *Like the address of a building.*
- **Database.** Its name on that server. *Like the apartment number.*
- **Sign-in.** Your account, or a username and a password. *Like the key.*

Claude asks you for them one at a time:

> **You:** My data is in a SQL Server
>
> **Claude:** I have looked at your connections, and there is none of that type. Let's create it. What is the server called?
>
> **You:** server-cafe
>
> **Claude:** And the database?
>
> **You:** store
>
> **Claude:** How do you sign in to it?
>
> - With my account
> - Username and password
>
> **You:** Username and password

Here you only say how you sign in. The password is not typed in the chat: it is typed in Fabric. Go on with [step 2](#2-create-the-connection-if-you-need-one).

> **Is it not a SQL Server?** The guide can also open Azure SQL, PostgreSQL, MySQL and Oracle. But [I have not tested those](#4-what-i-have-tested-and-what-i-have-not).

#### SharePoint

<!-- pick sharepoint -->

<!-- video 1 12:06 -->

It is the files and the lists that your team shares. A **list** is a table that people fill in on the web. You need a connection: the address of the site, and your account.

1. Open the site in your browser, and copy its address only as far as the name of the site.
2. Paste it in the chat, and say what you want. For a file: its folder, its name and, if it is an Excel file, the sheet. For a list: its name.

| The address | Do you copy it? |
|---|---|
| `https://cafe.sharepoint.com/sites/sales` | ✓ yes |
| `/Shared%20Documents/Forms/AllItems.aspx` | ✗ no |

I have tested the lists. The files, not yet: if you use one, compare the number of rows carefully.

Now create the connection, with your Microsoft account: the steps are in [step 2](#2-create-the-connection-if-you-need-one).

Not sure what the list is called? Once you have the connection, ask Claude to show you the lists on the site:

> **You:** My data is in `https://cafe.sharepoint.com/sites/sales`. Show me the lists on that site
>
> **Claude:** There are three lists: Orders, Products and Tasks. Which one do you want?
>
> **You:** Orders

#### An API

<!-- pick api -->

<!-- video 1 12:35 -->

An API is a service window where one program asks another for data. You need a connection: its address and, if it asks for one, a key. If it is public, Claude creates the connection.

Give Claude the address with no key in it, and say what you want. Sometimes the key is at the end, after something like `api_key=`: take that part out. It is like a password, and it is typed in Fabric, never in the chat.

> **You:** I want the orders from `https://api.cafe.example/v2`
>
> **Claude:** It gives them a hundred at a time. I have found where the next page is, so I will bring them all in.

Notice that: an API does not give you everything at once. It gives you a hundred orders, and tells you where the next hundred are. Those are **pages**. If you stop at the first one, data is missing, and there is no error.

**What to check:** always look at how many rows come in, and whether they are as many as there should be. If some are missing, or if it is a round number, such as 100, it may be only the first page.

If it asks for a key, go on with [step 2](#2-create-the-connection-if-you-need-one). If not, with [step 5](#5-choose-how-to-bring-it-in).

> **Are rows missing, or does Claude ask how your API counts pages?** Look in its documentation: it can count pages (1, 2, 3…), count rows (0, 100, 200…) or give a code for the next one. Tell Claude what it says there, and Claude writes it.

#### A web address

<!-- pick web -->

<!-- video 1 9:26 -->

It can be a link that downloads a CSV, like the ones on public data websites. If it does not ask for a password, you do not need a connection.

1. Right-click the download button, and choose **Copy link address**. In Edge it is called **Copy link**.
2. Try it: paste it in a new tab. The file has to download. If a page that is not the file opens instead, that is not the link.
3. Paste it in the chat:

> **You:** The data is in `https://cafe.example/sales.csv`

Does it ask for a password? Then you need a connection: go on with [step 2](#2-create-the-connection-if-you-need-one). If it does not, a notebook always brings it in, so there is nothing to choose: go on with [step 6](#6-say-where-the-result-goes).

#### A table that is already in Fabric

<!-- pick fabric -->

<!-- video 1 13:13 -->

You do not need a connection.

1. Open its lakehouse in Fabric, and copy the address from the browser.
2. Paste it in the chat, with the name of the table:

> **You:** It is in Fabric: `https://app.fabric.microsoft.com/groups/.../lakehouses/...` The table is called sales
>
> **Claude:** Found. I know how many rows and which columns it has.

Go on with [step 5](#5-choose-how-to-bring-it-in).

#### None of these: I want to practice with a connection

<!-- pick practice -->

<!-- video 1 13:13 -->

Ask for the public source. It is Northwind, a made-up store from Microsoft, with orders, customers and products. It needs no password, so it is the best way to stop being afraid of connections.

To practice, you do not have to go back to stage 1. Paste this in the chat with Claude:

```
/fabric-starter:new-project
```

It goes without your answers, so Claude also asks you the language and what you answered in stage 1. When it asks you where your data is, say:

> **You:** I want to practice with a connection, but I have no database
>
> **Claude:** We can use Northwind, a made-up store. It needs no password, so I can create the connection. Shall I?
>
> **You:** Yes, create it

The type of that connection is OData: a standard way of asking for tables over the web. Then it asks you which tables you want: go on with [number 5 of step 2](#5-go-back-to-the-chat-and-say-done).

### 2. Create the connection, if you need one

<!-- video 1 9:35 -->

A **connection** is an address and a way to sign in, saved together in Fabric. It is like giving a neighbor your address and a key: they let themselves in when needed, without calling you each time. You create it once, and you can use it in other projects.

Is your data in a file, in Fabric or at a web address that does not ask for a password? You do not need one: go to [step 5, “Choose how to bring it in”](#5-choose-how-to-bring-it-in).

#### 1. See if you already have it

*You are in: VS Code · the chat with Claude*

Claude does this: it looks through your connections. If there is one that works, it asks you if it is that one. Say yes, and go to [number 5 of this step](#5-go-back-to-the-chat-and-say-done): Claude looks at what is inside.

#### 2. Say how you sign in

<!-- video 1 10:33 -->

*You are in: VS Code · the chat with Claude*

Claude shows you only the ways that work with your source. In Fabric they have another name:

| You sign in with… | Fabric calls it |
|---|---|
| Your Microsoft account. It works for SharePoint and for many databases | OAuth 2.0, or Organizational account |
| A username and a password | Basic |
| An access key: a long code that the service gives you | Key, or SAS |
| A company app. Whoever manages the permissions gets it ready for you | Service principal |
| Nothing, because the data is public | Anonymous |

With public data, Claude creates the connection: go to number 5 too. With the others, you create it, because they need your account or your password.

#### 3. Ask if you need a gateway

<!-- video 1 11:07 -->

*Only if the server is inside your company*

Fabric is on the internet, and it cannot get into your company's network on its own. You need a gateway.

- **Gateway.** A program, on a computer in your company, that lets the data through to Fabric. *Like the doorman of a building: brings down what you ask for.*

Usually there is one already, and the IT team looks after it. Ask them: “do we have a gateway for Fabric, and can I have permission to use it?”.

#### 4. Create it in Fabric

<!-- video 1 11:34 -->

*You are in: Fabric*

Claude gives you the name, the type and each value. You copy them here:

![A new connection, in five steps. One: the gear, Manage connections and gateways. Two: New, and Cloud. Three: its name, its type, the server and the database. Four: how you sign in, and the password. Five: Create.](../images/create-en.svg)

1. At the top right, click the gear. Then, **Manage connections and gateways**.
2. Click **New** and choose **Cloud**. With a gateway, choose **On-premises** and which one.
3. Write the name that Claude gave you, the type, the server and the database.
4. Choose how you sign in. If it is with your account, click **Edit credentials** and sign in. If it is with a password, you type it here, and only here.
5. Click **Create**.

> **Does the sign-in window not open?** Your browser may be blocking it. Look for a notice in the address bar, and allow pop-ups from that page.

> **Did you type the password in the chat by mistake?** Change it. It is the safest thing to do.

#### 5. Go back to the chat, and say “done”

*You are in: VS Code · the chat with Claude*

> **You:** Done
>
> **Claude:** I have found it. I am going to look at what is inside: it takes about two minutes.
>
> **Claude:** There are four tables: orders, customers, products and invoices. Which ones do you want?
>
> **You:** Orders and products

Choose the table with the amounts, and the ones that give names to things, such as the products.

To look inside, Claude creates a temporary notebook in your workspace, and deletes it at the end. It changes nothing in your source.

**What to check:** Claude tells you the names of your tables. If you see them, the connection works.

> **Not found?** The name of the connection has to be the one that Claude gave you, letter by letter.

> **Does it say that it cannot get in?** Look for the connection in Fabric, in that same list. Open its **Settings**, click **Edit credentials** and type again how you sign in.

### 3. Join several places

<!-- video 1 13:44 -->

*Only if your data is in more than one place*

The sales in a SQL Server, the prices in an Excel file and the products in a SharePoint list. It happens a lot. It is three projects, and one more that joins them:

| Project | Where its data comes from | What it ends up with |
|---|---|---|
| 1. Sales | A SQL Server | `silver.sales` |
| 2. Prices | An Excel file | `silver.prices` |
| 3. Products | A SharePoint list | `silver.products` |
| 4. The one that joins them | The three tables above | The report |

> **You:** The sales are in a SQL Server, the prices in an Excel file and the products in a SharePoint list
>
> **Claude:** That is three places. I suggest one project for each, and another one that joins their tables, already clean. The report comes from that one. Shall we start with the sales?
>
> **You:** Yes

The first three do not need a model or a report: only their silver table, which is already clean. The last one needs no connection, because everything is already in Fabric. Claude asks you which column they share, such as the product number. Do this page once for each project, from [step 1](#1-say-where-your-data-is).

> **Do you want them to load by themselves?** Then go on with each one as far as the pipeline, also without a model or a report. The last one always loads after the others.

### 4. What I have tested, and what I have not

<!-- video 1 14:16 -->

*Only to read*

**Tested from start to finish, in Fabric:**

- CSV, Excel, JSON and Parquet files
- SQL Server, and the SQL database in Fabric
- SharePoint lists
- A CSV on a website, and APIs that answer in JSON or in OData
- Fabric tables

**Ready, but not tested:**

- SharePoint files
- Azure SQL, PostgreSQL, MySQL and Oracle
- Azure storage: Blob Storage and Data Lake

If you use one that I have not tested, compare the number of rows carefully. And if something fails, [tell me](https://github.com/LargoLujan/fabric-starter/issues).

> **Is your source not on the list?** Claude can write the query in Power Query, the data tool of Excel, and it shows it to you before using it. I have not tested that either.

### 5. Choose how to bring it in

<!-- video 1 15:07 -->

*You are in: VS Code · the chat with Claude*

You already know where the data comes from. Now, what brings it into Fabric. It is like moving house: you can carry the boxes yourself, or call a company. The boxes arrive just the same.

- **Notebook.** A page of code. Claude writes it, and you can read it. It is the one in the café. *Like cooking with the recipe in front of you.*
- **Copy job.** A list of tables that are copied just as they are. No code. *Like the list you give to a moving company.*
- **Copy in a pipeline.** The same, as one more step in the pipeline. No code. *Like writing one more task on your list.*
- **Dataflow Gen2.** The Power Query of Excel, inside Fabric. You change your data with buttons. *Like the macro recorder: every click is written down.*

In stage 1 you said whether you want to see the code. With that, Claude suggests one:

> **Claude:** Your data is in a SQL Server, and you would rather not see code. I suggest a Copy job: it copies the tables just as they are. Is that all right?
>
> **You:** Yes

<!-- video 1 17:29 -->

> **Do you want to choose yourself?** Look for your source:
>
> | Your source | What works |
> |---|---|
> | A file, or a table in Fabric | Notebook, or copy in a pipeline |
> | A web address | Notebook |
> | SQL Server, or Azure SQL | All four |
> | Another database | Notebook, or Dataflow Gen2 |
> | SharePoint, or an API | Notebook, or Dataflow Gen2 |
> | A database, and later only what is new | Notebook |
>
> These are the limits of this guide: Fabric allows more. And if several work, look at this:
>
> | Way | Choose it if… | Keep in mind |
> |---|---|---|
> | Notebook | You want to learn, or your source is an API | It is code, although Claude writes it |
> | Copy job | There are many tables, and you do not want code | It brings everything in each time, and it needs another connection |
> | Copy in a pipeline | They are files, and you do not want code. Or you already use pipelines at work | Fifty tables are fifty boxes: a Copy job is better |
> | Dataflow Gen2 | You come from Excel or Power BI | With a lot of data it is usually slower and uses more. It needs another connection |

> **Does it ask for another connection?** The Copy job and the Dataflow Gen2 work with your permission, and Fabric keeps it in one more connection. For the Dataflow, it is the one that lets it write to your lakehouse. Claude gives you the steps, the same as in [step 2](#2-create-the-connection-if-you-need-one). You create it once.

> **What is Spark?** The engine of the notebook: it splits the work between several computers. You will see its name, but you do not have to do anything with it.

### 6. Say where the result goes

<!-- video 1 17:59 -->

*You are in: VS Code · the chat with Claude*

The result is the gold table. Where it goes depends on who uses it. You answered that in stage 1, so Claude already knows:

- **The same lakehouse.** Only for the Power BI report. There is nothing else to look after. *Like your fridge: close at hand.*
- **A warehouse.** For people who look things up with SQL, which is the language for asking tables questions. *Like a library: many people come to look things up.*
- **A SQL database.** For an application, which reads and writes small things all day. *Like the counter of the café.*

It can be a new one, or one that you already have in that workspace. In one that you already have, Claude only adds its table. If there is already one with that name, it stops.

### 7. Read the plan, and build it

*You are in: VS Code · the chat with Claude*

From here it is the same as with the café: the plan, bronze, silver, gold, the model, the report and the pipeline. Follow the steps of stage 2, from [step 3](#3-tell-claude-what-you-want-to-know). With your own data, Claude asks you one more thing:

> **Claude:** Which column never repeats in sales? I think it is invoice_number.
>
> **You:** Yes, that one

It is the **key**: it is how each row is recognized, like the license plate of a car. It has nothing to do with a password. If an order has several lines, its number repeats, and it is not the key. Not sure? Say that there is none.

**What to check:** when you have the report, come back here and look at two numbers. In bronze, the same rows as in your source. And in the report, a total that you already know, such as last month's sales.

### 8. The cheat sheet

<!-- video 1 18:38 -->

*Only to read*

| Your case | What to use |
|---|---|
| Files on your computer | A notebook, without a connection |
| Tables from a SQL Server, without code | A Copy job |
| SharePoint or an API, without code | A Dataflow Gen2 |
| A database, and later only what is new | A notebook |
| A server inside the company | The same, with a gateway |

You have your data in Fabric. In [stage 4](#4-loads-that-run-by-themselves) you go back to the café, to make it load by itself every night. Then do the same with yours.

## 4. Loads that run by themselves

Your project works, but each load brings everything in, and you are the one who starts it. At the end of this stage only what is new comes in, every night, and you get an email if something fails.

Something new arrives → It loads at night → It tells you if it fails

**Before you start,** you need a project that is already built. Here we go on with the café from [stage 2](#2-your-first-project). The first three steps are to understand what you are going to answer. Would you rather do it now? Go to [step 4](#4-ask-it-to-load-only-what-is-new), and come back if you get lost.

> **Do you have little data, and does it come from a connection?** A schedule is enough: go to [step 10](#10-give-it-a-schedule). You do not need to load only what is new.

### 1. Four ways to write to a table

<!-- group Write it the right way -->

<!-- video 2 1:13 -->

*Only to read*

So far, each load brings everything in, from the beginning. It is a **full load**: like photocopying the whole book every day. An **incremental load** brings only what has changed: like photocopying only the new page. It is faster and it costs less, but you have to decide how the new data is written. There are four ways:

- **Overwrite.** It deletes what there was, and writes it all again. Use it only if everything arrives each time: what does not come is lost. *Like a shopping list: you throw the old one away and make another.*
- **Append.** It puts what is new at the end, and does not touch what was there before. *Like a diary: each day you write below.*
- **Update (merge).** It looks for each row: if it is there, it changes it, and if not, it adds it. It is also called upsert. *Like the contacts on your phone: you change the number in their contact.*
- **Keep the history (SCD type 2).** It keeps what is true now, and also what was true before, with its dates. *Like your addresses: the one you have now, and the houses where you used to live.*

To update, you need the **key**: the column that never repeats. It is like the license plate of a car: even if you paint it another color, it is still the same one. In the café, it is the sale number. Without a key, you cannot update.

<!-- video 2 4:06 -->

See it with the café. The next day a file arrives with six new sales, and one from yesterday, corrected: it was 29 croissants, and it is 24.

| Way | The total | What happened |
|---|---|---|
| Update (merge) | 19,004.1 | ✓ each sale counts once |
| Append | 19,067.9 | ✗ the corrected one counts twice |
| Overwrite | 316.0 | ✗ three months are gone |

None of the three gives an error. That is why you always have to check the total. When you update, Claude also shows you these three totals with your own data.

> **Is it worth it?** If your table loads completely in a few minutes, keep it simple: overwriting is easy, and it rarely fails. The café is small, and we do this to learn.

### 2. Do you want to remember how it was?

<!-- video 2 4:40 -->

*Only to read*

On December 2, the café decides that the croissant is not food any more: now it is a pastry. If you only update the row, the croissants of October become pastries too. And the October report, which you had already shown, gives other numbers.

That is what the history is for. The old row is not deleted: it is closed, and a new one opens.

<!-- video 2 5:45 -->

| Product | Category | From | Until | Is it valid today? |
|---|---|---|---|---|
| Croissant | Food | the start | Dec 2 | no |
| Croissant | Pastries | Dec 2 | | yes |

The croissant has two rows, and that is right: they are two points in time of the same product. Each sale looks for the one that was valid on its date. So October stays as it was, and December comes out with the new category. The load writes down the date: it is the day when the change arrives, or the one that your source says.

**Do you need it?** Ask yourself this: when someone looks at last year, do they want to see it as it was then? If so, keep the history. If it makes no difference to you, update, which is simpler.

This change of the croissant is only to understand it: it is not in the test of [step 8](#8-a-new-file-arrives).

> **What does SCD mean?** It stands for “slowly changing dimension”. A **dimension** is a table that describes things: products, customers, stores. Type 1 keeps only what is true now. Type 2 keeps what was true before, too.

### 3. Each layer has its own way

<!-- video 2 6:47 -->

*Only to read*

You do not choose one for the whole project: each layer has its own. This is what Claude suggests for the café. With your own data it can change, and you decide:

| Layer | Way | Why |
|---|---|---|
| Bronze | Append | It keeps everything that arrives, like a diary. If something goes wrong, the rest is made again from here |
| Silver | Update, or keep the history | It has the right row of each thing |
| Gold | Overwrite | It is the answer, and it is small. If it is very big, tell Claude to update only the days that have changed |

<!-- video 2 7:19 -->

And with your own data? Look for your case:

| Your data | The way, in silver |
|---|---|
| A small list that always arrives complete | Overwrite |
| Visits, or readings from a sensor, which never change | Append |
| Orders or sales that get corrected | Update (merge) |
| Customers who move, and you want to remember where they lived | Keep the history (SCD type 2) |
| A table without a key | Overwrite, if it arrives complete. Append, only if its rows never change |

### 4. Ask it to load only what is new

<!-- group Load only what is new -->

<!-- video 2 7:57 -->

*You are in: VS Code · the chat with Claude*

Did you close the window? [Go back to your folder and your chat](#when-you-come-back-another-day). Then paste this command. If Claude does not ask you which project, say it yourself: “with Coffee sales”.

```
/fabric-starter:new-data
```

> **Claude:** Which project should I use?
>
> **You:** Coffee sales
>
> **Claude:** I have looked at your tables. sales has a key: sale_id. products too: product_id. I have a few questions, one at a time.

There are three questions: what is new, whether it can change and whether it can be deleted. What you already answered in stage 1, it does not ask again.

> **Have you just built the café, and are you still in the same chat?** You do not need the command. Write: “go on with the next step”.

> **Did you choose the Copy job to bring the data in?** Then this command does not work for you. With a Copy job, loading only what is new is set in its page in Fabric.

### 5. Answer: what is new?

<!-- video 2 8:40 -->

*You are in: VS Code · the chat with Claude*

> **Claude:** Does each sales file that arrives bring only what is new or corrected, or everything again?
>
> **You:** Only what is new or corrected

With files it is easy: what is new is each file that arrives, and it does not read again the ones it has already read. With other sources it needs a clue:

| Your source | How it knows what is new |
|---|---|
| Files | Each file that arrives |
| A database, an API or a Fabric table | A column that always goes up, such as the date of the last change. A notebook has to bring the data in |
| None of that | It reads everything each time, and compares. With small tables, that is fine |

<!-- video 2 9:07 -->

> **Does your data come from a database?** At the end, the load writes down the last date that it has read. That is the **watermark**, and it is like a bookmark in a book: next time it goes on from there. Look for a column called “modified date”, or something like it. Better if it has the time.
>
> <!-- video 2 9:36 -->
>
> **Be careful:** do not use the order number. It looks like a good idea, because it always goes up, but it only goes up with new orders. If someone corrects order 101 today, its number is still 101, and the load does not look at it. Do you only have the number? Tell Claude: reading everything is better than losing changes.

> **Is your source an API?** Many let you ask only for what has changed since a date. It is in their documentation, with a name such as `updated_since`. Tell Claude what it says there, and Claude puts the last date in each load. If your API does not have it, it brings in everything and keeps only what is new.

### 6. Answer: can it change, or be deleted?

<!-- video 2 10:35 -->

*You are in: VS Code · the chat with Claude*

> **Claude:** You said that your data changes, and that you want to remember what it was like. I suggest this:
>
> - sales: the latest version of each sale
> - products: every version, with its dates
>
> Is this right?
>
> **You:** Yes
>
> **Claude:** Can rows be deleted in the source?
>
> **You:** No

> **Does it ask you, and not suggest it?** That is because you gave another answer in stage 1. Say that your data changes, and that you want to remember what it was like.

<!-- video 2 11:00 -->

In the café, nothing is deleted. With your own data, think about it, because a missing row does not warn you:

| How the data arrives | What happens with a deleted row |
|---|---|
| Only what is new | It is not seen. With a database that still has the old data, [load it all again](#9-load-it-twice-without-fear) now and then |
| Everything, each time | If you answer that rows can be deleted, it is deleted from your table too. If you answer no, it stays |
| With a column that says which ones are canceled | That column is used. It is the best one: tell Claude which one it is. It understands “yes”, “1”, “x”, “canceled”, “voided” or “deleted”. Not other words |

With history nothing is deleted: if Claude sees the delete, it closes the last version, and you know that it existed. If only what is new arrives, it never sees it: there you need that column.

### 7. Read the load plan, and say yes

<!-- video 2 11:41 -->

*You are in: VS Code · the chat with Claude*

If it asks you how to write gold, answer “overwrite”. Then it shows you another plan, with one row for each table:

| Table | What is new | Bronze | Silver | Deleted rows |
|---|---|---|---|---|
| sales | Each file that arrives | Append | Update by `sale_id` (merge) | Not seen |
| products | Each file that arrives | Append | Keep the history (SCD type 2) | Not seen |

Below, it says what it does with gold: overwrite it, but only when silver has changed.

> **Claude:** This is the plan. Nothing has changed yet. Shall I apply it?
>
> **You:** Yes, apply it

With your yes, it writes the notebooks again and does the first load, which is a full one. From then on, only what is new comes in.

**What to check:** the total is still 18,751.9. Nothing new has arrived yet.

### 8. A new file arrives

<!-- video 2 12:15 -->

*You are in: VS Code · the chat with Claude*

The café comes with the file of the next day, so that you can try it. Ask for it:

> **You:** Do the second day
>
> **Claude:** I have uploaded the file of the second day, with **7** rows. It is not loaded yet: now I start the load.
>
> **Claude:** It is loaded:
>
> - Bronze: **7** rows added
> - Silver: **6** added, **1** changed and **0** deleted
> - Gold: the total is **19,004.1**

Uploading is not loading. The file waits in a folder of your lakehouse until the next load.

**What to check:** 19,004.1 in silver, in gold and in the report. It is the right total from [step 1](#1-four-ways-to-write-to-a-table). Claude also shows you the other two, so that you can compare.

> **And with your own data?** Write “a sales file has arrived”, and paste its path.

### 9. Load it twice, without fear

<!-- video 2 12:49 -->

*You are in: VS Code · the chat with Claude*

> **You:** Run the load again
>
> **Claude:** There is nothing new. Silver and gold stay as they were.

The file has already been read, so it does not come in again. This is called **idempotent**: doing it twice gives the same result as doing it once. It is like the button of an elevator.

<!-- video 2 13:12 -->

And if one day the numbers do not match, or your source has changed a lot? Load everything again, like the first day:

> **You:** Do it all again, from the beginning
>
> **Claude:** I will rebuild silver and gold from all the files that bronze kept. It takes longer than a normal load. Shall I?
>
> **You:** Yes

**What to check:** both ways, the total is still 19,004.1.

**Be careful:** never delete bronze. With files, if your plan says “append” for bronze, everything that has arrived is there: that is what lets you rebuild the rest, the history too.

**Does your data come from a database?** There, loading everything again rebuilds bronze too, with what the source has today. What is no longer there is lost, except in the tables that keep the history. If your database deletes the old data, do not do it. With an API, SharePoint or a Fabric table, it is the same.

> **Can it be done from Fabric?** Yes. The pipeline has a switch called `full`. On (`true`), it loads everything. Normally it is off (`false`).

### 10. Give it a schedule

<!-- group Let it run by itself -->

<!-- video 2 13:51 -->

*You are in: VS Code · the chat with Claude*

So far, you are the one who starts the load. Give it an alarm clock:

> **You:** I want it to load by itself every night
>
> **Claude:** I suggest that Fabric runs the pipeline every day at 03:00. Shall I schedule it?
>
> **You:** Yes, at 03:00
>
> **Claude:** Scheduled: every day at 03:00.

It works with your computer off: Fabric does the work, not your laptop. You can also ask for it with its command:

```
/fabric-starter:table-care
```

**Is your data in files?** The schedule does not look for them on your computer. Each afternoon, tell Claude “upload today's file”, and paste its path. At night it loads. If your data comes from a connection, you do not have to do anything.

**What to check:** tomorrow, the total is still 19,004.1. That is normal: the café has no more files to come. Do you want to know if it loaded? [Ask Claude](#12-if-it-fails-ask-why).

<!-- video 2 14:33 -->

**How often?** As often as your source changes. Each load uses **capacity**, the power of Fabric that your company pays for, and loading more than that is a waste of money.

| Your source changes… | Load it |
|---|---|
| Once a day | Every night |
| All day, and people look at it often | Every few hours |
| Once a week | Once a week |
| All day, and you need it in minutes, or right away | With [stage 5](#5-live-data) |

<!-- video 2 15:08 -->

A schedule has four surprises. It is better to know them today:

1. **It runs with your account.** If you leave, or your password changes, it can stop working.
2. **It has an end date.** One year, if you do not say another. Write it down in your calendar.
3. **It expires if you do not sign in.** It happens when you go 90 days without opening Fabric.
4. **If it fails, nobody tells you.** Until you set it up: it is the next step.

### 11. Ask for an email if it fails

<!-- video 2 15:38 -->

*You are in: Fabric*

Only you can do this step, and it takes a minute. Claude gives you the link to the pipeline.

![The email that tells you about a failure, in three steps. One: Schedule, at the top of the pipeline. Two: Failure notifications, with who gets the email. Three: Save.](../images/email-en.svg)

1. Open the pipeline and click **Schedule**. It is at the top, in the **Home** tab.
2. In **Failure notifications**, write who gets the email: you, and somebody else, in case you are on vacation. They have to be people or groups that are already in your organization.
3. Click **Save**.

It only tells you about the scheduled loads. Not about the ones you start by hand.

### 12. If it fails, ask why

<!-- video 2 16:05 -->

*You are in: VS Code · the chat with Claude*

One day you get the email. Do not worry: it happens to everyone. Open VS Code, click **Claude Code** and ask:

> **You:** Has the load of Coffee sales failed?
>
> **Claude:** The pipeline has run 14 times, and it has failed once. It is failing now. The reason: the Fabric capacity was full. There was no room for this load.
>
> Tell whoever manages the capacity. When there is room, I will run the load again.

It tells you what fails, why and who can fix it. If it does not know the reason, the guide asks it to say so, and not to make one up.

<!-- video 2 16:34 -->

It is nearly always one of these four:

| What happened | What to do |
|---|---|
| The connection has expired | In Fabric, click the gear, and **Manage connections and gateways**. Look for the connection, open its **Settings**, click **Edit credentials** and sign in again |
| The source has changed, for example a column with another name | The plan has to change. Ask Claude to do it |
| The capacity is full, or paused | Talk to whoever manages it, and try later |
| The database is off, or the gateway | Ask for it to be turned on |

> **Has it failed many times in a row?** Fabric turns the schedule off. When you have fixed it, tell Claude to turn it on again.

### 13. Look after the tables

<!-- video 2 17:07 -->

*You are in: VS Code · the chat with Claude*

The months go by, and the report gets slower. On the inside, a Fabric table is a folder with files, and each load leaves a few more. It is like a storage room: every day you put in one small box, and in the end you cannot find anything. Nothing breaks, but opening a thousand small files takes longer than opening a big one.

<!-- video 2 17:30 -->

There are three remedies. The names look scary, but they are simple:

- **OPTIMIZE.** It joins many small files into a few big ones. It changes no row. *Like going from a thousand small boxes to ten big ones.*
- **VACUUM.** It deletes the old files that nobody uses any more. It cannot be undone, and that is why it keeps at least seven days. *Like emptying the trash.*
- **V-Order.** It arranges the files the way Power BI reads them best. It goes in gold. *Like clothes, folded and sorted by color.*

<!-- video 2 18:01 -->

Claude does them, with the same command as the schedule, `/fabric-starter:table-care`, or if you ask for it:

> **You:** Two months have passed, and it is slow. Can you look at the tables?
>
> **Claude:** Yes, now they need it. This is the plan: join the files of silver.sales, and keep seven days. Shall I?
>
> **You:** Yes, and do it every Sunday

With your yes, it adds a notebook to your project: it is the one that looks after the tables. Once a week, at night, is enough.

With a project that you have just built, it will normally tell you that it is not needed yet. Ask again in a few weeks.

**What to check:** Claude gives you the numbers from before and after. There are fewer files, and the rows are the same.

> **Does your result go to a warehouse, or to a SQL database?** They look after themselves.

### 14. Stop the schedule, or delete it all

<!-- video 2 18:32 -->

*You are in: VS Code · the chat with Claude*

Do you like it as it is? Do nothing: it goes on loading every night. If you no longer want it to load by itself, write:

> **You:** Stop the schedule
>
> **Claude:** Stopped. The tables and the report are still there.

Are you going to do [stage 5](#5-live-data)? Do not delete the café yet: you go on with it there.

Are you done, and was it only a test? Write: “delete everything”. The guide asks Claude to show you the list of what it created, and to wait for your yes. It is a rule, not a wall: read the list before you answer. Claude deletes only its own things: it does not touch what you already had. And if you created a connection yourself, that one stays.

**Be careful:** its things go with everything inside them. Did you keep anything of your own in that lakehouse? Take it out first. After that, do not count on getting it back.

### 15. The cheat sheet

<!-- video 2 19:01 -->

*Only to read*

| You want to… | Say it in your own words | Or with the command |
|---|---|---|
| Start a project | “I want a report with the data in my SQL Server” | `/fabric-starter:new-project` |
| Load only what is new | “Load only what is new” | `/fabric-starter:new-data` |
| Give it a schedule | “Make it load by itself every night” | `/fabric-starter:table-care` |
| Know what has failed | “Has the load failed?” | `/fabric-starter:table-care` |
| Make it faster | “It is slow” | `/fabric-starter:table-care` |

Forgotten the commands? Say it in your own words. It understands you too.

And if your data never stops arriving, and you need it in minutes? Go on with [stage 5](#5-live-data).

## 5. Live data

Sales, orders, sensors: some data arrives at all hours. Here you collect it as it arrives, without changing the usual load.

The register → A sale → Bronze → Silver → Gold

**Before you start,** you need a project that is already built, such as the café from [stage 2](#2-your-first-project). The first three steps help you decide. Do you already know? Go to [step 4](#4-ask-to-see-the-sales-live).

### 1. Do you really need it?

<!-- group Decide if you need it -->

<!-- video 3 1:21 -->

*Only to read*

The first question is how long you can wait to see new data:

- **Whenever you want.** You load it yourself, by hand. *Like the mailbox: you look when you feel like it.*
- **Every day, or every few hours.** It is the usual load, with its schedule. *Like the newspaper: it is there when you get up.*
- **Every few minutes.** It takes what has arrived, and goes. *Like the bus: it picks up whoever is waiting.*
- **Live.** You see it as it happens. *Like a game on TV.*

For the first two, [stage 4](#4-loads-that-run-by-themselves) is enough. The other two are **streaming**, and they are what you build here.

<!-- video 3 1:43 -->

Wanting it live is not the same as needing it. What would you do differently with a number from a minute ago? If you see that the croissants are running out and you bake more, something changes. If you are going to look at it tomorrow in a meeting, it does not: stay with the usual load, which is simpler and cheaper.

<!-- video 3 2:03 -->

Cheaper, because what is live uses **capacity**: the computing power that you have in Fabric. It is like the power in your home: plug in everything at once, and the breaker trips. Here the lights do not go out: Fabric gets slower, or does not accept the next thing that you ask for.

**Do you have a new paid capacity?** It comes with *Capacity overage* turned on: what goes over is charged at three times the price, up to a limit. You can turn it off in the settings of the capacity.

### 2. Three words you will see

<!-- video 3 2:32 -->

*Only to read*

- **Event.** Something that happened, with its time. Here, each sale. *Like a receipt.*
- **Streaming.** Working on the events as they arrive. *Like a conveyor belt that never stops.*
- **Micro-batch.** Taking together what has arrived since the last time. *Like the bus.*

### 3. The three ways in

<!-- video 3 2:54 -->

*Only to read*

The sales can get to your tables in three ways. They are built with these pieces:

- **Spark.** The engine of the notebook. It looks for what is new, works on it and notes how far it has read. *Like reading a book with a bookmark.*
- **Eventstream.** The front door. It receives the sales one by one, and leaves them in a table, without code. *Like the front desk of a hotel: there is always somebody.*
- **Eventhouse.** A database made for events. It answers quickly, even with millions of them. *Like asking for the score of a game: you get the current score.*

#### 1. Files and Spark

<!-- video 3 3:26 -->

Something leaves files → Notebook with Spark → Your tables

It is the best one to learn, and the one in the example. It works if a program can leave files in a folder of your lakehouse, or if you send them yourself. With the notebook off, it uses nothing. And it loses nothing that arrives whole: a broken line is set aside.

#### 2. Eventstream and Spark

<!-- video 3 4:15 -->

Your application → Eventstream → Notebook with Spark → Your tables

It is for when an application, such as the program of the register, sends each sale right away, and you want the tables in your lakehouse. It uses capacity while sales come in, and for up to two hours after. Also while the notebook is on. And what arrives badly written can be lost: you see it in [step 11](#11-connect-your-application).

#### 3. Eventstream and Eventhouse

<!-- video 3 5:06 -->

Your application → Eventstream → Eventhouse

It is for seeing it live, and asking many questions about the last few minutes. There is no notebook: the Eventhouse cleans and adds up by itself. It uses capacity while sales come in, and for up to two hours after. Also while somebody asks. Then it stops by itself. Do not leave a report open that refreshes on its own: it asks non-stop.

#### Which one do I choose?

<!-- video 3 5:35 -->

| Your case | Your way in |
|---|---|
| You are learning, or something leaves files | 1. Files and Spark |
| An application sends each sale, and you want the tables in your lakehouse | 2. Eventstream and Spark |
| You are going to ask many questions about the last few minutes | 3. Eventstream and Eventhouse |
| A sale that arrives late must always be added up | 3. Eventstream and Eventhouse |

Take your time to choose: in that project you cannot change it later. If in doubt, start with the files. The steps that follow are with files, and with the example of the café.

### 4. Ask to see the sales live

<!-- group Build it with the café -->

<!-- video 3 6:10 -->

*You are in: VS Code · the chat with Claude*

Open your folder and your chat, [as always](#when-you-come-back-another-day). Write it in your own words, or paste the command:

```
/fabric-starter:live-data
```

> **You:** I want to see the sales live
>
> **Claude:** Which project should I use?
>
> **You:** Coffee sales

> **Are you starting a project from scratch?** In stage 1, answer that you can wait “A few minutes”. When the pipeline is done, Claude goes on with this. If you also asked to load only what is new, that comes first.

### 5. Answer its questions

<!-- video 3 6:38 -->

*You are in: VS Code · the chat with Claude*

They come one at a time. With the example, answer like this:

> **Claude:** How soon do you need to see a new sale?
>
> **You:** Every few minutes
>
> **Claude:** Do you have a file with some sales, as they will arrive?
>
> **You:** Use the one in the example
>
> **Claude:** I looked at the file: 8 sales. When it happened: Moment. What never repeats: SaleId. Windows of how many minutes, and how late can a sale arrive? I suggest 5, and 10.
>
> **You:** Fine
>
> **Claude:** How do the sales arrive?
>
> **You:** Files in a folder
>
> **Claude:** Should I keep them first just as they come, or clean them directly?
>
> **You:** As they come, and then clean

It may ask you fewer questions: what it already knows, it suggests. With your own data, this is what is behind each question:

| It asks you about… | What it means |
|---|---|
| A sample file | Some sales like the ones that are going to arrive. Better if your application writes them: that shows how it writes the time and the decimals |
| When it happened | The time of the sale, not the time when it arrives |
| What never repeats | The sale number. If one arrives twice, it counts once |
| The windows | A **window** is a stretch of time that is added up on its own: from 9:00 to 9:05, one. Like counting the register every five minutes |
| The wait | The minutes that it waits for a late sale. After that the window closes, and its total no longer changes. If you wait longer, more of them get in, but it closes later |
| How they arrive | It is one of the three ways in |
| Whether to keep them as they come | Say yes. It is like keeping the receipt: if you see a mistake tomorrow, you go back to the original |

> **Do you want to try another way in?** Make another practice project, and choose that one. You do not need an application: Claude sends the sales of the example.

### 6. Read the plan, and set it up live

<!-- video 3 8:19 -->

*You are in: VS Code · the chat with Claude*

It has not created anything yet. It shows you this:

| Step | What it does | Name |
|---|---|---|
| 1. Bronze | Keeps each sale as it came | `bronze.live_sales` |
| 2. Silver | Each sale, only once | `silver.live_sales` |
| 3. Gold | Adds up each window of 5 minutes, by category | `gold.live_sales_windows` |
| 4. Spark | The notebook that does it | `coffee_sales_4_live` |

Below the table it tells you something important: the usual load, its tables and its report do not change.

> **Claude:** This is the plan. Shall I build it?
>
> **You:** Yes, it is right. Go ahead
>
> **Claude:** Done. I have uploaded the notebook, sent the first file and caught up:
>
> - Bronze: **8** sales
> - Silver: **8**, none repeated
> - Gold: **32.1**, in three windows

<!-- video 3 8:41 -->

**What to check:** 8, 8 and 32.1. The three windows add up 9.2 + 10.5 + 12.4.

**Be careful:** what goes in, stays. In your own project, use real sales, not made-up ones.

> **Did you choose an Eventhouse?** The plan says how long it keeps the sales: one year, and then they are deleted by themselves. Do you want more, or less? Tell Claude, now or later on.

### 7. Send more sales, and catch up

<!-- video 3 9:03 -->

*You are in: VS Code · the chat with Claude*

> **You:** Send the next sales from the example
>
> **Claude:** Sent. They are in the folder, not loaded yet.
>
> **You:** Catch up
>
> **Claude:** Up to date, and off. With the **8** from before, **12** sales have arrived: **11** different ones, and **1** repeated, because the register sent it twice. Total: **51.6**

Sending is not loading. It is like mailing a letter: somebody still has to open the mailbox. With “catch up”, the notebook turns on, reads what is new and turns off.

How does it know what is new? With the **checkpoint**, its bookmark. It repeats nothing, and it skips nothing. Never delete it.

**What to check:** 51.6. Do it one at a time: send once, and catch up. The four sales that are left are for [step 9](#9-a-sale-arrives-late).

> **And with your own files?** Write “send this file”, and paste its path.

> **Does a program leave them?** It has to leave them in the folder `Files/landing/live` of your lakehouse: in [JSON](#2-send-each-sale-as-json), one sale in each line, and each file with a new name. While it uploads one, its name has to start with `_`; when it finishes, it takes that off. That way nobody reads half a file.

### 8. Turn it on for a while

<!-- video 3 9:25 -->

*You are in: VS Code · the chat with Claude*

With the example you do not need it: it is so that you know that it exists. You can leave it on, and what you send goes in by itself:

> **You:** Turn it on for five minutes
>
> **Claude:** While it is on, it uses capacity, even if nothing arrives. Should I turn it on?
>
> **You:** Yes
>
> **Claude:** It is on. It turns off by itself in five minutes.

It takes about one minute to start. Then it looks every ten seconds to see if there is something new. It turns off by itself at the end, or earlier if nothing arrives: one hour, at most. Have you seen enough? Write: “turn it off”.

> **Do you use an Eventhouse?** This step does not exist: there is no notebook to turn on.

### 9. A sale arrives late

<!-- group What always happens -->

<!-- video 3 10:01 -->

*You are in: VS Code · the chat with Claude*

The register lost its connection for a while, and a sale from 9:03 is going to arrive late. Will it be added up? This is how Spark decides:

![A timeline from 9:00 to 9:20. The newest event is from 9:16. Minus ten minutes, the watermark is at 9:06, and the window from 9:00 to 9:05 is closed. A sale from 9:03 arrives: it is saved in silver, and gold does not add it up.](../images/window-en.svg)

It does not look at the clock on the wall: it looks at the time of the sales. Of the ones it already has, the newest is from 9:16. It takes away the ten minutes of wait, and that leaves 9:06. That is the **watermark**. The window from 9:00 to 9:05 ended before that, so it is closed.

> **Did “watermark” mean something else before?** In stage 4, with a database, it said how far you had read. Here, it says which windows close.

<!-- video 3 10:31 -->

Now send it, and check:

> **You:** Send the next sales, and catch up
>
> **Claude:** **4** more have arrived. One came without a time, and I have set it aside. Another one is from 9:03, and its window was already closed: it is in silver, but gold does not add it up. Total: **61.8**

It is not a mistake. With an Eventhouse, that sale is added up:

| With… | Total | Why |
|---|---|---|
| The notebook | 61.8 | It writes the total and, once the window is closed, it leaves it alone. Like pasting only the values in Excel |
| An Eventhouse | 76.8 | It adds up again each time you ask. Like keeping the formula |

The difference is 15.0: exactly what that sale is worth.

<!-- video 3 10:57 -->

Do you want it in with the notebook too? Write: “do the live data again, from the beginning”. When it reads everything together, the late one can get in.

### 10. Count what has arrived

<!-- video 3 11:23 -->

*You are in: VS Code · the chat with Claude*

Claude gives you this count each time it catches up. Do you want to see it again? Ask: “how is the live data going?”.

| Sales | How many |
|---|---|
| Have arrived, in three batches: 8, 4 and 4 | 16 |
| Are in silver | 14 |
| Repeated: it counts only once | 1 |
| Set aside: it had no time | 1 |

The one without a time is not thrown away: it stays in bronze, set aside.

**What to check:** 16 = 14 + 1 + 1. If something does not match, Claude tells you.

### 11. Connect your application

<!-- group With Eventstream and Eventhouse -->

<!-- video 3 12:00 -->

*Only with Eventstream*

In ways 2 and 3, your application sends the sales. Do you use files? Go to [step 13](#13-have-it-catch-up-by-itself). Not a programmer? Do this step with whoever looks after the application.

#### 1. Copy the address and the key

*You are in: Fabric*

1. In the chat, ask “how is the live data going?”, and open the link to the Eventstream.
2. Click the source, which is called **app**. It is the box on the left of the drawing.
3. Below, in **Details**, open the **Event Hub** tab, and in it the page of the SAS key.
4. Copy the **connection string** of the primary key into your application. It has the address and the key together.

**Be careful:** that key is a password. Do not paste it in the chat: whoever has it can send sales.

#### 2. Send each sale as JSON

<!-- video 3 12:25 -->

*You are in: your application*

JSON is a way of writing data: each name, with its value, like a form that is filled in. The names are the ones in your sample file:

```json
{
  "SaleId": "1016",
  "Moment": "2026-12-01 09:21:00",
  "ProductId": "1",
  "Units": "2",
  "Price": "1.5"
}
```

Write the time and the decimals in the same way as in that file: `1.5`, and not `1,5`. If not, the sale may be set aside, or add up wrong.

**What to check:** in the chat, write “catch up”, and Claude tells you how many sales have come in. Compare them with the ones that you send: what is not JSON is lost, without a warning.

> **Why are the numbers in quotes?** In bronze everything comes in as text, so that no sale is lost because of a strange value. In silver, the “2” becomes a number again.

#### 3. Close the door, and open it

<!-- video 3 12:58 -->

*You are in: VS Code · the chat with Claude*

To stop for a while, write “pause the Eventstream”. It takes from one to three minutes. What your application sends waits in line, for one day at most: anything older is lost. To go on, write “resume it”.

**Be careful:** while it is paused, it still uses capacity if your application goes on sending. To use nothing, stop your application too.

### 12. Look at the queries of the Eventhouse

<!-- video 3 13:19 -->

*Only with Eventhouse*

In way 3 there is no notebook. Three pieces clean and add up, and Claude creates them:

- **Update policy.** A rule that cleans each sale as it comes in. *Like washing the vegetables as soon as they arrive.*
- **Materialized view.** It keeps each sale only once. *Like “Remove Duplicates” in Excel, always up to date.*
- **Function.** It is gold: a query with a name, which adds up when you look. *Like an Excel formula.*

<!-- video 3 13:49 -->

To see them, in Fabric:

1. In the chat, ask “how is the live data going?”, and open the link to the queries.
2. Each tab is a query that is ready to run. Choose one, and click **Run**.
3. Have a few minutes gone by? Click it again, and they are up to date.

| Tab | What it shows |
|---|---|
| Last events | The last twenty sales to arrive |
| Set aside | The ones that could not be read: when, why and where from |
| Windows | The total of every five minutes, added up right now |
| Chart | How many sales there are in each window |

There are two more, if you are curious: **Sliding window** and **Where the space goes**.

They are written in **KQL**, the language of the Eventhouses. You read it from top to bottom, and the bar `|` means “and then”.

<!-- video 3 14:40 -->

> **How long are the sales kept?** One year, and then they are deleted by themselves: that is the **retention**. The ones from the last month are closer at hand, to answer quickly: that is the **cache**. Both numbers are in [the plan](#6-read-the-plan-and-set-it-up-live): if you want others, tell Claude.

> **Where does the category come from?** It does not come in the sale: it is in the products table of your lakehouse. An **external table** looks at it there, without copying it. It is like looking in the fridge without taking anything out.

### 13. Have it catch up by itself

<!-- group Everyday use -->

<!-- video 3 15:19 -->

*You are in: VS Code · the chat with Claude*

With the example there is no need: all its sales have arrived. With yours, ask for it like this:

> **You:** Have the live data catch up every ten minutes
>
> **Claude:** I suggest scheduling the notebook every 10 minutes. Each time it turns on, takes what has arrived and turns off. Shall I?
>
> **You:** Yes

Ten minutes is the minimum in this guide. If a load takes longer, space them out more. And [ask for an email if it fails](#11-ask-for-an-email-if-it-fails), as in stage 4, but on the page of that notebook: the email of the pipeline does not cover the live data. With an Eventhouse you do not need a schedule: it is always up to date.

> **And on, all day?** The guide avoids it on purpose: it always uses capacity, and somebody has to watch it. For that, Microsoft recommends another piece, the **Spark job definition**: with retries turned on, it starts again by itself if it fails. The guide does not build it.

### 14. See the result

<!-- video 3 15:51 -->

*You are in: Fabric*

Your report goes on with the usual load. The live data has its own tables, and if something fails there, your morning report is still fine.

| With… | Where you see it |
|---|---|
| The notebook | In your lakehouse: **Tables**, **gold** and `live_sales_windows` |
| An Eventhouse | In its queries, by clicking **Run** |

> **Do you want a screen that moves by itself?** The guide does not make it. You can make a new report yourself, and turn on its **Page refresh**: Microsoft explains [how to do it](https://learn.microsoft.com/power-bi/create-reports/desktop-automatic-page-refresh). While it is open, it asks non-stop, and uses capacity.

### 15. If it stops, or if you want to delete it

<!-- video 3 16:18 -->

*You are in: VS Code · the chat with Claude*

> **You:** How is the live data going?
>
> **Claude:** It is off. The last time, it did not finish.
>
> **You:** Catch up again
>
> **Claude:** Up to date. I went on from where I was.

The checkpoint knows where it was: nothing is repeated, and nothing is lost.

Want to stop using capacity? Write “stop the schedule of the live data”. With an Eventstream, pause it, and stop your application.

**Be careful:** the live data cannot be deleted separately. With “delete everything” the whole project goes: the report, the lakehouse and, if you have one, the Eventhouse, with everything inside them. The guide asks Claude to show you the list first, and to wait for your yes. After that, do not count on getting it back.

### 16. The cheat sheet

<!-- video 3 16:47 -->

*Only to read*

| Your case | What to use |
|---|---|
| Once a day is enough | The usual load, from [stage 4](#4-loads-that-run-by-themselves) |
| I want it every few minutes, and I have files | Files and Spark, with a schedule |
| An application sends, and I want the tables in the lakehouse | Eventstream and Spark |
| Live, with many questions | Eventstream and Eventhouse |
| They arrive late, and must always be added up | Eventstream and Eventhouse |
| The notebook, on all day | A Spark job definition |

All three ways in have been tested with the example of the café.

You have made it all the way: bringing the data in, having it load by itself, and seeing it live. Coming soon, two more topics: **governance**, which is who can see each piece of data and where it comes from, and **CI/CD**, which is moving your changes from test to production without breaking anything.

## Help

Look here for what you need. You do not have to read all of it.

### If something fails

First of all, ask Claude: “what happened?”. It reads the message, and tells you the reason and what you can do. If it does not know, the guide asks it to say so.

#### When you install

| You see | What to do |
|---|---|
| The terminal does not know `claude`, `git` or `python` | Close VS Code completely and open it again. If nothing changes, do [step 2](#2-install-what-you-are-missing) again |
| The terminal does not know `fab` | Paste `python -m pip install ms-fabric-cli`, and close and open VS Code |
| `Command 'git' not found` when you install the guide | Git is missing. Paste `winget install Git.Git`, close and open VS Code, and install the guide again |
| You type `/` in the chat, and the commands of the guide are not there | The guide is not installed. [Install it](#5-install-the-guide-and-sign-in-to-fabric), and then close VS Code and open it |
| `openpyxl` or `pyarrow` is missing | It is to read an Excel or a Parquet file. Claude gives you a line: paste it in the terminal |

#### When you build or load

| You see | What to do |
|---|---|
| Fabric does not accept your sign-in | Paste `fab auth login` in the terminal, and repeat the step |
| There is no connection to Fabric | Nothing is lost. When the network is back, ask for the same step again |
| The workspace has no capacity | Start the free trial, or assign a capacity in the workspace settings |
| `NOT FINISHED YET` | That is normal: Fabric is taking longer. Claude repeats the same step, and goes on from where it was |
| Claude stops, and talks about a `limit` | You have reached the limit of your Claude plan. You have not broken anything. Wait until the time that it says, and write: “check how the project is, and go on”. If it asks whether you want to pay for more, you can say no |
| The window was closed, or the computer was turned off, halfway through a step | Nothing is created twice. Write: “check how the project is, and go on” |
| You changed the report or the model in Fabric, and Claude stops | Nothing is lost. It asks whether you keep yours or it writes it again. If you changed a notebook, it keeps it and goes on: it asks only if it has to write it again |
| It does not find the table | Check the name. Claude tells you which ones there are |

#### With a connection

| You see | What to do |
|---|---|
| Fabric cannot get in | Look for the connection where [you created it](#4-create-it-in-fabric). Open its **Settings**, click **Edit credentials** and sign in again |
| The query stops after a few minutes | Each query has about four minutes, and three if it goes through a gateway. Choose a smaller table, or tell Claude to bring in fewer rows, such as the ones from the last year |
| The capacity is full, or paused | Talk to whoever manages it, and try later |

Still not working? [Tell me](https://github.com/LargoLujan/fabric-starter/issues), with the message that you see and without any of your data.

### What to say to Claude

Type `/` in the chat, and it shows you the four commands of the guide:

| Command | What it is for |
|---|---|
| `/fabric-starter:new-project` | Starting a project |
| `/fabric-starter:new-data` | Loading only what is new |
| `/fabric-starter:table-care` | Giving it a schedule, looking after the tables and knowing what has failed |
| `/fabric-starter:live-data` | Seeing the data live |

You do not have to learn them. It understands your own words too:

#### While you build it

| You want to… | Write |
|---|---|
| Go to the next step | “go on” |
| Say that you have created the connection | “done” |
| See the lists of a SharePoint site | “show me the lists on that site” |
| Understand a piece | “explain what the silver notebook does” |
| Come back another day, in a new chat | “go on with my project Coffee sales” |

#### With the loads

| You want to… | Write |
|---|---|
| Go on with the loads, right after you build the project | “go on with the next step” |
| Try it with the café | “do the second day” |
| Load a new file | “a sales file has arrived”, and its path |
| Leave it uploaded for the night | “upload today's file”, and its path |
| Do it again, if the numbers do not match. With a database, [look at this first](#9-load-it-twice-without-fear) | “do it all again, from the beginning” |
| Give it a schedule | “make it load by itself every night” |
| Know what happened | “has the load of Coffee sales failed?” |
| Look after the tables | “see if the tables need care”, and “do it every Sunday” |
| Stop the schedule | “stop the schedule”, and say which one if you have several |
| Delete it all, with [everything inside](#change-it-or-delete-it) | “delete everything” |

#### Live

| You want to… | Write |
|---|---|
| Start | “I want to see the sales live” |
| Send sales of the café | “send the next sales from the example” |
| Send a file of yours | “send this file”, and its path |
| Take what has arrived | “catch up” |
| Leave it on for a while | “turn it on for five minutes” |
| Stop | “turn it off” |
| Make it automatic | “have the live data catch up every ten minutes” |
| Stop that schedule | “stop the schedule of the live data” |
| Know how it is, and its links | “how is the live data going?” |
| Close the way in, and open it | “pause the Eventstream”, and “resume it” |
| Add up the ones that arrived late, too | “do the live data again, from the beginning” |

### The words

In alphabetical order. The ones with a link are explained with an example.

| Word | What it is |
|---|---|
| [API](#an-api) | A service window where one program asks another for data |
| [Bronze, silver and gold](#2-the-three-layers-bronze-silver-and-gold) | The three layers: what arrives, the same but clean, and the answer added up. Also called the medallion architecture |
| Capacity | The computing power that you have in Fabric. Like the power in your home |
| [Checkpoint](#7-send-more-sales-and-catch-up) | The bookmark of the notebook, in the live data |
| CI/CD | Moving your changes from test to production without breaking anything. Coming soon |
| [Connection](#2-create-the-connection-if-you-need-one) | An address and a way to sign in, saved in Fabric |
| [Copy job](#5-choose-how-to-bring-it-in) | A list of tables that are copied just as they are |
| CSV | A table saved as text. You can open it with Excel |
| [Dataflow Gen2](#5-choose-how-to-bring-it-in) | The Power Query of Excel, inside Fabric |
| [Dimension](#2-do-you-want-to-remember-how-it-was) | A table that describes things: products, customers, stores |
| [Event](#2-three-words-you-will-see) | Something that happened, with its time. Like a receipt |
| [Eventhouse](#3-the-three-ways-in) | A database made for events, which answers quickly |
| [Eventstream](#3-the-three-ways-in) | The front door for the events. It receives them one by one |
| Fabric CLI | The program of the terminal that talks to Fabric. You write it `fab` |
| [Full load](#1-four-ways-to-write-to-a-table) | Bringing everything in each time. Like photocopying the whole book |
| [Gateway](#3-ask-if-you-need-a-gateway) | The program that lets the data of your company through to Fabric |
| Git | The program that Claude Code uses to download this guide |
| Governance | Who can see each piece of data, and where it comes from. Coming soon |
| [Incremental load](#1-four-ways-to-write-to-a-table) | Bringing only what is new. Like photocopying the new page |
| [JSON](#2-send-each-sale-as-json) | A way of writing data: each name, with its value |
| Kafka and AMQP | Two other ways to send events to an Eventstream |
| [Key](#1-four-ways-to-write-to-a-table) | The column that never repeats. Like the license plate of a car |
| [KQL](#12-look-at-the-queries-of-the-eventhouse) | The language for asking an Eventhouse questions |
| [Lakehouse](#1-four-words-you-will-see) | Where your files and your tables are kept. Like your fridge |
| [Micro-batch](#2-three-words-you-will-see) | Taking together what has arrived. Like the bus |
| [Notebook](#1-four-words-you-will-see) | A page of code that runs from top to bottom |
| [OData](#none-of-these-i-want-to-practice-with-a-connection) | A standard way of asking for tables over the web |
| Parquet | A file that keeps a table in very little space. You cannot open it with Excel |
| [Pipeline](#1-four-words-you-will-see) | The list of steps, with a single button |
| Power BI | The Microsoft program that makes the reports. It is inside Fabric |
| Power Query | The Excel tool to bring in and change data with buttons |
| Python | The language that the guide is written in. You only have to install it |
| [SCD type 2](#2-do-you-want-to-remember-how-it-was) | Keeping the history: what is true now, and what was true before, with its dates |
| [Semantic model](#1-four-words-you-will-see) | Your formulas, each one with its name |
| [Spark](#3-the-three-ways-in) | The engine of the notebooks |
| [SQL](#6-say-where-the-result-goes) | The language for asking tables questions |
| [Streaming](#2-three-words-you-will-see) | Working on the events as they arrive. Like a conveyor belt that never stops |
| Tenant | Your company's space in Microsoft. If you work for two, you have two |
| Terminal | The window where you paste commands. Here, only to install |
| [Warehouse](#6-say-where-the-result-goes) | A store of data, for people who ask questions in SQL. Like a library |
| [Watermark](#9-a-sale-arrives-late) | How far it has read. In live data, the time before which it no longer waits for anybody |
| [Window](#5-answer-its-questions) | A stretch of time that is added up on its own. Like counting the register every five minutes |
| [Workspace](#1-see-what-you-have) | The folder in Fabric where your project is |

### Your data and your passwords

- **Passwords are typed in Fabric,** never in the chat. Did you type one by mistake? Change it.
- **Claude sees the names of the columns, their types, the counts and the totals.** In a file, the names are its first row. If something fails, it sees the message of the error too. The program does not show your rows, and the guide asks Claude not to read them. It is a rule, not a wall: do not open your files in VS Code or drag them to the chat.
- **What you write in the chat, and what Claude reads, goes through Anthropic,** the company that makes it. That is why, if it is data from work, you should ask for permission first.
- **Your files go to your lakehouse,** in your Fabric. Anyone with access to your workspace can see that data. Of the ones that you load later on, a copy also stays in the folder of your project, on your computer.
- **What you write on the web page of the guide** does not leave your browser, and it is deleted when you close the tab.

### What it costs, and what it uses

VS Code, Git, Python, the Fabric CLI and this guide are free. You pay for two things:

- **Claude.** A paid plan, or a Claude Console account. The Pro plan costs about 20 dollars a month, plus tax, in December 2026.
- **Fabric.** The free trial lasts 60 days. After that, what is not from Power BI stops opening, and it is kept for 14 more days. To go on you need a paid capacity, which your company usually provides.

**Be careful:** a new paid capacity comes with *Capacity overage* turned on. What goes over is charged at three times the price, up to a limit. You can turn it off in its settings.

Each load uses capacity while it works. When it finishes, it does not. With live data, look at this:

| Piece | When it uses capacity |
|---|---|
| The notebook of the live data | While it is on, even if nothing arrives |
| An Eventstream | While sales come in, and for up to two hours after. While it is paused too, if your application goes on sending |
| An Eventhouse | While sales come in, or somebody asks. Then it stops by itself |

### Change it, or delete it

Your project is a folder on your computer, inside `fabric-projects`. It has `plan.json`, which is what you agreed, and `fabric`, with the files of each piece.

**To change it,** tell Claude: another total, another way to see it or another chart. It changes the plan, and builds again only the steps that are needed.

**To delete it,** write “delete everything”. The guide asks Claude to show you the list first, and to wait for your yes. It deletes only the pieces that the project created: never your source, and never a table that was already there.

**What is inside goes too.** If the project created a lakehouse, a warehouse, a SQL database or an Eventhouse, it is deleted whole, including anything that you put there. First, take out what you want to keep.

**Be careful:** do not delete the folder of the project yourself. It has the list of what Claude created. Without it, Claude does not recognize its pieces, and you would have to delete them yourself in Fabric, one by one.

### What has been tested

**From start to finish, in Fabric:**

- The café, with the result in a lakehouse, in a warehouse and in a SQL database
- The sources on [this list](#4-what-i-have-tested-and-what-i-have-not)
- The loads of stage 4, with the second day of the café, and the schedule, which starts by itself. There, gold was updated (merge): it was not overwritten whole
- Table care: joining files (OPTIMIZE), deleting the old ones (VACUUM), and its schedule
- Asking how the loads went, when all of them had gone well
- The three ways in of stage 5
- What can go wrong: a step left halfway, losing the network, and a piece that somebody changed in Fabric

With each source, the totals were the same in silver, in gold and in the model.

**Not tested yet:**

- The sources marked that way on [that same list](#4-what-i-have-tested-and-what-i-have-not)
- Overwriting gold whole in a normal load, when something new arrives. It is what you answer in [step 7 of stage 4](#7-read-the-load-plan-and-say-yes): compare the total carefully in silver, in gold and in the report
- Silver with append or with overwrite, when new data arrives
- The loads of stage 4, if your data is a table in Fabric and you bring it in with a copy in a pipeline
- The loads of stage 4, if the result goes to a place that you already had: your lakehouse, your warehouse or your SQL database
- Claude explaining a real failure: when I asked about the loads, none had failed
- Turning on again a schedule that Fabric turned off
- An application that sends sales with Kafka or with AMQP
- The live data with a notebook, if the result is in a warehouse. And the live data in any way, if it is in a SQL database

It works best with Sonnet or Opus. With Haiku, always start with the command `/fabric-starter:new-project`.

### What is coming

Two stages are missing, and I am working on them:

- **Governance.** Who can see each piece of data, and where it comes from.
- **CI/CD.** How to move your changes from test to production without breaking anything.
