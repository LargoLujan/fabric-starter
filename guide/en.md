# Microsoft Fabric from scratch, step by step

From your data to a Power BI report that updates by itself. You say what you want, Claude builds it with you, and at each step you check the numbers. You do not need to know how to code.

- **Microsoft Fabric.** The Microsoft website where everything ends up: your data, clean and added up, and the report, made with Power BI, its program for reports. *Like a kitchen with everything in it.*
- **Claude Code.** A chat with Claude, an artificial intelligence. You talk to it in your own words, and it does the work with you. *Like a colleague who already knows Fabric.*
- **Visual Studio Code.** A free program for your computer, with that chat and your folders. We call it VS Code. *Like your desk.*

**What you need:** a computer with Windows, a Fabric account (the trial is free, and lasts 60 days) and a paid Claude plan. The programs are free. You get everything in stage 1. To share the report, in stage 6, and for the sheet that you print, in stage 12, you also need a Power BI license: a paid one, or [its free trial](#2-create-your-workspace).

There are seventeen stages. The first nine go in order. In the first five, you build it. In stage 2, an example: the sales of a café. In stage 3 you do the same with your own data: with an Excel file the steps are the same, and with a database there is one more, the connection. In stages 4 and 5 you go back to the café, to make it load by itself and to see it live.

In the next four, you look after it, once other people look at it: who sees what, which one is right, how to go back, and how to change something without anyone finding it half done.

And in the last eight, you make it better: you make the report tell what you need, in your colors, you have it answer more questions, you get one to print, you make one rule for everybody, you ask your data yourself, you share it all with one app, you know where to look when your model grows and you read data from somewhere else without copying it. These do not go in order: do only the one that you need. Stage 15 needs stage 6. And do not put stages 11 and 13 together: the second model cannot read the list yet. They are new, and each one says at its beginning what has been tried in Fabric.

<!-- web films -->
<!-- / -->

| Stage | What you do | What you end up with |
|---|---|---|
| [1. Get everything ready](#1-get-everything-ready) | You install what you are missing, and say what you want to build | A command: the line that you paste in the chat so that Claude starts |
| [2. Your first project](#2-your-first-project) | You build the sales of a café, step by step | A Power BI report |
| [3. With your own data](#3-with-your-own-data) | You bring in an Excel file, a database, SharePoint or an API | The same, with your own data |
| [4. Loads that run by themselves](#4-loads-that-run-by-themselves) | What is new comes in every night, and you get an email if something fails | A report that is brought up to date every night |
| [5. Live data](#5-live-data) | You collect the sales as they arrive | Totals that change every few minutes, or live |
| [6. Who sees what](#6-who-sees-what) | You split one report among several people | Each person sees their part, and nothing else |
| [7. Order and trust](#7-order-and-trust) | You say what each piece is, and which one is right | Nobody has to guess where a number comes from |
| [8. Your versions, with Git](#8-your-versions-with-git) | You save how your project is, and see what has changed | You can go back to what worked |
| [9. From tests to production](#9-from-tests-to-production) | You have one workspace to try things out and another one for people, and you take the changes from one to the other | You change the report without anyone finding it half done |
| [10. A report in your style](#10-a-report-in-your-style) | You choose what it tells, with ten approaches, and how it looks, with twelve styles or the colors of your brand | A report that answers what you ask, and looks like yours |
| [11. A model that answers more](#11-a-model-that-answers-more) | You ask if you sell more than last month, and what part each thing is | A second model, and a report with several pages that answers it |
| [12. A report to print](#12-a-report-to-print) | You ask for a sheet with your totals, and choose the dates | A PDF that comes out the same each time |
| [13. One rule for everybody](#13-one-rule-for-everybody) | You write a list with what each person sees | Only one role, and giving or taking access is changing the list |
| [14. Ask your data yourself](#14-ask-your-data-yourself) | You write the same question in SQL, in KQL and in DAX | You ask what the report does not say, and you check a number in another way |
| [15. Share your report](#15-share-your-report) | You put the report and the sheet in an app, with an audience for each group | Only one link, and each person finds what is theirs |
| [16. When your model grows](#16-when-your-model-grows) | You look at where the data is, measure what takes long and try the cheap remedies | You know what to look at if it is slow, and what cannot be undone |
| [17. Data from somewhere else, without a copy](#17-data-from-somewhere-else-without-a-copy) | You make a shortcut to a table of another lakehouse, and set a rule that tells you | Data that is in only one place, and an email when something happens |

At each step you see what you do, what Claude answers and what you should get. And at the top, a label that tells you where you are:

*VS Code · the terminal*, *VS Code · the chat with Claude*, *Fabric*, *GitHub*, *This page*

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

> **Do you get a button that says Try free?** It is another trial, the Power BI one: you get it if your account is a free one. Click it, and that way you accept its terms. It is free, it lasts 60 days, and it does not ask for a credit card. Do you not want it any more? Click your picture, at the top right, and then **Cancel trial**.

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

> **What have you just installed?** Ten commands, which you type in the chat with Claude. Four are for building it. `new-project` builds the project: it is the one in step 5. `new-data` makes it load only what is new, and `table-care` puts it on a schedule and looks after the tables: both are in [stage 4](#4-loads-that-run-by-themselves). And `live-data`, in [stage 5](#5-live-data), is for data that never stops arriving. Three are for looking after it later: `data-rules`, `save-versions` and `to-production`, in stages 6 to 9. And the rest are for making it better: `report-style`, `better-model` and `print-report`, in stages 10 to 17. You do not have to learn them: type `/` in the chat, and Claude shows them to you.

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

> **Does it also offer you an approach?** It is a page already made for one area, such as sales or finance. With the café, say no for now. You choose it in [stage 10](#10-a-report-in-your-style), and that way your numbers are the ones of the guide.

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
| Show it to somebody | **Share** is not enough: the report reads the data with the account of whoever looks at it, and that person may see it empty. How to give them access is in [stage 6](#6-who-sees-what). Until then, show it on your own screen |
| Change something | Say, for example: “add a total with the sales of each month” |
| Understand a piece | Say: “explain what the silver notebook does” |
| Delete it all | If you are going to do stages 4 to 17, wait: they go on with this café. If not, say: “delete everything”. The guide asks Claude to show you the list first, and to wait for your yes. What it created goes, with [everything inside](#change-it-or-delete-it) |

#### When you come back another day

Open VS Code: your folder and your conversation come back by themselves. Do not paste the command that starts the project again: write in the chat what you want to do.

> **Is your folder not there?** Open the menu **File → Open Recent**.

> **Is the chat not there?** Click **Claude Code**, at the bottom right.

> **Is the chat empty?** Click **Session history**, the clock at the top, and choose the last conversation. If it is not there, look at the very bottom, in **Archived sessions**: they go there after 14 days. Not there either? Open a new chat and write “go on with my project”, with its name: conversations are deleted after 30 days, and your project is not.

#### Where do I go from here?

- Do you want to do it **with your own data**? Go on with [stage 3](#3-with-your-own-data).
- Do you want the café to **load by itself every night**? Go to [stage 4](#4-loads-that-run-by-themselves).
- Are **other people** going to look at it? Go to [stage 6](#6-who-sees-what).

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
> These are the limits of this guide: Fabric allows more. A Fabric table, for example, can be read [without copying it](#17-data-from-somewhere-else-without-a-copy). And if several work, look at this:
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

You do not know which totals to ask for? Ask it: “which approaches fit my data?”. It shows you the ones that do, such as sales, finance or inventory, and what each one answers. You can [see them here](#13-the-ten-approaches-one-by-one).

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

![The email that tells you about a failure, in two steps. One: Schedule, at the top of the pipeline. Two: Failure notifications, with who gets the email. It saves by itself.](../images/email-en.svg)

1. Open the pipeline and click **Schedule**. It is at the top, in the **Home** tab.
2. In **Failure notifications**, write who gets the email, and choose them: you, and somebody else, in case you are on vacation. They have to be people or groups that are already in your organization.
3. It saves by itself, as soon as you choose the person. Do you see a **Save** button? Then click it.

It only tells you about the scheduled loads. Not about the ones you start by hand: for that there is the rule of [stage 17](#10-have-it-tell-you).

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

With a project that you have just built, it will normally tell you that it is not needed yet. Ask again in a few weeks. Are the tables fine, and is the report still slow? [Measure what takes long](#4-measure-before-you-touch).

**What to check:** Claude gives you the numbers from before and after. There are fewer files, and the rows are the same.

> **Does your result go to a warehouse, or to a SQL database?** They look after themselves.

### 14. Stop the schedule, or delete it all

<!-- video 2 18:32 -->

*You are in: VS Code · the chat with Claude*

Do you like it as it is? Do nothing: it goes on loading every night. If you no longer want it to load by itself, write:

> **You:** Stop the schedule
>
> **Claude:** Stopped. The tables and the report are still there.

Are you going to do [stage 5](#5-live-data), or any of the next ones? Do not delete the café yet: you go on with it there.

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

They are written in **KQL**, the language of the Eventhouses. You read it from top to bottom, and the bar `|` means “and then”. To write your own, there is [stage 14](#8-what-arrives-live-with-kql).

<!-- video 3 14:40 -->

> **How long are the sales kept?** One year, and then they are deleted by themselves: that is the **retention**. The ones from the last month are closer at hand, to answer quickly: that is the **cache**. Both numbers are in [the plan](#6-read-the-plan-and-set-it-up-live): if you want others, tell Claude.

> **Where does the category come from?** It does not come in the sale: it is in the products table of your lakehouse. An **external table** looks at it there, without copying it. It is like looking in the fridge without taking anything out. The other way round, a notebook that reads what is here, is in [stage 17](#1-a-table-of-the-eventhouse).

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

Are you going to do [stage 6](#6-who-sees-what), or any of the next ones? Do not delete the café yet: you go on with it there.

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

Now it is built: the data comes in, it loads by itself, and you see it live. Are other people going to look at it? Then it is time to look after it. Go on with [stage 6](#6-who-sees-what): who can see each piece of data.

## 6. Who sees what

You share the café's report with the kitchen, the counter and the accountants. Whoever runs the kitchen opens it, and sees no data at all. As a quick fix, you let them into your workspace. And now they can read every table, even the ones they should not see. At the end of this stage, each person sees their own part, and nothing else.

You say who looks → Claude splits the rows → Five steps in Fabric → Each person sees their own part

**Tested in Fabric,** except for what needs another person, such as opening the report with their own account (in steps 10, 11, 13 and 14), and how you stop sharing it (17). Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you start,** you need the café already built, the one from [stage 2](#2-your-first-project). Does your report say 19,004.1? Those are the numbers here. Does it say 18,751.9? That is the total of the first day. It works too: the steps are the same, and only the numbers change.

At the end you will need another person, with their own account: yours is no good for testing. Is there nobody to ask? Skip three things: [putting people in their roles](#3-put-each-person-in-their-role), [sharing the report](#5-share-the-report) and the second test in [step 11](#11-check-it-with-another-person). The first one works even if the roles are empty.

You do not need every step. Find your case:

| Your case | Your steps |
|---|---|
| You want each person to see their own part | From 1 to 11, in order |
| You want everyone to see everything, with nothing to split | Steps [1](#1-update-the-guide-and-open-a-new-chat) to [5](#5-share-one-piece-not-the-workspace), then [9](#9-why-the-others-see-no-data) and [10](#10-the-five-steps-in-fabric), but skip its number 3. And from [11](#11-check-it-with-another-person), the second test: they have to see the same total as you |
| You already know the permissions in Fabric | Go straight to the point. First, step [1](#1-update-the-guide-and-open-a-new-chat), if you already had the guide. Then [6](#6-tell-claude-who-looks-at-the-report), [7](#7-read-the-plan-of-the-roles-and-say-yes), [9](#9-why-the-others-see-no-data) (what the card is), [10](#10-the-five-steps-in-fabric) and [11](#11-check-it-with-another-person) |
| Also, there is a column that somebody should not see | Step [12](#12-close-off-a-column), before step 10 |
| Somebody works with the tables, not only with the report | Step [13](#13-share-only-some-tables). With gold in a warehouse, step [14](#14-in-a-warehouse-permissions-with-sql) |
| You have already shared it, and you want to undo it | Step [17](#17-undo-it-in-the-right-order) |

Just one thing: if you are going to split it, always do step 10 after step 7. First you say what each person sees, and then you share it.

### 1. Update the guide, and open a new chat

<!-- video 4 1:08 -->

*Only if you already had the guide*

The command for today is new: `/fabric-starter:data-rules`. Did you install the guide today? You already have it: go to [step 2](#2-four-doors-to-the-same-data).

#### 1. Paste two lines in the terminal

*You are in: VS Code · the terminal*

1. Did you close the window? [Go back to your folder](#when-you-come-back-another-day).
2. At the top, open the menu **Terminal → New Terminal**. It opens at the bottom.
3. Copy these two lines, paste them in the terminal with **Ctrl+V** and press **Enter**:

```powershell
claude plugin marketplace update fabric-starter
claude plugin update fabric-starter@fabric-starter
```

> **Does VS Code warn you that you are pasting several lines?** Click **Paste**, not **Paste as one line**.

**What to check:** it has finished when a line that starts with `PS` comes out again. Does it say that you already have the latest one? That is fine too.

#### 2. Open a new chat

*You are in: VS Code · the chat with Claude*

The chat that you had open does not know the new command. Open another one:

1. Press **Ctrl+Shift+P**. A box opens at the top.
2. Type `Open in New Tab`, and choose **Claude Code: Open in New Tab**.

**What to check:** type `/` in the new chat. `data-rules` is on the list.

> **Is it not on the list?** Close VS Code completely, open it, and try again with `/`. Is it still not there? Paste the two lines again.

### 2. Four doors to the same data

<!-- video 4 1:35 -->

<!-- group The ways in -->

*Only to read*

There are four doors to the same data:

1. **The report.** You open it, and look.
2. **The model.** These are your formulas, each one with a name. People can also ask it questions from Excel.
3. **SQL.** It is the language for asking tables questions.
4. **The files.** On the inside, each table is a folder of files. They are in OneLake, the drive of Fabric. That is the door that notebooks use.

Each door has a doorman, and each doorman has a separate list. They do not talk to each other. So closing one door does not close the others: you have to check all four.

**Be careful:** the report and the model go together. If you share the report, you also give its model, all of it, even if the page shows only a part.

### 3. Who is at the door, and how far in they get

<!-- video 4 2:26 -->

*Only to read*

The doorman checks who you are. And you decide who goes on the list:

| Who is at the door | When it suits you |
|---|---|
| **A person,** with their name or their email | For one or two |
| **A group,** which is a list of people | For more. When someone joins or leaves, the list changes, and you touch nothing in Fabric |
| **An application,** which is a program that signs in on its own | For a program, with its own account |

Will there be more than two? Ask your IT team for a **security group**, the kind without an email address: that one works at every door. You can ask like this: “I need three security groups, without an email address: Kitchen team, Counter team and Accounting. In each one, these people: …”. While you wait, you can start with the emails.

You also decide how far in each one gets. From more to less:

1. The whole workspace. It is like giving them the whole building.
2. A single piece, like the report. It is one room.
3. One table.
4. Only some rows, or some columns. It is a single drawer.

The rule for the whole stage: give as little as you can. If something is missing, people ask for it. If there is too much, nobody notices.

### 4. The four keys to the workspace

<!-- video 4 3:28 -->

<!-- group The keys to the workspace -->

*Only to read*

Your workspace is like a building with four kinds of keys. Fabric calls them roles:

| The key | Read every table | Create and run pieces | Add people | Delete the workspace |
|---|---|---|---|---|
| **Admin.** Can do everything | Yes | Yes | Yes | Yes |
| **Member.** Works on everything, and adds more people | Yes | Yes | Yes | No |
| **Contributor.** Works on everything, and adds nobody | Yes | Yes | No | No |
| **Viewer.** Only looks, and changes nothing | Yes | No | No | No |

The key is for the whole building: it works for what is there today, and for what you add tomorrow.

Look at the last row. Viewer looks like the perfect key for someone who only wants to see the report. It is not:

- Through the SQL door, they can read every table. Bronze too, with the data just as it arrived.
- They can open the notebooks, and read the code and the saved results.
- And yet the café's report shows them no data. You will see why in [step 9](#9-why-the-others-see-no-data).

That is why the workspace is for people who work on the project, and for nobody else. With someone who only looks, you share one piece: the report.

> **Does somebody help you with the notebooks?** Give them Contributor: it is enough. Go into your workspace and click **Manage access**: it is at the top, or in the three dots at the top. Click **Add people or groups**, type their email, choose **Contributor**, and click **Add**. But remember: they will see all the data.

### 5. Share one piece, not the workspace

<!-- video 4 4:18 -->

*Only to read*

To share is to give a single piece, without a key to the workspace. Today you will do it twice, in [step 10](#10-the-five-steps-in-fabric): with the lakehouse, and with the report. Always with the same button, **Share**.

When you share, you see a few checkboxes, and each one opens something. You will see the ones for the report there. A lakehouse has three, and these two are the ones that open the data:

| If you check… | What they can do |
|---|---|
| None of them | They get in, but they see no data |
| **Read all with SQL analytics endpoint** | They read every table, through the SQL door |
| **Read all with Apache Spark** | They read everything, through the door of the files. It is what notebooks use |

Permissions add up: if someone has two, the one that opens more wins. So taking one away does not always close the door. You stop sharing a piece with someone, but they still have a key to the workspace, and they still get in.

Now and then, go over both lists: the one for the workspace, in **Manage access**, and the one for each piece, in its three dots, in **Manage permissions**.

**Be careful:** when you take a permission away, the door can take up to two hours to close.

### 6. Tell Claude who looks at the report

<!-- video 4 5:41 -->

<!-- group Each person, their own rows -->

*You are in: VS Code · the chat with Claude*

The three of them will look at the same report, and each one will see only their own rows. A role in the model takes care of that:

- **Role in the model.** It is a name and a filter: “Kitchen, only the food rows”. *Like the mailboxes in an apartment building: one big cabinet, and each person opens their own box.*

In Fabric it is called row-level security, or RLS. It filters the report and the model. Through SQL, or through the files, it filters nothing. And watch out for the name: the keys to the workspace are called roles too, but they are something else.

Did you close the window? [Go back to your folder and your chat](#when-you-come-back-another-day). Then paste this command:

```
/fabric-starter:data-rules
```

First it asks you which project. Answer: “Coffee sales”. Then it looks at what is there, and it changes nothing. It tells you, and asks you another question:

> **Claude:** I looked at who gets in and what they see. You are the only one in your workspace. The report has no rules: anyone who sees the data sees every row. And right now, if you share it, other people see no data: the model reads it with the account of whoever is looking, and theirs has no permission on the files. I can split it by category (Drinks and Food) or by product. Who is going to look at the report, and what should they see?
>
> **You:** The kitchen, only food. The counter, only drinks. The accountants, everything.

Answer like this, in your own words: who looks, and what they get. Name them all. Also the ones who see everything, like the accountants.

**What to check:** Claude answers with a table, and each role has its row.

> **And with your data?** Split it by a column of your gold table: the store, the region, the department. For example: “The downtown store, its own part. The harbor store, its own part. Management, everything”. Is that column not in gold? Claude tells you which ones there are, and you can ask it to add it.

### 7. Read the plan of the roles, and say yes

<!-- video 4 6:39 -->

*You are in: VS Code · the chat with Claude*

> **Claude:** This is the plan. Nothing has changed yet:
>
> | Role | What they see | Sales |
> |---|---|---|
> | Kitchen | Category = Food | 10,849.2 |
> | Counter | Category = Drinks | 8,154.9 |
> | Accounting | Everything | 19,004.1 |
> | Not in any role | Nothing | — |
>
> - Kitchen and Counter add up to the total: nothing is left out.
> - Whoever is not in a role should see nothing: leave nobody out. And each person, in only one role.
> - Whoever has the Admin, Member or Contributor key of the workspace sees everything: the roles do not filter them.
> - With your yes, the roles go inside the model, coffee_sales_model, and they are tested. They start empty: you put the people in them, in Fabric.
>
> Shall I set it up like this?

Read it slowly, and look at three things:

1. Everybody is there. Whoever is not in the table has no role.
2. Each one sees what they should, and nothing else.
3. The sales add up. The kitchen and the counter: 10,849.2 + 8,154.9 = 19,004.1. It is the total of your report. If you do not get it, some sales are not in either one.

Is something wrong? Say it in your own words, and it shows you the plan again. Is it right? Say yes. It takes three or four minutes, and that is normal:

> **You:** Yes
>
> **Claude:** Done. I asked the model as if I were each role: Kitchen, 10,849.2. Counter, 8,154.9. Accounting, 19,004.1. Kitchen and Counter add up to the total: nothing is left out. Now it is your turn, in Fabric. There are five steps, and I give you the links.

Do not close the chat: you need the links in [step 10](#10-the-five-steps-in-fabric).

**What to check:** the numbers in the answer match the plan. So you know that the filter is right. Whether those people can open the report is another matter, and it comes later.

> **Does your report say 18,751.9?** You have only the first day. You get 10,716.1 for the kitchen and 8,035.8 for the counter. They add up to your total.

> **Does it say that no row has that value?** It is written in another way in your data. Claude tells you which values there are: choose one.

> **Does it say that some sales are not seen by any role?** Something is left to split. Say who gets it. Does nobody get it? Say that too, and it stays like that.

> **Does it say that it could not test the roles?** They are in place, but they still have to be tested. It usually happens if your key to the workspace is not the Admin one. You test them in Fabric, with **Test as role**, as in [step 11](#11-check-it-with-another-person). It only works when the model [already uses the card](#4-make-the-model-use-the-card). So do it in step 10, just before you share the report.

### 8. Your account is no good for testing

<!-- video 4 7:48 -->

*Only to read*

Open the report yourself. You see everything, as before. Is it broken? No. The roles in the model do not filter anyone with the Admin, Member or Contributor key. And you are an Admin.

It is like testing a lock with the master key: it always opens, so it tells you nothing. Four rules come out of that:

1. You do not test with your own account. You ask another person, in [step 11](#11-check-it-with-another-person).
2. If someone has to follow the rule, do not give them any of those three keys.
3. Leave nobody without a role. Normally they see nothing, but do not count on it. That is why the accountants have one, even though they see everything: it is a role without a filter.
4. Each person, in only one role. If someone is in two, they see the rows of both. And if one filters rows and the other hides a column, the charts give them an error.

> **What if you have fifty stores?** Nobody wants to look after fifty roles. A team makes just one, with a table that says what each person gets. The filter checks who is signed in, with the function `USERPRINCIPALNAME()`, and finds their row. It is called a **dynamic rule**, and it is [stage 13](#13-one-rule-for-everybody). Here we make the fixed kind: one role for each group.

### 9. Why the others see no data

<!-- video 4 8:54 -->

<!-- group Making sure they really see it -->

*Only to read*

Whoever runs the kitchen opens the report, and sees no data: it comes out empty, or with an error in each chart. This is what happens:

1. The café's model does not keep a copy. It reads the files in OneLake, the fourth door.
2. It knocks with the account of whoever is looking. That is single sign-on, or SSO.
3. The doorman checks the list, and whoever runs the kitchen is not on it.

The Viewer key does not fix it: it opens the SQL door, but not this one. So why does it work for you? Because your key, the Admin one, opens them all.

There are two fixes:

| The fix | What happens |
|---|---|
| Put each person on the list for the files | The report works, but you have opened another door to them. The roles in the model do not count there: unless you add more rules, they can read the whole table |
| The model gets in with a card of its own, no matter who is looking | The person has the report, and the files stay closed to them. **This is the one we use** |

- **Card.** It is the account of the workspace, and it does not belong to any person. Fabric creates it, and there is no password to keep. There it is called the workspace identity. *Like the one that the waiter uses to go to the storeroom for you.*

**Be careful:** the card reads the data for everyone. With the card and no roles, anyone who has the report sees everything. That is why, if you are going to split it, the roles come first.

### 10. The five steps in Fabric

<!-- video 4 10:24 -->

Now it is your turn, on the Fabric website: Claude cannot do these steps for you. There are five. Do them in this order. Only skip one if the step itself tells you to:

Create the card → Say what it can read → Each person, in their role → The model uses the card → Share the report

People first, and then the card in the model: that way, when the data shows up, each person already has their own part. And sharing, always the last one.

Claude gives you three links: to your workspace, to the lakehouse and to the report. You find the model yourself, in your workspace. Do you not have them, or did you lose them? Write “give me the links to share it” in the chat with Claude. Does it ask you which project? Answer “Coffee sales”. It gives you these same five steps, and it changes nothing.

> **Is there a column that somebody should not see?** Close it off first, in [step 12](#12-close-off-a-column). If not, they see it as soon as you share the report with them.

#### 1. Create the card of the workspace

<!-- video 4 10:43 -->

*You are in: Fabric*

Only an admin of the workspace can create it. If you created the workspace, that is you. If not, ask whoever did.

![The card of your workspace, in four steps. One: Workspace settings, inside your workspace. Two: Workspace identity. Three: the button with a plus sign, + Workspace identity. Four: copy its Application ID, a long number. The card has the same name as your workspace.](../images/identity-en.svg)

1. Open [app.fabric.microsoft.com](https://app.fabric.microsoft.com). On the left, click **Workspaces**, and choose yours: `Tests`.
2. At the top, click the gear: **Workspace settings**. Do you not see it? It is in the three dots at the top.
3. A window opens, with several sections. Go to **Workspace identity**.
4. Click the button with a plus sign: **+ Workspace identity**.
5. You see the details of the card. Copy its **Application ID**: a long number, with letters and dashes. Keep it at hand: in the next step you paste it twice.

**What to check:** the card has the same name as your workspace, `Tests`. And **State** says **Active**.

**Be careful:** do not delete it. It cannot be recovered, and the report would stop working.

> **Is the button grayed out?** Your key to that workspace is not the Admin one. Ask whoever has it.

> **Can you not find Workspace identity?** Check which workspace you are in. In **My workspace**, which is your personal one, you cannot create it.

> **Does State say Failed?** It did not work. Wait an hour, and delete it: nothing uses it yet. Then wait five minutes, and create it again.

#### 2. Say what it can read

<!-- video 4 11:16 -->

*You are in: Fabric*

When it is new, the card opens nothing. Not even in its own workspace. You fix that in your lakehouse, and there are two parts: that it gets in, and that it reads one table. Is your result not in a lakehouse? Skip both lists: yours is further down, in “Is your result in a warehouse, or in a SQL database?”.

![What the card can read, in six steps. One: Share, in your lakehouse. Two: the number of the card, and not its name, with no box checked. Three: Grant. Four: Manage OneLake security, and New. Five: a name for the role, Selected data with one table, gold.sales_summary, and the number of the card again. Six: Create.](../images/access-en.svg)

**First, let it in:**

1. In your workspace, find the lakehouse: `coffee_sales_data`. Click the three dots next to its name, and **Share**. Did you use the link from Claude? You are already inside: the **Share** button is at the top right.
2. Paste the number of the card, and not its name: the name brings up people. `Tests` comes up, with that same number: choose it. Never choose one that has an email under it.
3. Check none of the boxes. The one for sending an email comes already checked: it makes no difference. Click **Grant**, and a message tells you that the permissions are granted.

**Then, let it read one table:**

1. Open the lakehouse, if you are not inside it already: click its name. At the top, click **Manage OneLake security**. A panel opens, with a list of roles.
2. Click **New**. For the name, type `ReportReader`, with no spaces. **Read** comes already checked. Click **Next**.
3. Choose **Selected data**, and click **Edit**. Do you not see it? Move the bar at the bottom to the right. Open **Tables**, and inside it, `gold`. Check only `sales_summary`. Click **Add data**, and then **Next**.
4. Paste the number of the card again, and choose it.
5. Click **Create**.

**What to check:** `ReportReader` is on the list of roles. Open it. In **Data in role**, open `gold`: you see your table, and no other. In **Members in role** you see the card.

It is not a role like the kitchen one. It is the doorman's list for the files. You need both parts: if one is missing, every chart in the report will say that there is a problem with some fields. To you too.

> **Do you see a role that you did not make, DefaultReader?** It comes with the lakehouse. Leave it as it is.

> **Does the card not come up when you paste its number?** Check that all of it is there, and that **State** says **Active**. If you have just created it, wait a few minutes, and try again. Is it still not there? For Fabric, the card is an application: an administrator may have to let them in. Ask your IT team.

> **Is your result in a warehouse, or in a SQL database?** There are no OneLake roles there, and it works another way. In the three dots of that piece, click **Share**, and paste the number of the card. Check only the box for reading all the data with Apache Spark, and confirm. Does it not accept the card? Give the Contributor key to the card, and only to the card. You do that in your workspace, in **Manage access**.

#### 3. Put each person in their role

<!-- video 4 12:10 -->

*You are in: Fabric*

The roles are empty: you are the one who puts the people in. Did you make no roles, or is there nobody to put in them? Skip this one, and go on with [Make the model use the card](#4-make-the-model-use-the-card).

![Each person in their role, in four steps. One: the three dots of the model, and Security. Two: the role, such as Kitchen. Three: the group, and Add. Four: Save. Then, the same with each role.](../images/role-en.svg)

1. Go back to your workspace, and find the model: `coffee_sales_model`. The model, not the report.
2. Click its three dots, and **Security**. You see the three roles.
3. Choose **Kitchen**, type the group or the email, and click **Add**. Then, **Save**: without that, it does not stay.
4. Do the same with **Counter**, and then with **Accounting**.

**What to check:** next to each role, in parentheses, you see how many are in it. None of them is at zero. Go out, come back in, and check that they are still there.

Each time Claude uploads the model again, stop by here: check that the three roles are still there, with everyone in them.

> **Can you not add your group?** Microsoft 365 groups do not work here. Security groups, mail-enabled groups and distribution lists do.

> **Did you put somebody in the wrong role?** Click the **X** next to their name, and put them in the right one.

#### 4. Make the model use the card

<!-- video 4 12:57 -->

*You are in: Fabric*

Only the owner of the model can do this one: whoever built it.

![The model uses the card, in eight steps. One: the three dots of the model, and Settings. Two: Gateway and cloud connections. Three: Maps to, and Create a connection. Four: a name, and Workspace identity as the authentication method. Five: the box of single sign-on, SSO, comes unchecked: leave it. Six: Create. Seven: in Maps to, choose the new connection. Eight: Apply.](../images/model-en.svg)

1. In your workspace, click the three dots of the model again, `coffee_sales_model`. This time, **Settings**.
2. Open **Gateway and cloud connections**. There you see the connection it uses to read the data, and a menu next to it: **Maps to**.
3. Write down what that menu says now: it is the option for single sign-on. You will need it if one day you want to [undo it](#17-undo-it-in-the-right-order).
4. Open the menu, and choose **Create a connection**. Another page opens, with a panel on the right. Almost everything is already filled in.
5. Give it a name: `coffee_sales_card`.
6. In **Authentication method**, choose **Workspace identity**: it is your card.
7. Look at the boxes. The one for single sign-on, SSO, comes **unchecked**: leave it like that. The one for gateways gets checked by itself, and it is grayed out: that is normal.
8. Click **Create**. Fabric takes you back to the settings of the model.
9. The new connection is not chosen yet. Choose it yourself in **Maps to**, and click **Apply**.

**Be careful:** the box for SSO decides everything. If you check it, the model goes back to knocking with the account of each person. And once again, no data.

Now go back to your workspace and refresh the model: in its three dots, click **Refresh now**. With the café, it takes a few seconds. Then open the report yourself, `coffee_sales_report`.

**What to check:** you see data, and **Maps to** shows the new connection. The card works. But only that: you still know nothing about what other people see.

> **Do you get Try free?** Your account is a free one, and you need the Power BI trial. It is explained in [stage 1](#2-create-your-workspace).

> **Do you get a yellow message?** That is normal. The one in the connection says that the card only works for other pieces: it is a known issue. The one in the model recommends a connection of its own, without SSO: it is the one that you are creating.

> **Does every chart say that there is a problem with some fields?** The card is missing a permission. Go back to [Say what it can read](#2-say-what-it-can-read), and check that both parts are there. Are they? Wait five minutes, and refresh again. Microsoft says that a permission can take up to two hours.

> **Is Workspace identity not there when you create the connection?** It is there only if your workspace already has its card. Go back to [Create the card of the workspace](#1-create-the-card-of-the-workspace).

#### 5. Share the report

<!-- video 4 14:38 -->

*You are in: Fabric*

Did you make roles, and have nobody to share it with? Skip to [step 11](#11-check-it-with-another-person): you do the first test yourself.

![Sharing the report, in six steps. One: Share, in the report. Two: Specific people, and not the whole organization. Three: the box to share it again comes checked: clear it. The one to build content comes unchecked: leave it. Four: Apply. Five: now, the group, or the emails. Six: Send, or Copy link.](../images/share-en.svg)

> **Did you make another report for the counter?** Then you do this twice. `coffee_sales_report`, with the kitchen and the accountants. And the copy, `coffee_sales_report_counter`, only with the counter. If you end up with many links, there is another way: an [app](#15-share-your-report).

1. Open the report, `coffee_sales_report`. At the top right, click **Share**. Does a menu open? Click **Share** again in there.
2. The **Send link** window opens. The first row says who the link is for. Click it, and choose **Specific people**. Not the whole organization.
3. Below it there are two boxes. The first one comes checked, and with it they could pass the report on to other people: clear it.
4. The second one lets them build content with your data, and it comes unchecked. Leave it like that.
5. Click **Apply**. You go back to the window from before.
6. Now, type the group, or the emails.
7. Do they have email? Click **Send**. Is it a group without an email address? Nothing would arrive: click **Copy link**, and pass it on yourself.

And no key to the workspace. Did you already give them one? Take it back in your workspace, in **Manage access**.

**What to check:** go back to your workspace, and click the three dots of the report. In **Manage permissions**, open **Links**. You see your link, and it is only for the people that you chose.

> **Had you already shared it before?** In that same list, delete the old links. If not, they still open it.

> **Can you not share it?** Check two things. Your key to the workspace: it has to be the Admin or the Member one. And your Power BI license: it takes a paid one, such as Power BI Pro, or [the free trial of Power BI](#2-create-your-workspace), which is not the one of Fabric. Capacities come in sizes: if yours is smaller than F64, whoever looks at the report needs that license too. The capacity of the free trial of Fabric can be F4 or F64.

### 11. Check it with another person

<!-- video 4 15:47 -->

*You are in: Fabric*

There are two tests. You do the first one, and it only tests the filter. The second is the real one, and another person does it.

**First, the filter:**

1. In your workspace, click the three dots of the model, and **Security**.
2. Next to each role there are three dots. Click the ones for **Kitchen**, and **Test as role**.
3. The report opens, and you see it as if you were the kitchen: only food, and with the total from the plan.
4. At the top, in **Now viewing as**, change the role: leave only **Counter** checked, and confirm. Then, only **Accounting**. If you check two, they add up.
5. To leave, click **Back to Row-Level Security**.

**Then, the real one.** Ask someone from each role to open the report with their account, and tell you which sales total they see:

| Who opens it | Which total they should see |
|---|---|
| Someone from the kitchen | 10,849.2 |
| Someone from the counter | 8,154.9 |
| One of the accountants | 19,004.1 |

**What to check:** they tell you the numbers in your plan. Then you are done: each person sees their own part, and nothing else.

Do they tell you something else? Find what happens to them:

| What happens to them | What to look at |
|---|---|
| It comes out empty, or with an error in each chart | Open the report yourself. Does the same happen to you? The card is missing [one of its two permissions](#2-say-what-it-can-read). Do you see it fine? Check that they are [in a role](#3-put-each-person-in-their-role), and that the model [uses your connection](#4-make-the-model-use-the-card), with the box for SSO unchecked |
| They see everything, and they should not | That they are in their own role, and not in the Accounting one. And that they do not have an Admin, Member or Contributor key: you can see it in **Manage access** |
| They cannot even open it | That you [shared it](#5-share-the-report) with those people, or with their group. And their license: it is explained in that same step, in “Can you not share it?” |

Have you just changed something? Give it a while, and let them try again.

> **Did you close the sales to the counter?** Then they will not tell you a sales total, but the units that Claude told you: 5,138. And in the first test, at the top, in **Viewing**, choose the report that you made for them.

> **Is there nobody to ask?** Ask your IT team for a test account. When you have it, [put it in a role](#3-put-each-person-in-their-role), [share the report with it](#5-share-the-report), and open it with that account. Until then, all you know is that the filter is right.

> **Does Test as role not let you test?** Does it talk about single sign-on, SSO? The model does not use the card yet: [you are missing that step](#4-make-the-model-use-the-card). Does another report open? At the top, in **Viewing**, select the circle of `coffee_sales_report`, and confirm. Is the page empty? Go back to your workspace, and go in again through the three dots of the model.

That is all most people need. The next three steps are only for some. Not your case? Skip to [step 15](#15-what-closes-each-door-and-your-case).

### 12. Close off a column

<!-- video 4 16:38 -->

<!-- group Columns, tables and files -->

*Only if there is a column that somebody should not see*

The counter already sees only its own rows. But what if they should not see the money, only the units?

**Be careful:** hiding it does not protect it. You can take it off the page, or mark it as hidden, and it makes no difference: whoever has the report has the whole model, with that column in it.

Look at who needs it:

| Who needs it | How you close it off |
|---|---|
| Nobody | Keep it out of the gold table: ask Claude to take it out. What is not in the model does not come out through the report |
| Some people do, and others do not | In their role. It is what you do in this step |

- **OLS.** It is object-level security: it closes a column to one role, and not to the others. *For the counter, it is as if that column did not exist.*

The roles have to be in place first: that is [step 7](#7-read-the-plan-of-the-roles-and-say-yes).

#### 1. Ask Claude to close it off

<!-- video 4 17:03 -->

*You are in: VS Code · the chat with Claude*

> **You:** The counter should not see the sales
>
> **Claude:** This is the plan. Nothing has changed yet:
>
> | Role | What they see | Sales |
> |---|---|---|
> | Kitchen | Category = Food | 10,849.2 |
> | Counter | Category = Drinks, without Sales | hidden |
> | Accounting | Everything | 19,004.1 |
> | Not in any role | Nothing | — |
>
> - Counter will not see Sales. In the report, this will give them an error: Sales by category, Sales by date, Sales by product, the totals at the top. The best thing is to make them another report, without it.
> - The model is uploaded again. After that, look in Fabric that each person is still in their role.
>
> Shall I set it up like this?
>
> **You:** Yes
>
> **Claude:** Done, and checked. The counter sees 5,138 units and 185 sales lines. They do not see Sales. I uploaded the model again: look in Fabric that each person is still in their role.

Below the table you also get the lines from the other plan. Here you see only the two new ones.

**What to check:** in the answer, the counter sees its units, and not the sales.

> **Do you want to open it again?** Say it: “The counter should see the sales again”. It shows you the plan, and waits for your yes.

#### 2. Check that they are still in their role

*You are in: Fabric*

Had you already put people in their roles? In your workspace, click the three dots of the model, and **Security**.

**What to check:** the three roles are still there, with everyone in them. Is somebody missing? Put them in again.

Have you not put anyone in yet? The roles are empty, and that is normal. Keep going.

#### 3. Make another report for the counter

*You are in: Fabric*

In the usual report, almost everything has Sales in it. In each one of those charts, the counter would see an error. Make a copy, and change Sales to Units:

1. In your workspace, click the three dots of the report, `coffee_sales_report`, and **Save a copy**. If the menu is cut off at the bottom, turn the mouse wheel inside it.
2. Give it a name that people understand, such as `coffee_sales_report_counter`. Leave the same workspace, and click **Save**.
3. Open the copy. At the top right it says **Viewing**: change it to **Editing**. Is your account a free one? Doing that starts the [Power BI trial](#2-create-your-workspace) by itself, and it costs nothing.
4. Click a chart. On the right, in **Visualizations**, take Sales out: it has an **X** next to it. And in **Data**, check Units.
5. The title of the chart still says Sales. Click the paint brush, **Format visual**. In **General**, open **Title**, and change it.
6. Do the same with the other two charts. In the numbers at the top, just take Sales out.
7. Save the changes: **Save**, at the top.

**What to check:** nothing in the copy says Sales any more. When you test the counter role, in [step 11](#11-check-it-with-another-person), click **Viewing** at the top, select the circle to the left of the copy, and confirm. Clicking its name does not choose it. No part of it gives an error.

With the counter you share the copy, and not the other report. You do it in the same way, in [Share the report](#5-share-the-report). Did they already have the other one? Let them open the new one: in the old one they get errors, but not the sales.

Did you come here before step 10? Now is the time: go to [the five steps](#10-the-five-steps-in-fabric).

### 13. Share only some tables

<!-- video 4 17:27 -->

*Only for whoever shares the tables, and not just the report*

*You are in: Fabric*

This is for someone who works with the tables in your lakehouse, for example with their own notebooks. Do not give them a key to the workspace: give them some tables.

- **OneLake security.** It is the doorman's list for the files: which tables or folders, and who gets in. *You already know it: it is what you did with the card.*

The buttons are the same as in [Say what it can read](#2-say-what-it-can-read):

1. In your workspace, click the three dots of the lakehouse, and **Share**. Type the group or the email, check none of the boxes, and click **Grant**.
2. Open the lakehouse, and click **Manage OneLake security**. Then, **New**.
3. Give the role a name, with no spaces. **Read** comes already checked. Click **Next**.
4. Choose **Selected data**, and click **Edit**. Check the tables or the folders that they need. Click **Add data**, and **Next**.
5. Type the group or the email, choose it, and click **Create**.

Do you want to give them only some rows? Open that role. In **Data in role**, open `gold`, click the three dots of the table, and **Row security**. Write the rule in this form, with your table, your column and your value. Then, **Save**:

```sql
SELECT * FROM gold.sales_summary WHERE category = 'Food'
```

Or is there a column that they should not see? In the same three dots, **Column security**. Check the ones that they should not see, set them to **Hide**, and click **Save**. Both things? In the same role: in two different roles, it gives an error.

**What to check:** in **Manage OneLake security**, open **All members in roles**, and click that person or that group. **Granted data** shows their tables, and no others.

**Be careful:** this doorman has two traps.

1. **The role that was already there, DefaultReader.** It gives all the data to anyone who has the permission to read all with Spark. Even if you make a small role for them, they still see everything. Take that permission away: it is in the three dots of the lakehouse, in **Manage permissions**.
2. **The SQL door.** As it comes, it does not check these roles. Anyone with the Viewer key can still read everything through it.

> **How does that person find it?** They do not see your workspace. They sign in to Fabric with their own account, and click **OneLake**, on the left. The catalog opens, and they look for it there by its name.

> **What if one day they should not get in any more?** In **Manage OneLake security**, open their role. In **Members in role**, click the three dots next to their name, and **Remove from role**. Then, in the three dots of the lakehouse, open **Manage permissions**, and take their access away too.

### 14. In a warehouse, permissions with SQL

<!-- video 4 18:28 -->

*Only if your gold table is in a warehouse*

Did you choose a warehouse for the result? There are no OneLake roles there: you give the permissions with SQL. There are two words. **GRANT** gives. **DENY** refuses, and it almost always wins.

The safest way is this: you share the warehouse with no boxes checked, and the person gets in, but sees nothing. With GRANT, you give them only their part. That way, whatever you forget stays closed.

You are going to split it like this, for one person from the kitchen and one from the counter who query your table with SQL:

| Who | Which rows they see | Which columns they see |
|---|---|---|
| The kitchen | Only food | All |
| The counter | Only drinks | All, except the sales |
| You | All | All |

Is your data different? Change the table, the columns and the values to your own.

**Be careful:** this only closes the SQL door. It does not protect your report, because the report gets in through the files. That is what the roles from [step 7](#7-read-the-plan-of-the-roles-and-say-yes) are for.

#### 1. Open the editor, and look at your name

*You are in: Fabric*

1. In your workspace, open the warehouse: click its name, `coffee_sales_warehouse`.
2. At the top, click **New SQL query**. Does a menu open? Click **New SQL query** again in there. A blank sheet opens.
3. Copy this line, paste it into the sheet, and click **Run**:

```sql
SELECT USER_NAME();
```

**What to check:** at the bottom, **Results** shows what Fabric calls you. Normally, it is your email. Write it down exactly as it is: you need it soon.

You run the other blocks in the same way: one at a time, and in their order. Before you paste one, delete the one before. Does something fail? The error is in **Messages**.

#### 2. Make a role for each group

*You are in: Fabric*

They are SQL roles. They have nothing to do with the ones in the model, even if they have the same name:

```sql
CREATE ROLE kitchen;
CREATE ROLE counter;
```

Now put each person in theirs. Fabric only adds someone when you give them a permission: that is why the first line gives it, and the second takes it away. With the third, they go into their role. Change what is between the brackets to their email, and leave the brackets:

```sql
GRANT SELECT ON gold.sales_summary TO [email of the kitchen];
REVOKE SELECT ON gold.sales_summary FROM [email of the kitchen];
ALTER ROLE kitchen ADD MEMBER [email of the kitchen];

GRANT SELECT ON gold.sales_summary TO [email of the counter];
REVOKE SELECT ON gold.sales_summary FROM [email of the counter];
ALTER ROLE counter ADD MEMBER [email of the counter];
```

Are there more of you? Those three lines, for each person. Here you use emails, and not groups: further down, the rule for the rows looks at the email of whoever asks.

**What to check:** there is no error in **Messages**.

> **Does it say that it cannot find that person?** Check their email, letter by letter. It has to be the one of the account that they use to sign in to Fabric.

> **Does it say that you cannot give permissions to “yourself”?** You wrote your own email. These lines are for the other people: you do not need them.

#### 3. Give each one their table, or their columns

*You are in: Fabric*

```sql
GRANT SELECT ON gold.sales_summary TO kitchen;

GRANT SELECT ON gold.sales_summary (date, product, category, month, total_units, total_sales_lines) TO counter;
```

The kitchen can read the whole table. The counter, only the columns in parentheses. `total_sales` is missing, and that is why they do not see it.

**What to check:** once again, no error. Does it say that it cannot find a column? Look at its name in your table, and write it the same way.

> **Does the editor underline the second GRANT in red?** That is normal. Click **Run**: it works all the same.

#### 4. And to each one, their rows

<!-- video 4 18:52 -->

*You are in: Fabric*

You need three things. A list, which says what each person gets. A function, which looks at that list. And a policy, which attaches the function to the table.

First, a separate place for all of that:

```sql
CREATE SCHEMA security;
```

Then, the list. Write the emails between the quotes. Yours, exactly as you wrote it down:

```sql
CREATE TABLE security.permissions (
    email varchar(100) NOT NULL,
    category varchar(50) NOT NULL
);

INSERT INTO security.permissions (email, category) VALUES
    ('your email', 'Everything'),
    ('email of the kitchen', 'Food'),
    ('email of the counter', 'Drinks');
```

Write the categories exactly as they are in your table, capital letters included. “Everything” is a word of ours: whoever has it sees every row.

Now, the function. A row gets through if, on the list, your email has its category, or has “Everything”:

```sql
CREATE FUNCTION security.sees_category (@category AS varchar(50))
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN
    SELECT 1 AS allowed
    FROM security.permissions AS p
    WHERE (p.category = @category OR p.category = 'Everything')
        AND LOWER(p.email) = LOWER(USER_NAME());
```

**Be careful:** the policy filters everyone. You too, even if you are an Admin, and the account that runs your load. That is why you are on the list, with “Everything”. Does another person run the load? Put them on it too, the same as you. And if you suddenly see no rows, nothing has been deleted: there is an email missing from the list.

And at last, the policy:

```sql
CREATE SECURITY POLICY security.by_category
ADD FILTER PREDICATE security.sees_category(category) ON gold.sales_summary
WITH (STATE = ON);
```

Look at it yourself first, with this query:

```sql
SELECT category, ROUND(SUM(total_sales), 2) AS sales
FROM gold.sales_summary
GROUP BY category;
```

**What to check:** you get two rows. Food, with 10849.2, and Drinks, with 8154.9. They are the numbers in your plan, the way that SQL writes them: with nothing between the thousands.

#### 5. Share it, and check it

*You are in: Fabric*

The last thing, sharing:

1. In your workspace, click the three dots of the warehouse, and **Share**.
2. Type the emails, and check none of the boxes. Click **Grant access**.
3. In those same three dots, open **Settings**, and then **SQL connection string**. Copy that address, and send it to the two people, with the name of the warehouse.

With that, they get in from their own SQL program, and with their own account. For example, with SQL Server Management Studio, or with the MSSQL extension for VS Code. Ask the kitchen to run the query from before. And the counter, this one, with the units:

```sql
SELECT category, SUM(total_units) AS units
FROM gold.sales_summary
GROUP BY category;
```

**What to check:** each person should get this, and nothing else:

| Who | Which query they run | What they get |
|---|---|---|
| The kitchen | The one for the sales | One row: Food, 10849.2 |
| The counter | The one for the units | One row: Drinks, 5138 |
| The counter | The one for the sales | An error: they cannot read that column |

After that, look at two more things. Your report, which has to open the same as always. And your next load: that it finishes well, and that after it the kitchen and the counter still see their own part.

> **Does any of that fail?** It is not usual: with the café, the gold load and the report went fine. Do they no longer see the table? Run the two `GRANT` lines from [before](#3-give-each-one-their-table-or-their-columns) again: the load may have made it new. Does your report, or your load, give an error? Take the policy away. But first take the two people out of their roles, or they will see every row. It is a little further down, in “How do you undo it?”.

> **When do you use DENY?** When someone already gets in and sees everything: with the Viewer key, or because you checked the SQL box when you shared. Then, instead of giving, you refuse:
>
> ```sql
> DENY SELECT ON gold.sales_summary TO counter;
> ```
>
> It almost always wins. With one exception: if you then give them single columns, with their `GRANT`, they do see those. To take it away, `REVOKE SELECT ON gold.sales_summary FROM counter;`.

> **And masking?** The data is all there, but it comes out covered. Like a store receipt, which only shows the last digits of your bank card. It keeps people from seeing it by accident. But it does not protect it: with patience, and enough questions, it can be guessed. This is how you cover the sales for the counter, instead of closing them off:
>
> ```sql
> ALTER TABLE gold.sales_summary ALTER COLUMN total_sales ADD MASKED WITH (FUNCTION = 'default()');
> GRANT UNMASK ON gold.sales_summary TO kitchen;
> GRANT SELECT ON gold.sales_summary (total_sales) TO counter;
> ```
>
> The first line covers the column. The second uncovers it for the kitchen. With the third, the counter can ask for it, and they get zeros.

> **How do you undo it?** First, stop them from getting in. In the three dots of the warehouse, open **Manage permissions**, and take the two people out. Then, run this:
>
> ```sql
> ALTER ROLE kitchen DROP MEMBER [email of the kitchen];
> ALTER ROLE counter DROP MEMBER [email of the counter];
>
> DROP SECURITY POLICY security.by_category;
> DROP FUNCTION security.sees_category;
> DROP TABLE security.permissions;
> DROP SCHEMA security;
>
> DROP ROLE kitchen;
> DROP ROLE counter;
> ```
>
> Did you put the mask on? You take it off with `ALTER TABLE gold.sales_summary ALTER COLUMN total_sales DROP MASKED;`.

### 15. What closes each door, and your case

<!-- video 4 19:36 -->

<!-- group To finish -->

*Only to read*

Each permission closes its own door, and no other. It is easy to close one, and leave the next one open:

| With this | You close | At this door |
|---|---|---|
| The roles in the model | Rows and columns | The report and the model |
| The SQL permissions: GRANT, DENY, the policy and the mask | Tables, rows and columns | SQL, and nothing else |
| The OneLake roles | Tables, folders, rows and columns | The files |

The café report does not go through the SQL door. That is why a SQL permission closes nothing in it.

And now, what do you give to each person? Find your case:

| Your case | What you do |
|---|---|
| Do they only look at the report? | Share only the report, and let the model use its card: that is [the five steps](#10-the-five-steps-in-fabric) |
| Each person, their own part? | On top of that, [a role in the model](#6-tell-claude-who-looks-at-the-report) |
| Is there a column that they should not see? | Out of the gold table, or [closed off in their role](#12-close-off-a-column) |
| Do they work with the tables? | [A OneLake role](#13-share-only-some-tables). In a warehouse, [GRANT](#14-in-a-warehouse-permissions-with-sql) |
| Do they help you build it? | The [Contributor](#4-the-four-keys-to-the-workspace) key. With it, they see all the data |
| Does a program need to get in? | With its own application account, and not with yours |

- **Service principal.** It is the account of an application. You ask your IT team for it, and you give it permissions as you would to a person. *Like the pass of a supplier: they get in with theirs, and not with yours.*

> **Are you preparing for a Microsoft exam?** What closes each door is on the DP-700, and most of it is on the DP-600 too.

### 16. Five mistakes that are easy to avoid

<!-- video 4 20:30 -->

*Only to read*

| The mistake | How to avoid it |
|---|---|
| Giving someone the Viewer key so that they see the report | [Share only the report](#5-share-the-report). With Viewer, they can also read your tables |
| Thinking that hiding a column protects it | Out of the gold table, or [closed off in their role](#12-close-off-a-column) |
| Testing only with your own account | [Have another person open it](#11-check-it-with-another-person). You see everything, and you never notice |
| Leaving someone without a role | Whoever sees everything has a role too, like the accountants |
| Giving permissions one person at a time | [A security group](#3-who-is-at-the-door-and-how-far-in-they-get). The day someone leaves, nobody remembers to take them away |

### 17. Undo it, in the right order

<!-- video 4 20:50 -->

*Only if you want to stop sharing it*

You do not need this to go on with the guide. But if you undo it one day, the order matters: the roles go last. If you remove them with the card in place, anyone who still has the report sees everything.

#### 1. First, the card

*You are in: Fabric*

You put the model back as it was before step 10:

1. In your workspace, click the three dots of the model, `coffee_sales_model`, and **Settings**.
2. Open **Gateway and cloud connections**. In **Maps to**, choose the option that was there before: you wrote it down.
3. Click **Apply**.
4. Go back to your workspace. In the three dots of the model, click **Refresh now**.

**What to check:** **Maps to** no longer shows your connection. You open the report, and you still see the data. The others should no longer see the data.

> **Did you not write down what was there?** What it comes with is single sign-on. Look in that menu for the option that has it in its name.

> **Does the yellow message of the model come back?** It is because of the roles. It goes away when you remove them, in number 3.

#### 2. Then, stop sharing the report

*You are in: Fabric*

1. In your workspace, click the three dots of the report, `coffee_sales_report`, and **Manage permissions**.
2. Open **Links**, and delete the links.
3. Open **Direct access**. Find each person or each group, and in their three dots, click **Remove access**. Do not remove yourself.
4. Does it ask you about related content? Take that away from them too: it is the model.

**What to check:** there are no links left in **Links**. And in **Direct access** there are only the people with a key to the workspace. Did you make another report for the counter? Do the same with that one.

#### 3. And only then, the roles

*You are in: VS Code · the chat with Claude*

> **You:** Remove the roles
>
> **Claude:** Without roles, whoever can open the report, and sees its data, sees every row. That is why the order matters: first, the card. Then, stop sharing the report. And only then, the roles. Have you already done the first two?
>
> **You:** Yes, both.
>
> **Claude:** Done. The model has no roles now. Whoever can open the report, and sees its data, sees every row.

**What to check:** in Fabric, in the three dots of the model, open **Security**. There are no roles.

#### 4. And the café? Delete it only if you are done

*You are in: VS Code · the chat with Claude*

Are you going to do [stage 7](#7-order-and-trust)? Do not delete the café yet: you go on with it there.

Are you done, and was it only a test? Write: “delete everything”. The guide asks Claude to show you the list of what it created, and to wait for your yes: read it before you answer. It does not touch what it did not create. That is why the card of the workspace and the connection stay: you made them.

**Be careful:** [what is inside goes too](#change-it-or-delete-it), and do not count on getting it back. Take out anything of yours first. And did you make another report for the counter, with the same model? It goes too: Fabric deletes the reports along with their model, and they do not come back. The guide asks Claude to tell you their names first.

**What to check:** if you deleted it, the pieces on the list are no longer in your workspace. The workspace is still there.

> **Do you want to remove the connection too?** In Fabric, at the top right, click the gear, and **Manage connections and gateways**. Select `coffee_sales_card`, and click **Remove**. And the card? You delete it in **Workspace settings**, in **Workspace identity**. It goes at once, without asking you, and it cannot be restored.

### 18. The permissions cheat sheet

<!-- video 4 20:50 -->

*Only to read*

One command works for all of it, `/fabric-starter:data-rules`. Did you forget it? Say it in your own words: it understands you too.

| You want to… | Say it like this |
|---|---|
| Know who can see what | “Who can see what?” |
| Let each person see their own part | “The kitchen, only food. The counter, only drinks. The accountants, everything” |
| Close off a column | “The counter should not see the sales” |
| Open it again | “The counter should see the sales again” |
| Get the five steps in Fabric | “Give me the links to share it” |
| Remove the roles | “Remove the roles”. Before that, the first two steps in [17](#17-undo-it-in-the-right-order) |

Remember three things:

1. There are four doors, and you close each one separately.
2. Does someone see no data? Look at their role, and at the card of the model.
3. Testing with your own account is no good: ask someone else.

Now you know who sees what. But what if someone looks for your report, and does not know which one is right, where its number comes from, or who to ask? Go on to [stage 7](#7-order-and-trust), with the same café.

## 7. Order and trust

You search for sales in Fabric, and three reports come up: Sales, Sales (2) and Sales final. All three are about the café, and they show two different totals. Which one is right? Where does it come from? And who do you ask? At the end of this stage, your report says it by itself, and nobody has to guess.

You say what each piece is → You mark the right one → Anyone can find it

**Tested in Fabric,** except for the label (step 8) and the piece of someone who is gone (19). Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you start,** you need the café already built, the one from [stage 2](#2-your-first-project). Does your report say 19,004.1? Perfect. Does it say 18,751.9? That is the total of the first day, and it works too. A quick reminder: the lakehouse stores your tables, and the last one, gold, is already added up. The model has the totals, and the report shows them. And the pipeline does it all again, with one button. I call each one a piece. Fabric calls them items.

Today you only need one command, `/fabric-starter:data-rules`. The rest you do yourself, on the Fabric website. If you type `/` in the chat and that command is missing, your guide is an older version: [update it](#1-update-the-guide-and-open-a-new-chat).

There are six questions. Is it your first time? Go in order: what you add in steps 3, 4 and 6 is what you look for later, in step 9. Is it all in place already? Go to the question you want:

| Your question | Where it is answered |
|---|---|
| Which one is right? | [Steps 2 to 6](#2-a-name-that-people-understand) |
| Can it leave the company? | [Steps 7 and 8](#7-a-sign-not-a-lock) |
| Where is it? | [Steps 9 to 11](#9-look-for-it-in-the-catalog) |
| What breaks if I change this? | [Steps 12 and 13](#12-follow-the-drawing-lineage) |
| Who touched it? | [Steps 14 to 16](#14-your-question-and-where-to-look) |
| Can I delete the rest? | [Steps 17 to 20](#17-what-comes-back-and-what-does-not) |

> **Do you want to do only the essentials?** There are five of them, and you do not need to ask anyone. They are all together in [the routine](#21-the-routine-in-five-steps).

### 1. What is up to you, and what is not

<!-- video 5 1:29 -->

*Only to read*

In Fabric, not everything is up to you. If a button is missing, most likely someone else runs that part, or it costs extra. You are not doing anything wrong. There are three kinds of things:

| Who | For example |
|---|---|
| **You do it yourself.** Today, at no extra cost | Almost everything in this stage: the names, the descriptions, the contact, the recycle bin and the badge, the mark that says which one is right |
| **You ask an administrator** | What applies to the whole company: two other badges, and the labels, which say how sensitive each piece is |
| **It costs extra** | The license for those labels, and the logs, which write down who does what |

There are three administrators, and each one runs one thing:

- **The workspace administrator.** Runs the folder of your project. If you created the workspace, that is you.
- **The capacity administrator.** Runs the computing power of Fabric. It is whoever bought it, or whoever started the free trial.
- **The Fabric administrator.** Runs Fabric for the whole organization. Here, when I say “an administrator”, it is almost always this one.

Is the organization yours? Then you do the things in the second row too.

The steps that are not for everyone say so under the title: they start with “Only if”. Not your case? Skip them. And the whole list, with who does each thing, is in [the cheat sheet](#23-the-cheat-sheet).

### 2. A name that people understand

<!-- video 5 2:05 -->

<!-- group Which one is right? -->

*Only to read*

The right one stands out in four ways: its name, its description, its contact and its badge. The name is the first thing people read. Look at the three reports from the beginning:

| The name | What is missing |
|---|---|
| Sales | It does not say which sales |
| Sales (2) | It does not say what is different |
| Sales final | It stops being true as soon as someone makes another one |

In your own Fabric there is only the first one, and it has a better name, the one the guide gave it: `coffee_sales_report`. It says which project it belongs to, `coffee_sales`, and which piece it is, `report`. It is like a container in the freezer with its name on the lid: you know what is inside without opening it.

The other two are an example, and you will not find them in your workspace. Someone made them by hand. When you make something by hand, give it a name like that from day one. For example, `coffee_sales_color_test`.

**Be careful:** do not change the names that the guide gave. It uses them to find its pieces. Did you change one? Claude stops, and tells you the name that it had: put it back in Fabric.

### 3. Give each piece a description

<!-- video 5 2:48 -->

*You are in: VS Code · the chat with Claude*

Under the name goes the description: a sentence or two that you can read without opening the piece. The Fabric search looks there too. A good one answers three questions:

| What it has to say | In your report |
|---|---|
| What it is | Café sales, by day and by product |
| Where it comes from | It comes from the gold table |
| How often it changes | It loads every night |

The one for Sales final is empty. So nobody knows why its total is different.

You do not have to write them yourself. Did you close the window? [Go back to your folder and your chat](#when-you-come-back-another-day). Then paste this in the chat. If Claude does not ask you which project, say it yourself: “with Coffee sales”.

```
/fabric-starter:data-rules Give each piece a description
```

Claude writes one for each piece, and one for each total, and shows them to you. Yours will be similar to these:

| Piece | Description |
|---|---|
| `coffee_sales_data` | The café's tables, layer by layer: bronze, silver and gold. |
| `coffee_sales_1_bronze` | Brings the files of sales and products as they come. Only the new ones. |
| `coffee_sales_2_silver` | Cleans the sales and the products: no repeated rows, and each column with its type. |
| `coffee_sales_3_gold` | Joins the sales to their products, and works out the totals of each day. |
| `coffee_sales_pipeline` | The whole load, in order: bronze, silver, gold and the model. |
| `coffee_sales_model` | The café's totals for the reports: sales, units and sales lines. |
| `coffee_sales_report` | The café's sales, by day and by product. |
| Sales, the total | What was sold |
| Units, the total | How many units were sold. |
| Sales lines, the total | How many lines there are in the receipts. |
| `sales_summary`, the table | One row for each day and product, with its totals. |

Are there more? That is normal: the four columns of the table have theirs too, and so do the pieces from stages 4 and 5.

Read them. Claude knows how your project is built. Some things only you know, so tell it: for example, that the sales do not include tax.

Look at the one for your report too. Does it say where it comes from, and how often it changes? If not, ask for it now, before you say yes: “in the report, add where it comes from and how often it loads”. Does Claude ask you how often? Answer “every night”, if you gave it a [schedule](#10-give-it-a-schedule), or “when I start the load”, if you did not.

> **Claude:** I wrote one for each piece, and one for each total. Read them: nothing has changed yet. Are they right?
>
> **You:** For Sales, add: before tax
>
> **Claude:** Changed: “What was sold, before tax”. Shall I put them in?
>
> **You:** Yes
>
> **Claude:** Done. They show in the catalog and in the model.

It takes a couple of minutes: it uploads the model again, and checks that the totals are still the same.

**Be careful:** do not put people's names in a description, or anything sensitive. Some people can read it even if they cannot open the data.

**What to check:** ask in the same chat “which pieces have no description?”. It has to answer that none is missing. In Fabric, you read them in [step 9](#9-look-for-it-in-the-catalog).

> **Did you split the report in stage 6?** Claude has uploaded the model again: check in Fabric that everyone is still in their role. In your workspace, click the three dots of `coffee_sales_model`, and **Security**. Next to each role, in parentheses, you see how many people are in it. Is someone missing? [Put them in again](#3-put-each-person-in-their-role).

### 4. Say who to ask

<!-- video 5 4:12 -->

*You are in: Fabric*

If someone has a question, who do they write to? That is the **contact**, and you set it yourself. First, on the report:

1. Open [app.fabric.microsoft.com](https://app.fabric.microsoft.com). On the left, click **Workspaces**, and open yours, `Tests`.
2. In the list, move the mouse over `coffee_sales_report`. Click its three dots, **More options (...)**, and choose **Settings**.
3. Look for **Contact**, and write who people should ask. Choose just one: a person or, even better, a group, in case someone leaves.
4. Click **Save**.

Do not look for it on the model: the contact is only for reports.

**What to check:** open the report. At the top, inside Fabric, to the right of the tabs, there is a small arrow: click it. The contact is there. If you click it, an email to that person opens.

Now, the workspace, which has its own list. Only an Admin of the workspace can change it. If you created it, that is you:

1. On the left, click **Workspaces** again. Next to `Tests`, click the three dots, and **Workspace settings**. The gear at the top, inside the workspace, works too.
2. Go to **General**, and scroll down to the notifications. **Contact list** is there. If you created the workspace, with the buttons, you are already on it. Add the people who need to know about the changes, and save.

The messages from [step 13](#13-before-you-change-something-look-at-the-impact) go to that list.

> **Is the contact the same as the owner?** No. The owner, **Owner**, is the person who created the piece. Sometimes they are two different people, and sometimes the owner no longer works there. If nobody sets a contact, the one shown is whoever created the report.

### 5. The three badges

<!-- video 5 4:46 -->

*Only to read*

Now, the badge: a mark that says, this is the right one. Fabric calls it **Endorsement**. And there are three:

- **Promoted.** You add it yourself, to recommend something of yours. *Like the shop owner telling you: take this one.*
- **Certified.** Only the people chosen by the administrator can add it. *Like the inspector's stamp.*
- **Master data.** It says which one wins, if there are several. It also depends on the administrator. *Like the official price list: if there are two prices, the one on the list wins.*

| Badge | What you need to add it | Where it goes |
|---|---|---|
| Promoted | To be able to edit the piece. Nothing else | On almost anything you can edit |
| Certified | The administrator has to turn it on and choose you, and you have to be able to edit the piece | On almost anything you can edit |
| Master data | The same as for Certified | On pieces that hold data, such as a model or a lakehouse. Not on a report |

**Be careful:** none of them checks the numbers, or gives permission to get in. A badge is only as good as the person behind it.

### 6. Add the badge

<!-- video 5 5:23 -->

*You are in: Fabric*

Before that, check one thing: that the report says the same as your gold table. Open the report, and look at the total at the top. Then go back to VS Code, and ask Claude in the chat: “what does my gold table add up to?”. If it asks you which project, say “with Coffee sales”. In mine, 19,004.1 in both places. Do they match? Go back to Fabric, and add the badge. Are they different? Do not add it yet: ask Claude why.

![The badge of the model, in five steps. One: the three dots of the model, and Settings. Two: Endorsement and discovery. Three: Promoted, which you can add yourself. Certified and Master data depend on an administrator. Four: the box Make discoverable gets checked by itself: clear it. Five: Apply. Then, the same in the report.](../images/badge-en.svg)

1. Go to your workspace. Click the three dots of the model, `coffee_sales_model`, and choose **Settings**.
2. Look for **Endorsement and discovery**, and open it.
3. Choose **Promoted**.
4. A box gets checked by itself, **Make discoverable**. Clear it.
5. Click **Apply**.
6. Now, the report, `coffee_sales_report`. In its **Settings**, look for **Endorsement**, and choose **Promoted**. Here another box gets checked by itself, **Feature on Home**: clear it too. And click **Save**.

**What to check:** in the list of your workspace, both have their badge, in the **Endorsement** column.

Claude does not do this one. You add the badge, because you are the one who answers for it. And it stays: even if Claude uploads the report or the model again, the badge and the contact are still there.

> **Do you get Try free?** Your account is a free one, and you need the Power BI trial. It is explained in [stage 1](#2-create-your-workspace).

> **Is Certified grayed out?** That means you are not authorized. Next to it there is a link, **How do I get content certified**, about how to ask. If it tells you nothing, ask the administrator. For the café, Promoted is enough.

> **Why clear those two boxes?** With the first one, your whole company finds the model, even people without permission. With the second one, the report shows up on the home page of the people who can see it. The café needs neither. Are they not there? Even better: there is nothing to clear.

First question, answered: the right one is the one with the badge.

### 7. A sign, not a lock

<!-- video 5 6:26 -->

<!-- group Can it leave the company? -->

*Only to read*

The accountants ask you for the sales in an Excel file. Can you send it, or is it for internal use only? Its label tells you, if it has one:

- **Sensitivity label.** It says how sensitive a piece is: public, general, confidential. *Like writing “Private” on the cover of a folder: it warns whoever picks it up, but the folder still opens.*

Inside Fabric, on its own, it does not keep anyone out. That is what permissions are for, the ones from [stage 6](#6-who-sees-what). It is a sign, not a lock.

Where you do notice it is on the way out: the label goes with the file. And if it comes with encryption, which is like a secret code, only people with permission can open it. If the accountants do not have it, they cannot open the file.

| What you take out of Fabric | Does the label go with it? |
|---|---|
| An Excel file, with the data of a chart | ✓ Yes |
| A PDF | ✓ Yes |
| The Power BI Desktop file (`.pbix`) | ✓ Yes |
| A PowerPoint, if you export it as images | ✓ Yes |
| A CSV or a TXT | ✗ No. It goes out with no label and no encryption, and anyone can open it |

No labels at your company? Write it in the description. Ask Claude, as in [step 3](#3-give-each-piece-a-description): “in the report, add: okay to send to the accountants”, or “internal only”.

Second question, answered: before you send anything, look at the label. No label? Look at the description. And if it says nothing, ask the contact.

### 8. Add the label

<!-- video 5 7:35 -->

*Only if your company uses sensitivity labels*

*You are in: Fabric*

Before you look for the button, see if you have the four things it takes. Most of them are not up to you:

| What it takes | Who does it |
|---|---|
| A license for Purview, the Microsoft tool that protects a company's data | Your company. It costs extra. Some Microsoft 365 plans already include it |
| The labels, created and published for you | Someone in security |
| A setting turned on: **Allow users to apply sensitivity labels for content** | The Fabric administrator |
| Power BI Pro or Premium Per User, and permission to edit the piece | You |

Is it missing, or grayed out? That is normal: one of the four is missing. Ask your IT team: “do we use sensitivity labels in Fabric, and can I add them?”. And go on with the guide: you do not need them for anything else.

Do you have all of them? Start with the model:

1. In your workspace, click the three dots of `coffee_sales_model`, and choose **Settings**.
2. Look for the sensitivity section, and choose the label. If there is a button to save, click it.
3. Do the same with the report. You can also do it with the report open: click the label shown at the top, in the header.

Each new report that you make from that model gets the same label. Check the ones you already have, one by one.

**What to check:** open the report. Its label is at the top, in the header.

Does your company put one on everything new? In my test, what Claude created came with it. Check if it does in yours too.

> **Did the piece already have another label?** Ask before you change it. Some companies add a lock to the label, and someone could be left out.

### 9. Look for it in the catalog

<!-- video 5 8:52 -->

<!-- group Where is it? -->

*You are in: Fabric*

The person who runs the kitchen wants to see the report, but does not know which workspace it is in. OneLake is the drive of Fabric, where the data is stored. And it has a catalog:

- **OneLake catalog.** It tells you what there is, and where. *Like the one in a library: a card for each book.*

Look for it yourself:

1. In the bar on the left, click **OneLake**. **OneLake catalog** opens, on the **Explore** tab.
2. The list starts with the data only. Above it is the filter for the type of piece: open it, go to the group for insights, **Insight types**, and check **Report**. Now you see only the reports.
3. In the search box of the catalog, type `sales`. Do it after the filter: when you change the group, the box is cleared.
4. Look next to each name: there you see its workspace, in **Location**, and its badge, in **Endorsement**. The owner, **Owner**, is empty: that is normal for reports.
5. Click `coffee_sales_report`. Its card opens, and in **Contact** you see who to ask.
6. And the description? The card of a report does not show it. The search at the very top does: on the right, click the magnifying glass, **Search**. On some screens it is a box, in the center.
7. Type `coffee_sales_report`, and press **Enter**. A list opens, and under each name you see its workspace, its description and its badge.

**What to check:** the card has the contact from step 4, and the badge from step 6. And the search at the top shows the description from step 3. Did you just add it, and it is not there? Wait a couple of minutes, and search again.

That search is on every page of Fabric, and it looks in the names and in the descriptions. That is why it matters to write them well. The box in the catalog only looks in the names.

Do the same before you create a new report. If there is one already, you save yourself a “Sales (2)”. Do you want to see only what has a badge? In the catalog, on the left, click **Endorsed items**.

> **Is the report not there?** Check the filter again: it has to be on the reports. And on the left, choose **All workspaces**. Is it still missing? You may not have permission: the catalog does not hand out keys.

> **What about the model?** It is in the other group, the one with the data, which is how the list starts. Its card does show the description, and its owner and its tables too.

> **What about the data that never stops arriving?** It has its own list, the Real-Time hub. It is in the bar on the left, in **Real-Time**. At the café, you will only find something of yours there if you built the live sales with an Eventstream, in [stage 5](#3-the-three-ways-in). If not, nothing will show, and that is fine. What else there is on that page is in [stage 17](#9-the-real-time-hub).

### 10. See what is missing

<!-- video 5 9:43 -->

*You are in: Fabric*

The catalog has another tab that looks at what is yours: it tells you what is missing, and how to fix it. It is like the librarian's check: which books have no card.

When you open it, it creates a report and a model in your personal workspace, **My workspace**. The tab uses them: leave them as they are.

1. On the left, click **OneLake**, and then the **Govern** tab. The first time, it takes a while, and a window comes up to introduce it: close it.
2. Do you run Fabric at your company? Choose **My data estate**: that is what is yours. If you do not run it, you do not have to choose anything.
3. Look for **Recommended actions**. Each card is something that is missing, such as a description or a badge.
4. Click a card. A page opens, and it tells you why it matters, how to fix it and which pieces they are.

**What to check:** no piece of the café shows up without a description. Is there one that you have already fixed? Click **Refresh**, next to where it says when the data was last updated.

> **No Govern tab?** It arrives region by region: maybe not to yours yet. You do not need it to go on.

> **And the third tab?** It is **Secure**. It shows who has a key to your workspaces: it is [stage 6](#6-who-sees-what), on one screen.

### 11. Four ways to keep things in order

<!-- video 5 10:26 -->

*Only to read*

With three reports, you can get by. With three hundred, you need some order. And there are four ways to do it:

| Way | What for | Who |
|---|---|---|
| Folders | To order your workspace inside. They are great for what you make by hand | You |
| Task flow | A drawing with the steps of your project. You make it yourself: its arrows are not the data | You |
| Domains | To group whole workspaces. They are like the floors of a department store | An administrator creates them |
| Tags | Words to filter by, such as kitchen or sales | An administrator makes the list, and you choose which ones to use |

None of them hides anything: they bring order, not permissions. And do not mix up a tag with the sensitivity label: a tag is only for finding things.

> **How do you make a folder?** In the three dots of the piece that you want to put away, click **Move to**. There, click **New folder**, give it a name and create it. Go into it, and click **Move here**. It works with the pieces from the guide too: Claude still finds them.

> **How do you make a task flow?** It is in your workspace, above the list. Choose one that is already made, **Select a predesigned task flow**, or start your own with **Add a task**. Is it in the way? The arrows next to it hide it.

> **How do you add a tag?** In the three dots of the piece: **Settings**, **Tags** and **Select tags to apply**. Nothing to choose from? The administrator has not made the list yet.

Third question, answered: it is in the catalog, as long as someone described it well.

### 12. Follow the drawing: lineage

<!-- video 5 11:21 -->

<!-- group What breaks if I change this? -->

*You are in: Fabric*

There is still a mystery. Why does Sales final have a different total? That is what lineage is for:

- **Lineage.** A drawing that connects each piece to the one that gives it the data. *Like tracing a dish back to where each ingredient comes from.*

There is nothing to turn on:

1. Go to your workspace.
2. Click the three dots of any piece, and **View workspace lineage**.
3. Look for the card of `coffee_sales_report`, and follow the lines back.
4. Are there many cards? Click the arrow at the bottom right of the one for the report. Its path lights up, and the rest goes dim.

**What to check:** the report comes from the model, `coffee_sales_model`. And the model, from your lakehouse, `coffee_sales_data`.

With the three reports from the beginning, this is how the mystery is solved:

| Report | Where it comes from | Its total |
|---|---|---|
| The right one, `coffee_sales_report` | From the model of the guide, which reads your lakehouse | 19,004.1 |
| Sales (2) | From the same model. It is just a copy | 19,004.1 |
| Sales final | From a different model, which reads an Excel file that someone saved | 18,751.9 |

That total is the one from the first day: nobody has updated that file since. The sum is not wrong: it is old. And it was called final. Does yours show 18,751.9 too? That is fine: you only have the first day.

### 13. Before you change something, look at the impact

<!-- video 5 12:13 -->

*You are in: Fabric*

Now, the other way around. In the gold table, you want to rename a column: category becomes type. Who does that affect?

- **Impact analysis.** The list of what depends on a piece. *Like asking which dishes use an ingredient, before you change it.*

Looking does not change anything. Try it with the café:

1. In the lineage, look for the card of your lakehouse, `coffee_sales_data`.
2. That card has two icons. One is the arrow that lights up its path, the one from step 12. Click the other one: it opens the impact analysis.
3. Choose **All downstream items**. The other tab, **Child items**, only shows the first level.

**What to check:** you see the model, `coffee_sales_model`, and its report, `coffee_sales_report`. Those are the ones you would have to check. The SQL analytics endpoint shows up too: it is another door to read your tables, and it comes with the lakehouse.

Right from there you can let people know by email, with **Notify contacts**. You write the message, and click **Send**.

**Be careful:** it is a real email. It goes, with your name on it, to the contact lists of all the workspaces that show up, the ones from [step 4](#4-say-who-to-ask). If you are only trying it out, do not send it.

The drawing helps a lot, but it does not know everything:

- **It does not say which column.** It goes piece by piece: it tells you that the model uses your lakehouse, and nothing else.
- **Lineage does not show who uses your pieces in other workspaces.** You only see that in the impact analysis. The other way around, it does: if one of your pieces reads from another workspace, you see it in the drawing, with the name of that workspace on its card.
- **What you cannot see shows up without its name.** It says **Limited access**. Something there depends on yours, so ask.
- **Fabric does not warn you.** Do not count on it when you change a table: check it yourself first.

My advice: add new columns, and keep the ones you have.

Fourth question, answered: whatever is on the impact list. So let people know first.

### 14. Your question, and where to look

<!-- video 5 13:48 -->

<!-- group Who touched it? -->

*Only to read*

Did the load fail? Who opens your report? Who shared Sales final? You can find out, but each answer is in a different place. Find your question:

| Your question | Where to look | Who looks |
|---|---|---|
| Did anything fail? How long did it take? | In **Monitor**, [step 15](#15-see-if-it-went-well-monitor) | You |
| Who opens my report? | In its usage metrics: they are point 1 of [step 18](#18-retire-a-report-and-delete-it-later), and they work for any report. They keep 30 days | You, with Power BI Pro |
| Who changed a notebook? | In its **History**, right there in the notebook | You |
| Which line changed? | In Git, [stage 8](#8-your-versions-with-git) | You |
| Who read the data? | In OneLake diagnostics | You, if it was already on |
| What did people ask with SQL? | In the SQL audit logs | You, if they were already on |
| Why is it slow, and since when? | In workspace monitoring. It keeps 30 days | You, if it was already on |
| Who shared or deleted a report? | In the audit of Purview, the Microsoft tool that protects a company's data. It keeps 180 days | You ask whoever runs it |
| Who is using up the capacity? | In **Fabric Capacity Metrics**. It keeps 14 days | You ask whoever runs the capacity |

The three that say “already on” are off by default. You turn them on in [step 16](#16-the-cameras-are-off-by-default).

When you have to ask someone, give them three things: the day, the time and the name of the piece. Without them, they cannot find it.

> **Did you start the free trial?** Then you run the capacity, and the last row is yours too.

### 15. See if it went well: Monitor

<!-- video 5 14:24 -->

*You are in: Fabric*

Always start here. There is nothing to turn on, and it does not cost extra.

1. In the bar on the left, click **Monitor**. You see a list of what ran, like last night's pipeline.
2. Look for `coffee_sales_pipeline`, and see how it ended. **Succeeded** means that it went well, and **Failed**, that it failed.
3. Did it fail? Click its name. Inside you see its steps, and the reason.

**What to check:** you see `coffee_sales_pipeline`, and it says **Succeeded**.

> **Is your page the new one, or the usual one?** On the usual one, each line is a load, with its time. To see how long it took, check that column in **Column options**. The new one is in preview, which means that it is still being tested, and it is called **Job runs**. There, each line is a piece: how it ended the last time, and how long it takes on average. The other times, and the reason if it failed, are inside, in **Run history**. You go in with **Try it now**, and you go back with **Back to legacy Monitor hub**.

> **Is the one you want missing?** The new page starts with the last 24 hours: change it in **Time**. On the usual one, check **Filter**. And neither of them updates by itself: click **Refresh** or **Reload**.

> **And without leaving your workspace?** In its list, the **Next refresh** column says when your pipeline is due. If the load of the model fails, there is a red warning next to its date. Did the pipeline fail when you started it from inside? At the bottom, in **Output**, click the icon next to **Failed**: the reason is there.

You can also ask Claude, in the chat: “has the load of Coffee sales failed?”. It tells you which piece failed, and why: it is [step 12 of stage 4](#12-if-it-fails-ask-why). And if the load has a [schedule](#10-give-it-a-schedule), Fabric can warn you even with your computer off: that is [the email](#11-ask-for-an-email-if-it-fails).

> **Do you want warnings about other things, such as a load that takes too long?** For that, Fabric has another piece, **Activator**. It costs extra, and it needs workspace monitoring turned on, the one in the next step. For the café, the email is enough. Do you want to try a simple rule, without that monitoring? It is in [stage 17](#10-have-it-tell-you).

### 16. The cameras are off by default

<!-- video 5 14:56 -->

*Only to read*

There are three more logs, and they are like the cameras in a building. All three are off by default, and a camera cannot record the past. If you turn it on after the problem, yesterday is not there.

| The camera | What it records | Where you turn it on |
|---|---|---|
| OneLake diagnostics | Who reads the data | In **Workspace settings**, **OneLake** and **Add diagnostic events to a lakehouse**. Before that, create a separate lakehouse to store them |
| SQL audit logs | What people ask with SQL | In your warehouse, if you have one: **Settings** and **SQL audit logs** |
| Workspace monitoring | What runs, in much more detail than the page in step 15 | In **Workspace settings** and **Monitoring**. Before that, the administrator has to turn on three settings. It is in preview |

The first one does not tell you everything. When someone reads the data with a Fabric tool, it writes down that they got in, but not what they looked at: that is in the logs of that tool.

Do you turn them all on, just in case? No, for two reasons:

1. They use capacity or storage, and that costs money.
2. They write down what each person does: who, what and when.

For the café, Monitor is plenty. Is your data sensitive? Decide now, with your security team, and not once something has happened.

> **Has something already happened, and they were off?** You still have Monitor and the Purview audit, the ones in the table of [step 14](#14-your-question-and-where-to-look).

Fifth question, answered: you can find out who touched it, if something was writing it down.

### 17. What comes back, and what does not

<!-- video 5 15:51 -->

<!-- group Can I delete the rest? -->

*You are in: Fabric*

Sales (2) and Sales final have to go. Just delete them? Wait: first, see what happens if you make a mistake. Your workspace has a recycle bin, but it does not keep everything.

**The delete window itself tells you whether it comes back.** Read it before you say yes. Does it talk about the recycle bin? It comes back. Does it say that it is deleted permanently? It does not.

| What you delete | What the window says | Does it come back? |
|---|---|---|
| A notebook, a lakehouse or a pipeline | That it goes to the recycle bin | ✓ For 3 days, and you bring it back yourself |
| A report | That it is deleted permanently | ✗ No |
| A model | That it is deleted permanently, with all its reports | ✗ No, and neither do its reports |
| The whole workspace | That it is deleted permanently, but after 7 days | ✓ For those 7 days, and only the Fabric administrator can bring it back |

The administrator can change those days, and turn the bin off. The files of a lakehouse have a bin of their own: it is in [step 20](#20-the-workspace-settings).

Try the recycle bin before you need it, with a piece that does not matter:

1. In your workspace, click **New item**, and choose **Notebook**. Name it `recycle_test`. If it does not ask you, click the gear at the top, **Settings**, and change it in **Name**.
2. Go back to your workspace. Click the three dots of `recycle_test`, and **Delete**. Read the window: it talks about the recycle bin. Then say yes.
3. On the page of your workspace, at the top right, next to **Manage access**, click **Recycle bin**. Your notebook is there, with the days that it has left.
4. Select it with the circle on its left, and click **Restore**, in the bar at the top.

**What to check:** `recycle_test` is in the list of your workspace again. Now you can delete it.

**Be careful:** do this test with that notebook, and never with a piece of the café. And do not click **Delete permanently**: there is no way back from that.

The recycle bin is in preview: Microsoft says it plans to add more pieces. So trust what the window says.

**What you had shared does not come back.** A lakehouse comes back whole, with its tables and its files. But you have to share it again, also with the card from [stage 6](#6-who-sees-what). A pipeline does come back as it was: with its schedule, turned on, and with its failure email.

> **Are there notebooks in the bin that are not yours?** The ones that start with `fabric_starter_look_` belong to Claude: it looks at your tables with them. They go away by themselves, after 3 days.

> **What if you delete the café's report by mistake?** It does not come back, but the guide made it: ask Claude to build it again. The new one has another link. Then do [the routine](#21-the-routine-in-five-steps) again. What if it is the model? Ask for both, the model and the report. If you split it in [stage 6](#6-who-sees-what), do its steps in Fabric again too: the roles come back with nobody in them.

### 18. Retire a report, and delete it later

<!-- video 5 16:28 -->

*Only if you have a report that you no longer need*

*You are in: Fabric*

With the café just built, there is nothing to retire. Come back here the day you need it. A report does not come back, so you retire it first, and delete it later:

1. **See if anyone opens it.** In your workspace, click the three dots of the report, and **View usage metrics report**. When it tells you that they are ready, at the top right, click **View usage metrics**. Does the page talk about 90 days? It is the old one: at the top right, turn on **New usage report**, and click **View usage metrics** again. **Report opens** is how many times it was opened, over the last 30 days.
2. **Ask its contact.** If nobody set one, you see whoever created the report.
3. **Say it in the name.** In **Settings**, where you set the contact, call it “DO NOT USE · Sales final”. In the description, say which one is right: “Do not use. The right one is coffee_sales_report”. And save.
4. **Wait a couple of weeks.**
5. **Nobody misses it? Delete it.** Click its three dots, and **Delete**. But only the report.

**What to check:** the one you did not need is gone from your workspace, and the good one opens as always.

**Be careful:** if you delete a model, you lose all its reports too. And the model behind Sales (2) is ours. Delete the one behind Sales final once no report uses it.

> **Are the metrics missing, or empty?** You need Power BI Pro, or Premium Per User, and to be able to edit the report. And the administrator can turn them off. You do not have them? Go on with point 2. Is everything zero? Today's visits do not count: look again tomorrow. And they are in preview: that screen can change.

> **Did the guide make it?** Then do not change its name, or delete it by hand. [Tell Claude](#change-it-or-delete-it).

Sixth question, answered: yes, you can delete it, but retire it first.

### 19. Take over the piece of someone who is gone

<!-- video 5 17:11 -->

*Only if the owner of a piece is gone*

*You are in: Fabric*

Who do you ask about Sales final? Nobody set a contact, so you see whoever created it, and that person no longer works at the café. That is a risk: if the owner leaves, or does not sign in for 90 days, their pieces may stop working. If you can edit a piece, you can make it yours. Is it a report, like Sales final, or a model? With those, it is different: go to the table below. With the rest:

1. In your workspace, click the three dots of the piece, and **Settings**.
2. Open **About**.
3. Click **Take over**.
4. The schedule and the connections do not come with it. Go over them, and set them up with your account.

**What to check:** you see the message “Successfully took over the item”. And in the catalog, the owner is now you.

With some pieces, something changes:

| The piece | What changes |
|---|---|
| A model | The button is also called **Take over**, but it is at the top of its settings page. Click the three dots of the model, and **Settings**, as in [step 6](#6-add-the-badge) |
| A report | These points do not work: the button in **About** is not for reports, and Microsoft does not say where theirs is. Make its model yours, as in the row above: it is the one that reads the data, and the one that may stop loading. And on the report, set a contact who still works there, as in [step 4](#4-say-who-to-ask) |
| A pipeline | Then make a small change, and save it. And its notebooks are taken over separately, one by one |

### 20. The workspace settings

<!-- video 5 17:47 -->

*You are in: Fabric*

One last stop: the workspace settings. They are like the electrical panel at home: you hardly ever touch it, but you should know where it is. Only an Admin of the workspace can change them.

1. On the left, click **Workspaces**. Next to `Tests`, click the three dots, and **Workspace settings**.
2. Go to **OneLake**, and there, to **General**. Check that **Enable file-level soft delete** is on. Is it off? Turn it on. It is another recycle bin, the one for files: it keeps them for 7 days. You bring them back with another program, Azure Storage Explorer.
3. Leave the rest as it is. This is what there is:

| The setting | Where it is | Do I touch it? |
|---|---|---|
| Shortcut cache | In **OneLake**, in **General** | Leave it alone. It is for data in another cloud: the café does not need it |
| Domain | In **General**, where the name of the workspace is | Only if your company uses them. It says which domain your workspace is in |
| Airflow | In **Data Factory**, **Apache Airflow Runtime Settings** | Leave it alone. It chains tasks, for people who code in Python. If you turn it on, it costs money |
| Spark | In **Data Engineering/Science**, **Spark settings** | Leave it alone. It is the engine that runs your notebooks |

**What to check:** the recycle bin for files is on. You have not changed anything else.

> **Why not choose a Spark of your own?** The one that comes with Fabric is like a taxi at the stand: it usually leaves in 5 to 10 seconds. One of your own takes about 3 minutes to arrive. Your notebooks already use the taxi.

### 21. The routine, in five steps

<!-- video 5 18:43 -->

<!-- group Make it presentable -->

*You are in: Fabric*

Where do you start? It is five steps, and in a few minutes the café is presentable. You do not need to ask anyone. Did you come here in order? Then you have almost everything: only the one about the email is left to check.

| What | Where it goes | How to do it |
|---|---|---|
| The descriptions | On each piece, with Claude | [Step 3](#3-give-each-piece-a-description) |
| The contact | On the report and on the workspace | [Step 4](#4-say-who-to-ask) |
| The badge, Promoted | On the model and on the report | [Step 6](#6-add-the-badge) |
| The email that warns you if the load fails. It only works if the load has a [schedule](#10-give-it-a-schedule) | On the pipeline | [Step 11 of stage 4](#11-ask-for-an-email-if-it-fails) |
| A look at what is missing | In the catalog, in **Govern** | [Step 10](#10-see-what-is-missing) |

**What to check:** search for `sales` again, with the search at the very top, the one from [step 9](#9-look-for-it-in-the-catalog). Your report stands out: it has its badge, and under its name it says what it is and where it comes from. And who to ask? That is on its card in the catalog.

### 22. Three mistakes that are easy to avoid

<!-- video 5 19:27 -->

*Only to read*

| The mistake | How to avoid it |
|---|---|
| Thinking that the sensitivity label locks the door | Inside Fabric, the label warns people. Permissions lock the door, the ones from [stage 6](#6-who-sees-what) |
| Deleting a report because, after all, there is a recycle bin | A report does not go to the bin, and the delete window says so. [Retire it first](#18-retire-a-report-and-delete-it-later) |
| Changing a column without checking who uses it | [Impact first](#13-before-you-change-something-look-at-the-impact) |

### 23. The cheat sheet

<!-- video 5 19:50 -->

*Only to read*

What you ask Claude for:

| You want to… | Say it in your own words | Or with the command |
|---|---|---|
| Know which pieces have no description | “Which pieces have no description?” | `/fabric-starter:data-rules` |
| Have Claude write them | “Give each piece a description” | `/fabric-starter:data-rules` |
| Know who can see what | “Who can see what?” | `/fabric-starter:data-rules` |
| Know if the load failed | “Has the load of Coffee sales failed?” | `/fabric-starter:table-care` |

The contact, the badge, the lineage and the recycle bin are yours, in Fabric:

| Your question | Where to look |
|---|---|
| Which one is right? | In its badge, and in its description |
| Can it leave the company? | In its label. No label? In the description. And if it says nothing, ask the contact |
| Where is it? | In the OneLake catalog |
| What breaks if I change this? | In the impact analysis |
| Who touched it? | In the [table of step 14](#14-your-question-and-where-to-look). Start with Monitor |
| Can I delete the rest? | The [delete window](#17-what-comes-back-and-what-does-not) tells you whether it comes back. With a report, retire it first |

> **Who does each thing?** Here it is, all together:
>
> | Who | What |
> |---|---|
> | **You do it yourself.** Today, at no extra cost | [Names](#2-a-name-that-people-understand) and [descriptions](#3-give-each-piece-a-description). [The contact](#4-say-who-to-ask). [The badge, Promoted](#6-add-the-badge). [The catalog](#9-look-for-it-in-the-catalog) and [Govern](#10-see-what-is-missing). [Folders and the task flow](#11-four-ways-to-keep-things-in-order). [Lineage](#12-follow-the-drawing-lineage) and [impact](#13-before-you-change-something-look-at-the-impact). [Monitor](#15-see-if-it-went-well-monitor) and [the warning email](#11-ask-for-an-email-if-it-fails). [The recycle bin of the workspace](#17-what-comes-back-and-what-does-not). [Taking over the piece of someone who is gone](#19-take-over-the-piece-of-someone-who-is-gone) |
> | **You ask an administrator** | [The badges Certified and Master data](#5-the-three-badges). [Sensitivity labels](#8-add-the-label). [Domains and tags](#11-four-ways-to-keep-things-in-order). [The Purview audit](#14-your-question-and-where-to-look). [Restoring a whole workspace](#17-what-comes-back-and-what-does-not) |
> | **It costs extra** | [The Purview license](#8-add-the-label). [OneLake diagnostics, the SQL audit logs and workspace monitoring](#16-the-cameras-are-off-by-default). [Airflow](#20-the-workspace-settings), if you turn it on |

Six questions, and all six have an answer. And if one Monday the report shows a different number? You find the line that changed, and go back. That is Git, [stage 8](#8-your-versions-with-git).

## 8. Your versions, with Git

On Friday, the café report said 19,004.1. On Monday it says 20,904.51, and nothing else was sold: somebody changed something. At the end of this stage you know how to see what has changed, and how to go back to what worked. And if you want, you have a copy outside your computer.

You save a version → You look at what has changed → You go back to what worked

**Tested in Fabric,** except for creating the account and the repository on GitHub, and signing in for the first time (steps 10 and 11), the part for teams (13 to 15: it needs a setting that I could not turn on) and the other files (16). Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you start,** you need a project that is already built. Here we go on with the café, as we left it in [stage 4](#4-loads-that-run-by-themselves). Have you only done [stage 2](#2-your-first-project)? That works too, with a different total: 18,751.9 instead of 19,004.1.

The command of this stage is new: `/fabric-starter:save-versions`. If you type `/` in the chat and it is missing, your guide is an older version: [update it](#1-update-the-guide-and-open-a-new-chat).

You do not need all the steps. It depends on who you work with:

| Your case | Your steps |
|---|---|
| You work alone | 1 to 9. You do not need any other account |
| You also want a copy in the cloud | [10](#10-create-your-repository-on-github) and [11](#11-upload-your-versions) as well |
| You are a team | 1, 2 and 10. Then, from [12](#12-fabric-and-git-for-teams) to 15 |
| You use Power BI Desktop or a warehouse, or you are preparing an exam | [16](#16-the-other-files) as well |

### 1. Saved games

<!-- video 6 1:35 -->

<!-- group Understand Git -->

*Only to read*

You probably have a folder like this one: `budget`, `budget_2`, `budget_2_the_good_one`. With one file, you can manage. With a Fabric project it is harder: besides the lakehouse, which keeps the data, there are six pieces (three notebooks, the model, the report and the pipeline), and each one can change on its own.

Think of a video game. Before the hard part, you save your game. Did it go wrong? You open that save, and you are back at that point: you do not start from scratch. **Git** is that, for the files in your project: a program that keeps your saved games. It keeps them all, because a new one does not replace the last one. And it compares them: it shows you which line changed from one to the next.

Git has a lot of strange words. Three are enough:

- **Repository.** Your project folder, with all its versions inside. *Like the box where you keep all your saved games.*
- **Version (commit).** How your project was at one moment. It has its date, and a name that you give it. *Like a saved game.*
- **History.** The list of all your versions, in order. That is where you find the one you want. *Like the “Load game” screen.*

On the buttons of Fabric and GitHub, a version is called a **commit**. It is the same thing.

### 2. The recipe, not the dish

<!-- video 6 2:26 -->

*Only to read*

This is the most important thing in the stage. In a game, a save keeps everything. Here, it does not: Git saves the recipe, and not the dish.

- **Recipe.** The code in your notebooks, the pipeline, the formulas in the model and how the report is made. This does go in the version, and so does your plan: what you agreed on with Claude at the start. *Like the sheet that says how many eggs it takes.*
- **Dish.** Your data. The sales stay in their tables, in Fabric: they do not go in the version. *Like the omelet that is already on the table.*

The permissions, the schedules and the people in each role do not go in it either. A role says who sees which rows, and it is in [stage 6](#6-who-sees-what). All of that stays in Fabric, as it was.

Two things come out of this. Keep them in mind, because you will need them later:

1. **It is not a backup of your data.** If your tables are deleted one day, Git does not have them.
2. **Going back does not touch your data.** The recipe comes back. For the dish to change, you have to cook it again, and that is [step 8](#8-run-the-full-load-again).

### 3. Check that you have Git

<!-- video 6 2:55 -->

<!-- group Save and go back -->

*You are in: VS Code · the terminal*

Git and GitHub have almost the same name, and at first we all mix them up:

- **Git** is a program, and it is on your computer. Your versions stay in your project folder: no other account, and no need to ask for permission.
- **GitHub** is a website that keeps a copy. It is optional, and it comes in [step 10](#10-create-your-repository-on-github).

You installed Git with everything else, in [stage 1](#2-install-what-you-are-missing). Check that it is there. Open VS Code and, at the top, **Terminal → New Terminal**. Paste this line, and press Enter:

```powershell
git --version
```

**What to check:** you see `git version`, and a number after it. Any number is fine.

> **Does it say in red that it does not know it?** Git is missing. Paste this line in the same terminal, and wait until it ends:
>
> ```powershell
> winget install Git.Git
> ```
>
> Close VS Code completely, and open it again. If you do not, it cannot find what you have just installed. Then do this step again. Do you have a Mac? Your line is `xcode-select --install`.

### 4. Save the first version

<!-- video 6 3:32 -->

*You are in: VS Code · the chat with Claude*

First, look at your report. In Fabric, open your workspace, **Tests**, and click `coffee_sales_report`. The total of Sales, for the café, is 19,004.1. That number is going to be in the name of the version: that way, you will know that it was the good one.

Did you close the window? [Go back to your folder and your chat](#when-you-come-back-another-day). Then paste this command. It does what its name says. If Claude does not ask you which project, say it yourself: “with Coffee sales”.

```
/fabric-starter:save-versions
```

> **Claude:** Which project? The name of its folder is enough.
>
> **You:** Coffee sales
>
> **Claude:** This project has no versions yet. I can save the first one: the code of your six pieces and your plan, here, in your folder. The data is not saved. What name should it have? Something that you will understand in a few months.
>
> **You:** Everything works: 19,004.1
>
> **Claude:** Version 1, saved: six pieces and the plan. Your folder is now a Git repository, and nothing has changed in Fabric. The data, the permissions, the people in each role and the schedules are not in the version: they stay in Fabric, as they were.

You have your first saved game. Claude read each piece, as it is now in Fabric, and left a copy in your project folder, on your computer. It takes less than a minute.

**When do you save the next one?** Git does not save on its own: you ask for it, with a “save a version”. Do it when something works, and before you touch something that makes you nervous. If nothing has changed since the last one, Claude tells you, and does not save the same one again.

**What name do you give it?** “Changes” will tell you nothing. “Added a total for each month” will.

**What to check:** Claude says “Version 1, saved”, and how many pieces it has.

> **Do you get more than six pieces?** It is normal. If Claude looks after your tables, or you have live data, their pieces count too.

> **Does it say that it has seen a password, a key or an email address?** It has not saved anything, and it tells you in which notebook it is, in which cell and in which line. Take it out of there, and ask again. Was the password a real one? First, change it where it is used. Is it an email address that has to be there, as in a pipeline that sends messages? Then you cannot save versions of that project. And do not count on it completely: it can miss one. The safest thing is never to write them in a notebook.

### 5. Change one line, to try it

<!-- video 6 4:55 -->

*Only if you want to live it in your project*

Somebody is going to put the tax inside Sales, and it is going to be you. Then you fix it, in steps 6 to 8. Would you rather read it? Jump to [step 6](#6-ask-what-has-changed).

**Be careful:** do it only with the café, never with a real project. And save version 1 before, because it is the one that will get you out of here.

#### 1. Change the calculation

*You are in: Fabric*

1. Open your workspace, **Tests**, and click the notebook `coffee_sales_3_gold`.
2. The code comes in boxes, which are called cells. Go down to about the sixth one, and find the line that starts with `SUMS`. It says how each total is worked out.
3. In that line, find the word `price`. After the quote mark that closes it, and before the parenthesis, write `* 1.10`.
4. Do not run it. The notebook saves itself: wait 20 seconds, check at the top that it is saved, and close it.

The line has to look like this:

```python
SUMS = [["total_sales", "(`units` * `price` * 1.10)"], ["total_units", "`units`"], ["total_sales_lines", "1"]]
```

> **Have you only done stage 2?** There is no line with `SUMS`. A little further down, find the one that ends in `.alias("total_sales"),` and write the same, in the same place. And your numbers will be different: 20,627.09 where it says 20,904.51 here, and 8,806 and 364 where it says 8,932 and 370.

#### 2. Load it all again

*You are in: VS Code · the chat with Claude*

The report does not know it yet: you changed the recipe, and not the dish. Ask Claude for it, as in [stage 4](#9-load-it-twice-without-fear):

> **You:** Do it all again, from the beginning
>
> **Claude:** I will build silver and gold again, with all the files that bronze keeps. It takes longer than a normal load. Should I do it?
>
> **You:** Yes

The full load takes about four minutes. When it ends, Claude tells you that somebody changed gold by hand, and that with your plan the total would be 19,004.1. It is right: it was you. Leave it like that: you fix it in step 7.

**What to check:** open the report, and refresh the page. Sales says 20,904.51. Units and Sales lines are the same as before: 8,932 and 370.

### 6. Ask what has changed

<!-- video 6 5:18 -->

Monday comes, and Sales says 20,904.51. The units are the same, so it is the calculation that changed. Without versions, you have to open the pieces one by one, and remember how they were. With versions, you ask.

#### 1. Say it just like that

*You are in: VS Code · the chat with Claude*

> **You:** The report says 20,904.51, and on Friday it said 19,004.1. What has changed?
>
> **Claude:** One piece, since version 1: `coffee_sales_3_gold`, the gold notebook. It was changed in Fabric, and it is one line. Before, units × price. Now, units × price × 1.10. It looks like somebody put the tax inside Sales. Should I save this change, or go back to version 1?

Claude compares what is in Fabric today with your last version, and shows you the line. Multiplying by 1.10 adds ten percent: that is the tax.

Do not answer yet. That is [step 7](#7-go-back-to-version-1).

**What to check:** Claude names only one piece, the gold one, and shows you how it was and how it is. Did you skip step 5? Then it tells you that nothing has changed since version 1.

> **Has nothing changed, and the number is different?** Then it is not the code: it is the data. Ask it: “what did the last load bring?”.

#### 2. Look at who did it

<!-- video 6 5:40 -->

*You are in: Fabric*

Claude does not know that: your versions do not show it. You look for it in the notebook itself:

1. Open `coffee_sales_3_gold`. Claude gives you the link.
2. At the top right, click **History**. Fabric keeps this history, not Git: everyone's changes are saved there, every few minutes.
3. On the list, each change has its time, and who made it. Does one say that it was saved from a public API? That was Claude. Click a change, and it shows you the two versions, side by side.
4. Only look. Above the old version there is a button, **Restore**. Do not click it: Claude does that for you, in step 7. Then close the tab of the notebook, because Claude is going to write to it.

And ask nicely. Maybe the change was needed, and it was only in the wrong place.

**What to check:** if you did step 5, your change is on the list, with its time. Is it not there? Fabric writes them down every five minutes: wait a little.

### 7. Go back to version 1

<!-- video 6 6:00 -->

*You are in: VS Code · the chat with Claude*

Did you skip step 5? Then there is nothing to undo. Read this step and step 8, so that you know how it goes, and go on with [step 9](#9-look-at-the-history).

Claude gave you a choice: save the change, or go back. Answer:

> **You:** Go back to version 1
>
> **Claude:** Done. First I saved what is there now: it is version 2, in case you want it. Then I put the code of version 1 back in Fabric, only in gold, and that is version 3. The report still says 20,904.51, and nothing has failed: the recipe is back, but the data was made with the other one. We still have to run the load again, the full one. Should I run it?

Look at the order. First, it saves what is there now: if you change your mind, the change is still there. Then it puts the code of version 1 in Fabric. Only in the piece that had changed: it does not touch the others. It takes about two minutes.

**What to check:** open the report, and refresh the page. It still says 20,904.51, and that is what has to happen. Before you answer Claude, read step 8.

> **Is the notebook open in your browser?** Close its tab before you go back. If it stays open, and you type in it, Fabric warns you: another user has saved changes. Click **View changes**. Keep the **Saved version**: it is the one that Claude has just put there. The other one would bring the tax back.

> **And if the change was right?** Then do not go back. Say: “save it”, and a name that explains it, such as “The tax, inside Sales”.

> **Have you added pieces since that version?** They stay as they are. Going back does not delete any piece.

> **Does it say that you cannot go back to that version?** Since then, something more than the code has changed: the names, where the result is kept, how it loads or who sees what. Claude stops before it touches anything, and tells you which ones you can go back to.

> **Is it the model that came back, and do you have roles?** You do not have to load anything. But look in Fabric that each person is still in their role, as in [stage 6](#6-who-sees-what).

### 8. Run the full load again

<!-- video 6 6:16 -->

*You are in: VS Code · the chat with Claude*

Why is the report still the same? The recipe is back. But the dish on the table was cooked with the other one, the one with the tax. You have to cook it again, and that means running the load again.

It has to be the **full** one, from the beginning. The nightly load looks for new sales: today there are none, and gold would stay as it is. Have you only done stage 2? Yours is always the full one.

**Be careful:** does your data come from a database that no longer has the old rows? Do not say yes yet, and talk to Claude. The full load only brings in what is still there, and the rest is lost. If only gold came back, Claude can make it again without reading that database. With the café there is no problem: say yes.

> **You:** Yes
>
> **Claude:** Done. Sales: 19,004.1. Like on Friday.

Remember the rule: **after going back, run the full load.**

**What to check:** open the report, and refresh the page. Sales says 19,004.1.

> **Can I ask for everything at once?** Yes. Write: “go back to version 1, and run the full load again”. It counts as a yes to both things.

> **Did you leave it halfway?** It is fine. Ask it “what has changed?”, and Claude reminds you that the load is missing.

### 9. Look at the history

<!-- video 6 6:56 -->

*You are in: VS Code · the chat with Claude*

> **You:** Show me the history
>
> **Claude:** You have three versions:
>
> 1. Everything works: 19,004.1
> 2. How it was before going back to version 1
> 3. Back to version 1

Each one comes with its date, and with the pieces that it changed. Notice this: going back deleted nothing. It added one more saved game. And the tax change is not lost either: it is in version 2. If you want to look at it one day, write: “what changed in version 2?”.

**What to check:** you see three versions, and the first one is yours, with the name that you gave it. Did you skip step 5? You only see that one.

**And that is it: this is Git.** Remember three sentences: “save a version”, “what has changed?” and “go back to version 1”.

There is one loose end: your versions are on your computer. If it breaks, they go with it.

- Do you work alone, and that does not worry you? You can stop here. The sentences are in [the cheat sheet](#18-the-cheat-sheet).
- Do you want a copy in the cloud? Go on with step 10.
- Are you a team? Read step 10, and go to [step 12](#12-fabric-and-git-for-teams).

### 10. Create your repository on GitHub

<!-- video 6 8:05 -->

<!-- group A copy in the cloud -->

GitHub is a website that stores repositories. For you, it is a safe outside your home: if your computer breaks, you open the page from another one, and the code of each version is there.

Is it a project for work? Ask first where you are allowed to keep its code. Are you a team? Only read this step, and do not create anything. In [step 12](#12-fabric-and-git-for-teams) you check if Fabric lets you use GitHub, and you create your repository in [step 13](#13-connect-your-workspace-to-a-repository), in almost the same way.

#### 1. Create your account

*You are in: GitHub*

Do you have one already? Go to [github.com](https://github.com), sign in, and go to point 2. If not, it is free:

1. Open [github.com/signup](https://github.com/signup).
2. Write your email, a new password and a user name. That name is part of the address of your repositories.
3. Confirm your email. You get a message with a code: write it on the page.

**A tip:** protect it with two-factor authentication, which is your password plus a code from your phone. You turn it on in your photo, at the top right: **Settings**, and **Password and authentication**.

#### 2. Create the repository

<!-- video 6 8:38 -->

*You are in: GitHub*

It is your folder's twin, on the web. It has to be private, and it has to start empty:

![A new repository on GitHub, in six steps. One: the plus sign, at the top right, and New repository. Two: its name, coffee-sales. Three: Private, and not Public. Four: no README, and nothing else, because it has to start empty. Five: Create repository. Six: copy the address of the page.](../images/repository-en.svg)

1. At the top right, click the **+**, and then **New repository**.
2. In **Repository name**, write a short name: `coffee-sales`.
3. Choose **Private**. Anyone can read a public one.
4. Do not add anything else: no README, no .gitignore and no license. You will fill it yourself, with your versions. Does it ask you about SHA-1 or SHA-256? Leave SHA-1, which is already selected.
5. Click **Create repository**.
6. Copy the address of the page. It looks like this one: `https://github.com/your-user/coffee-sales`.

**Be careful:** why private, if the data is not there? Because it shows the names of your tables, and where they come from. And also your Windows user name: your plan has the path of your files, such as `C:/Users/your-user/sales.csv`.

**What to check:** next to the name it says **Private**, and there are no files. The page shows you some lines for the terminal. Do not use them: Claude does that.

#### 3. See what you never upload

*Only to read*

Some things should not go there, even if it is private: passwords, keys, and files with personal data. Git does not forget: you delete a file, and it is still in the older versions. Did a password get in? Change it wherever it is used: that way, the one that was saved no longer opens anything.

### 11. Upload your versions

<!-- video 6 9:09 -->

Saving is not uploading. When you save, the version stays on your computer. To upload it, you have to ask, and it takes a few seconds.

#### 1. Give the address to Claude

*You are in: VS Code · the chat with Claude*

Paste the address that you copied, your own:

> **You:** Upload my versions to this address: `https://github.com/your-user/coffee-sales`
>
> **Claude:** On it. Two things first. The first time, a GitHub window may open, for you to sign in: your password goes there, not in the chat. And no email of yours is written in the versions: fabric-starter signs them, with an address that is nobody's.

The first time, Git asks who you are. After that, it remembers. One of these three things can happen:

| What happens | What you do |
|---|---|
| Claude gives you a line to paste. That is normal on Windows: it cannot open the window itself | Paste it in the terminal in VS Code: it is `git credential-manager github login`. A GitHub window opens. Sign in with the account that created the repository, and tell Claude “done” |
| The GitHub window opens by itself | Sign in with the account that created the repository, and say yes |
| Nothing appears, and it uploads | Nothing. Your computer already knew a GitHub account, and it uses that one |

> **Claude:** Uploaded: 3 versions. The repository is not public. Refresh the page, and there they are. It is not a full backup: it does not have the data, or the list of what is in Fabric.

> **Does it say that it is public?** It has not uploaded anything. On the page of the repository, click **Settings**. At the very bottom, in **Danger Zone**, click **Change visibility** and **Change to private**. It asks you to confirm: go on until the last button. Then ask Claude again.

> **Does it say that it is not empty?** Maybe you created it with a README. Create another one with nothing in it, and give it that address.

#### 2. Look at what is there

*You are in: GitHub*

Refresh the page of the repository. You will see this:

| What you see | What it is |
|---|---|
| `fabric` | The folder with the code of each piece |
| `plan.json` | Your plan: what you agreed on with Claude at the start |
| `.gitignore` and `.gitattributes` | Two files that Git uses. Do not touch them |
| **3 Commits** | Your history. Click it: you see your three versions, with their name and their date |

Next to each thing, you see the name of the last version that changed it. That is why `fabric` says “Back to version 1”, and `plan.json`, “Everything works: 19,004.1”. Did you skip step 5? Then you have only one version, and both of them say “Everything works: 19,004.1”.

From now on, each time you save a version, Claude reminds you that it is not uploaded yet: “Version 4, saved. Not uploaded yet. Should I upload it?”.

**What to check:** next to the name it says **Private**, and your versions are there. There is no file with your sales.

> **Can I go on with this on another computer?** Not completely. The code of each version is there, but to go on with Claude you need the whole folder of your project. Keep it in your usual backup too.

**Do you work alone? Then you have it all.** Steps 12 to 15 are for teams: you can skip them safely. [Step 16](#16-the-other-files) is only if you use Power BI Desktop or a warehouse, or if you are preparing an exam.

### 12. Fabric and Git, for teams

<!-- video 6 10:21 -->

<!-- group As a team, from Fabric -->

*Only for teams*

Fabric has its own connection to Git. It joins a whole workspace to a repository, and you save with a button, on the website. What does a team get? Nobody depends on your computer: each person saves their own changes, and brings in everyone else's.

It is another way to do it, not the second part of the first one. Choose one:

| | With Claude: steps 4 to 11 | With Fabric: steps 12 to 15 |
|---|---|---|
| Who is it for? | For one person | For a team |
| Who does the steps? | Claude, in the chat | You, on the Fabric website |
| What does it save? | One project | The whole workspace |
| Where? | On your computer and, if you want, on GitHub | On GitHub or in Azure DevOps |
| Are the schedules in it? | No | Yes |

Have you done the first one already? That is fine, but do not mix them: Fabric has **its own repository**. If you use the one from step 10, they get in each other's way.

Before you start, you need three things:

1. **To be an admin of the workspace.** If you created it, you already are. The workspace also needs capacity, which is the power of Fabric: the one of the free trial is fine.
2. **A setting in your organization.** For GitHub it is off by default, and your Fabric administrator turns it on.
3. **A token.** It is a key that you make in GitHub, so that Fabric can get in. You make it in step 13.

**What to check:** before you prepare anything, see if the setting is on. In Fabric, open your workspace, and click **Workspace settings** and **Git integration**. Can you choose **GitHub**? Go to [step 13](#13-connect-your-workspace-to-a-repository). Is it grayed out? It is off: ask for it, and wait until somebody turns it on. Until then, do not prepare anything on GitHub: you could not use it.

Who is the Fabric administrator in your company? It is usually somebody in IT. Send them this:

> Hello. Can you turn on a setting in Fabric? It is in Tenant settings, and its name is “Users can sync workspace items with GitHub repositories”. It is to keep the code of our workspace in a private repository. The data does not go there.

> **Does your company use Azure DevOps?** It is another place to keep repositories, from Microsoft. There, the setting is on by default, and there is no token: you sign in with the same account as in Fabric. The organization, the project and the repository have to exist already. In step 13, go to point 3, and choose **Azure DevOps** instead of **GitHub**.
>
> Does it say that the repository is in another region? You need another setting, and the administrator turns it on too: “Users can export items to Git repositories in other geographical locations”.

### 13. Connect your workspace to a repository

<!-- video 6 10:53 -->

*Only for teams*

> **I have not been able to test steps 13 to 15.** They come from the documentation of Microsoft and GitHub. Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

One person does it, once. The others only make their token, and add their account.

With GitHub, each person needs an account. Do you not have one? Create it as in [step 10](#1-create-your-account). And the others have to be able to work in the workspace. Can they not get in yet? Give them the Contributor key, as in [stage 6](#4-the-four-keys-to-the-workspace): with it, they will see all the data.

#### 1. Create the team's repository

<!-- video 6 11:27 -->

*You are in: GitHub*

Create it in a GitHub **organization**: it is a shared account, and it is free. In your personal account, the key that each of you makes in point 2 would not work for the others.

1. On [github.com](https://github.com), click your photo, **Settings**, **Organizations** and **New organization**. Choose the free one, and give it a name.
2. In the organization, open **People**, and click **Invite member** to invite each person. They get an email, and they have to accept.
3. At the top right, click the **+** and **New repository**, as in [step 10](#2-create-the-repository).
4. In **Owner**, choose the organization. For the name, one that is different from the other: `coffee-sales-fabric`.
5. Choose **Private**. And this time, yes, add a **README**: it is a cover page, and Fabric needs something there to connect to.
6. Click **Create repository**, and copy the address.

> **Does it ask you about SHA-1 or SHA-256?** Leave SHA-1. Fabric does not support the other one.

#### 2. Create your token

<!-- video 6 11:56 -->

*You are in: GitHub*

- **Token.** A key for Fabric to get into that repository, and into no other. *Like the key to one single door, with an expiry date.*

1. Click your photo and **Settings**. On the left, at the very bottom, click **Developer settings**.
2. Click **Personal access tokens**, **Fine-grained tokens** and **Generate new token**. It is a made-to-measure key: you decide what it opens.
3. Give it a name, such as `fabric`, and choose the day when it expires. Write that day down.
4. In **Resource owner**, choose the organization.
5. In **Repository access**, choose **Only select repositories**, and pick that repository and no other.
6. In the permissions, find **Contents**, and set it to **Read and write**.
7. Click **Generate token**, and copy it. It only shows it to you this time.

**Be careful:** treat it like a password. Paste it in Fabric, and nowhere else: not in the chat, and not in an email. Each person makes their own. And on the day it expires, Fabric is locked out until you add a new one.

> **Does the organization belong to somebody else?** Its administrator has to approve your token. Until then, it does not open anything.

> **Was the repository already in somebody's account?** Everyone else needs an invitation to the repository, and another kind of key: in **Tokens (classic)**, one with the `repo` box.

#### 3. Connect your workspace

<!-- video 6 12:27 -->

*You are in: Fabric*

![Your workspace and its repository, in eight steps. One: Workspace settings. Two: Git integration. Three: GitHub, and Add account. Four: a name, your token and the address of the repository. Five: Connect. Six: the branch, main, and the folder, workspace. Seven: Connect and sync. Eight: as the folder is new, Create and sync.](../images/git-en.svg)

1. Open your workspace, **Tests**, and click **Workspace settings**.
2. Click **Git integration**.
3. Choose **GitHub**, and click **Add account**.
4. Fill in three things: a name in **Display name**, your token in **Personal access token**, and the address in **Repository URL**.
5. Click **Connect**, and choose your repository.
6. In **Branch**, choose `main`, which is the main one: branches are explained in [step 15](#15-a-workspace-for-each-person). In **Folder**, write one that does not exist: `workspace`.
7. Click **Connect and sync**.
8. It tells you that the folder does not exist yet. Click **Create and sync**.

The folder is empty, so Fabric copies the pieces of your workspace into it. Nothing changes in your workspace.

**Be careful:** does it ask you which side wins, the workspace or Git? Do not go on. There was something there already, and one of the two will be lost. Click **Cancel**, and start again with another folder.

**What to check:** your workspace has a new button, **Source control**. And on GitHub, inside `workspace`, your pieces are there.

> **Is GitHub grayed out?** You did nothing wrong: the setting in your organization is still off, and your Fabric administrator turns it on. It is in [step 12](#12-fabric-and-git-for-teams).

> **Has somebody else connected it already?** Do not connect it again. Make your token, and in **Source control**, in **Accounts**, add your account.

### 14. Save, bring and undo

<!-- video 6 13:03 -->

*Only for teams*

In your workspace, the button **Source control** has a number: how many pieces are different here and in Git. Everything in this step is inside it.

#### 1. Save your changes

*You are in: Fabric*

Saving in Fabric does not save in Git. For that:

1. Click **Source control**, and open **Changes**.
2. Select the pieces that you want to save.
3. Write a comment. It is the name of the version: one that you all understand.
4. Click **Commit**.

You have another version, and it is on GitHub already: here, there is nothing to upload later. One thing: saving the model in Git is in preview, and Microsoft may change it.

#### 2. Bring in everyone else's

*You are in: Fabric*

Did someone else save? Bring it into your workspace:

1. In **Source control**, open **Updates**.
2. Click **Update all**, and then **Update**.

It brings everything, and that includes what they deleted. Until you do it, **Commit** is grayed out.

#### 3. Undo, with care

<!-- video 6 13:38 -->

*You are in: Fabric*

In **Changes** there is another button: **Undo**. It does not go back to an old version. It only removes what has changed since the last time that your workspace and Git were the same, and that includes someone else's changes.

| The piece that you select | What it does with it |
|---|---|
| It was already in Git | ✓ It goes back to how it was |
| It is new, and you have not saved it in Git yet | ✗ It deletes the whole piece. In Git there is no copy to go back to |

**Be careful:** first, it makes you check a box that warns you: “I understand that workspace items may be deleted and can't be restored”. It means that it can delete pieces, and that you cannot get them back. When you see it, stop, and look at which piece it is.

> **And going back to last month's version?** In a notebook, open **History**, choose the one from that day, and click **Restore**. For the whole workspace, there is no button. You do it in the repository, with `git revert`, and then you bring it in with **Update all**. The first time, get some help.

> **Did you delete a lakehouse by mistake?** Do not start with **Undo**: it brings it back empty. In your workspace, at the top right, open **Recycle bin**. Choose the lakehouse, and click **Restore**: it comes back with its data. Had you shared it? Share it again. Do not leave it for later: by default, it is only three days. It is explained in [stage 7](#17-what-comes-back-and-what-does-not).

#### 4. If you both changed the same piece

<!-- video 6 14:20 -->

*You are in: Fabric*

You change a piece in your workspace and, meanwhile, someone changes the same one in Git. That is a **conflict**. Fabric does not know which one is right, and when you bring in the changes it asks you, in **Resolve conflicts**. You choose the whole piece:

| You choose | What happens |
|---|---|
| **Accept incoming changes** | The other person's comes in. Yours is lost |
| **Keep current content** | Yours stays. When you save it, it replaces the other person's |

Before you choose, talk to the other person, and copy your code somewhere else, just in case.

How do you avoid it? Keep your changes small, save often, and bring in everyone else's before you start.

**What to check:** after you save, or after you bring changes in, the number of **Source control** goes down. At zero, your workspace and Git are the same.

### 15. A workspace for each person

<!-- video 6 15:03 -->

*Only for teams*

Think of a document that everyone already uses. You do not try out ideas on it: you make a separate draft. And before it becomes the final copy, somebody reads it. In Git, that has two names:

- **Branch.** A separate copy of your pieces, to try things without touching the good one. The main one, the one that counts, is usually called `main`. *Like a draft.*
- **Pull request.** You ask someone to look at your changes, so that they can be added to the main one. You do it in GitHub, or in Azure DevOps, not in Fabric. *Like asking somebody to read your draft before the final copy.*

A Fabric workspace looks at one branch only. If two people work in the same one, they overwrite each other. That is why **each person has their own branch and their own workspace**. There are six points, and the order matters: there are two traps on the way.

#### 1. Create your branch and your workspace

<!-- video 6 15:35 -->

*You are in: Fabric*

> **Was your project built with an older version of the guide?** It was, if you had to update the guide to get here. Before you start, whoever built it has to write to Claude: “build the model of Coffee sales again”. If not, in point 4 it may say “Pending changes”, and you will not be able to change the address.

1. In the original workspace, save everything in Git. Your branch comes from the last version that was saved.
2. Click **Source control**, and then **Branches** and **Branch out**.
3. Choose a **new** workspace, and write two names: the one of the branch and the one of the workspace. For example, `total-by-month` and `My tests`.
4. Do not check **Select items individually**. That way, all the pieces come.
5. Click **Branch out**. It takes a few minutes, and Fabric takes you to your new workspace.

The pieces arrive, but not the data. You will have to load the data there too. But do not run anything yet: point 2 goes first.

**Be careful:** make it a new workspace. In one that you already use, it can delete what is not in Git.

> **Does it not let you?** You need permission to create workspaces, and a capacity for yours. Ask your Fabric administrator.

#### 2. Look at where each notebook writes

<!-- video 6 16:03 -->

*You are in: Fabric*

**Be careful:** it is the most dangerous trap in this stage. A notebook that you made by hand may keep writing to the lakehouse in the original workspace. You run it in your new workspace, just to test it, and you change everyone's data. And there is no error.

Leave the notebooks of this guide as they are: they look for the lakehouse in their own workspace. With the ones that you made, do this before you run them:

1. Open the notebook in your new workspace. Its lakehouse is on the left. It has the same name in both workspaces, so the name does not tell you which one it is.
2. Remove it with the **X**. You are not deleting it: you only take it off that notebook.
3. Click **Add lakehouse**, and look at the **Location** column. Choose the one that is in your new workspace.
4. Pin it. That way, the notebook writes to that one.
5. Was the notebook running? Restart its session.

Is there any address in the code that starts with `abfss`? That one does not change by itself: fix it by hand.

And look at the schedule too. Open the pipeline of your new workspace, and click **Schedule**. It may already be on, and it would load by itself every night. Is it on? Turn it off with its switch, and check that it is off. And then, do not save that pipeline to Git: you could turn off everyone's schedule too.

> **Is your gold kept in a warehouse, in a SQL database or in another lakehouse?** Then the gold notebook of the guide does have the address written in it, and it is the original one. Do not run the load in your new workspace, even if points 3, 4 and 5 ask you to: it may write to everyone's table.

> **Do you have a Dataflow?** Its destination does not change by itself either. Open it, and look at where it writes.

#### 3. Load only the first day

*You are in: Fabric*

There is no data in your new workspace. Upload the first day, and nothing else. It is on purpose: that way your total is different from the original one, and in point 4 you know which one you are looking at.

Do not ask Claude for it: it works in the original workspace, and it would load it there. The first day is **two files**, the sales and the products. Since stage 4, the notebooks only look at the ones with a special name, so get them ready first, on your computer:

1. Open the folder of your project, and inside it, the folder `batches`. It has a copy of each file that Claude has loaded.
2. Copy `sales.csv` and `products.csv` to your desktop.
3. Change the name of those two copies. Can you not see the `.csv` at the end on your computer? It is hidden: do not write it, or it would be there twice. The name has to be this one, letter by letter:

| File | Its new name |
|---|---|
| `sales.csv` | `sales__20260901T000000_000000000001.csv` |
| `products.csv` | `products__20260901T000000_000000000001.csv` |

Now, in Fabric, in your new workspace:

1. Open the lakehouse, `coffee_sales_data`.
2. On the left, in the three dots of **Files**, click **New subfolder**. Call it `landing`, and click **Create**.
3. Do the same in `landing`: inside it, a folder called `new`.
4. In `new`, click the three dots, **Upload** and **Upload files**. Choose your two files, and click **Upload**.
5. Open the pipeline, `coffee_sales_pipeline`, and click **Run**. Does a panel open, and ask you about `full`? Set it to `true`, because it is your first load, and click the button to accept.

**What to check:** the pipeline ends in green. Does it fail in bronze? Look at the names of the two files: after the table there are two underscores, and `.csv` is there only once.

> **Do you not have the folder `batches`?** It is only on the computer of the person who built the project, and only if they did stage 4. Ask them for the files, or download them yourself: they are in the lakehouse of the original workspace. In **Files**, open `landing` and, in the three dots of each one, click **Download**. The one of the second day is inside it, in the folder `loaded`.

> **Have you only done stage 2?** The names stay as they are, and the two files go in `landing`, without the folder `new`. And as your project only has that day, your total would be the same in both workspaces. Before you upload `sales.csv`, open it, and change the units of one sale. That way, in point 4, if your report shows 18,751.9, it is reading the original data.

#### 4. Look at where the model reads

<!-- video 6 16:48 -->

*You are in: Fabric*

There is one more trap, and it is about reading. The model has the address of its data written inside, and that address travels with it. So your new report may keep reading everyone's data. There is no error here either: you see numbers, and they look right.

First, refresh the model, because it has just arrived. In your new workspace, in the three dots of `coffee_sales_model`, click **Refresh now**. Without that, the report may give an error. Then open the report, and look at Sales:

| Sales says | What it means |
|---|---|
| 18,751.9 | ✓ It reads your data: there is only one day |
| 19,004.1 | ✗ It reads the original workspace. Change the address |

**What to check:** your report shows 18,751.9.

Is that what you see? Then you can upload the second day: it is the other file in `batches`, the one that already has a long name. Upload it to `new` as it is, and click **Run** in the pipeline. This time, leave `full` set to `false`, and click the button to accept. When it ends, refresh the page of the report: it has to say 19,004.1. Now that is right, because you have both days.

> **How do you change the address?** You do it in the model of your new workspace, with its two codes. Take your time:
>
> 1. Open the lakehouse of your new workspace, and look at the address in the browser. After `groups/` there is the code of the workspace, and after `lakehouses/`, the one of the lakehouse. Copy both.
> 2. Go back to your workspace. In the three dots of `coffee_sales_model`, click **Open** and, inside it, **Open semantic model**.
> 3. At the top, on the right, it says **Viewing**. Change it to **Editing** now: if not, it does not let you save anything. If a green notice appears, that is normal: Fabric changes the format of the model.
> 4. At the bottom, open **TMDL view**: it is the model, written as a text. Microsoft is still testing it. The first time, a window introduces it: click the button to try it.
> 5. On the right, in **Data**, open the tab **Model**. Open the group of the expressions, and drag `OneLake` to the middle. You see a short text, with the address inside.
> 6. Copy that address to a separate file: you need it when you merge your change.
> 7. Change its two codes for yours, and do not touch anything else. Click **Preview**, look at the difference, and click **Apply**.
> 8. Go back to the workspace and, in the three dots of the model, click **Refresh now**. Then open the report again.
>
> The address is like this. First there is the code of the workspace, and then the one of the lakehouse:
>
> ```text
> https://onelake.dfs.fabric.microsoft.com/WORKSPACE-CODE/LAKEHOUSE-CODE
> ```

> **Does it say “Pending changes”?** The model was probably built with an older version of the guide. Whoever built it has to [update the guide](#1-update-the-guide-and-open-a-new-chat), open a new chat, and write: “build the model of Coffee sales again”. Claude builds it in the original workspace. Then save it in Git there, and go back to point 1, with another branch and another workspace.

#### 5. Make your change

*You are in: Fabric*

Your workspace is ready, and it reads your data. Make your change now, here and by hand: in the report, in the model or in a notebook. Do not ask Claude for it: it would change the original workspace. Is it a notebook? You change it as in [step 5](#1-change-the-calculation), but do not repeat that change: it put the tax inside Sales, and from here it would end up in everyone's project.

Did you change a notebook? Open the pipeline again, and click **Run**. Does it ask you about `full`? Set it to `true`, and click the button to accept: if not, the report will not know about it.

**What to check:** open the report in your new workspace, and refresh the page: your change has to be there. Everyone else still has theirs, the original one.

#### 6. Merge your change

<!-- video 6 17:23 -->

*You are in: Fabric*, *You are in: GitHub*

Your workspace was for testing. Is the change right? Take it to everyone's project:

1. The addresses that you changed were only for your workspace, and so was turning the schedule off. Is that all you changed in a piece? Do not select it when you save. Did you change something else? Put the original address back first: if not, everyone would end up reading your data.
2. In **Source control**, select your pieces and click **Commit**. It goes to your branch, not to `main`.
3. On GitHub, open the repository. You see a message with your branch: click **Compare & pull request**. Is it not there? In **Pull requests**, click **New pull request**, and choose your branch.
4. Check that **base** says `main`. Write what you changed, and click **Create pull request**.
5. Ask someone else to read it. Once they approve it, click **Merge pull request** and **Confirm merge**: your branch is merged into `main`.
6. In Fabric, in the **original workspace**, click **Source control**, and open **Updates**. Click **Update all**, and then **Update**. It does not update by itself.
7. Did you change how something is worked out? Run the [full load](#8-run-the-full-load-again) there: open its pipeline, and click **Run**. Does it ask you about `full`? Set it to `true`, and click the button to accept.

**Be careful:** if you have put the original address back in a notebook, do not run it again in your new workspace. It would write to everyone's data.

**What to check:** your change is in the original workspace, and the total is the one that you expected.

> **What do I do with my new workspace?** You can delete it now. Open it, check that it is yours and, in **Workspace settings**, in **General**, at the very bottom, click **Remove this workspace**.

> **Do you use Azure DevOps?** You do the pull request there, in **Repos** and **Pull requests**. You merge it with the button **Complete**.

> **Can you make a review compulsory?** In a private repository, with the free account, no. It is an agreement among you.

### 16. The other files

<!-- video 6 18:00 -->

<!-- group To finish -->

*Only for people who use Power BI Desktop or a warehouse, or are preparing an exam*

You do not have to learn them: just recognize them when you see them. To use them, go to [stage 15](#7-your-project-in-text-files). **Power BI Desktop** is the Power BI on your computer, and its files are these four:

| File | What it is |
|---|---|
| `.pbix` | The usual one: everything in one block, usually with the data inside. With it, Git does not show you which line changed |
| `.pbip` | The same thing, opened up into folders and text files. It is the right one for Git |
| `.pbit` | A template: a report that is already built, with no data. A cake pan, so you start the same way each time |
| `.pbids` | A card with the address of the data, but not the key. Whoever opens it knows where to connect |

> **How do you save a `.pbip`?** In **File → Save as**, and the type is `.pbip`. There is a folder inside, `.pbi`, with a copy of the data. Git does not upload it, but if you send the whole folder to somebody, it goes with it.
>
> And the café report? Its model reads the data in Fabric, without copying it: it is called **Direct Lake**. With that one, it is in **File → Export**, and there, **Power BI Project**. It is in preview. And careful: what you change in Desktop changes in Fabric right away. Do it with a test model.

> **How do you make a `.pbit`?** In **File → Export → Power BI template**. It has no data, but a filter does keep its value: if you filtered by a customer, their name is inside.

> **How do you make a `.pbids`?** In **File → Options and settings → Data source settings**. Choose the source, and click **Export PBIDS**. It only takes one source, and it has no password in it. Inside, it is like this:
>
> ```json
> {
>   "version": "0.1",
>   "connections": [
>     {
>       "details": {
>         "protocol": "tds",
>         "address": { "server": "YOUR-SERVER", "database": "YOUR-DATABASE" }
>       },
>       "options": {},
>       "mode": "DirectQuery"
>     }
>   ]
> }
> ```

And you will come across three more names:

| Name | What it is |
|---|---|
| Shared model | One model for many reports. That way, Sales means the same thing in all of them |
| XMLA | The service entrance of the model. Other programs come in through it, to look at it or to change it |
| Database project (`.sqlproj`) | The blueprint of the house: it says which tables there are, and what they look like. The rows are not in it |

> **How do you share a model?** In Fabric, click the three dots of the model and **Manage permissions**, and give the other person the **Build** permission. They find it in Power BI Desktop, in **Home → Get data → Power BI semantic models**. Do not delete it later: their reports would stop working.

> **How do other programs come in, with XMLA?** With the address of your workspace: `powerbi://api.powerbi.com/v1.0/myorg/Tests`. You have it in **Workspace settings**, in **Workspace Connection**. Programs such as SSMS, Tabular Editor or DAX Studio use it. The workspace needs capacity.

> **Do you have a warehouse, or a SQL database?** There, the blueprint helps a lot: when you publish it, it is compared with the database, and only the differences are changed. And you do not have to write it yourself. If you connect a workspace with a warehouse to Git, as in [step 13](#13-connect-your-workspace-to-a-repository), Fabric writes it. It is in preview. The café uses a lakehouse, and it does not need one.

**Are you preparing an exam?** Version control is in both, DP-700 and DP-600. The database project is in DP-700. And the files of Power BI Desktop, the shared model and XMLA are in DP-600.

### 17. Your case, and the six mistakes

<!-- video 6 19:34 -->

*Only to read*

If you got lost among so many ways, find your case:

| Your case | Your way |
|---|---|
| You work alone | Versions with Claude, in your folder: [step 4](#4-save-the-first-version). And if you like, a copy on GitHub: [step 10](#10-create-your-repository-on-github) |
| You work in a team | Fabric connected to Git, and a workspace for each person: [step 12](#12-fabric-and-git-for-teams) |
| Your company uses Azure DevOps | The same, with Azure DevOps instead of GitHub, and no token |
| You build your reports in Power BI Desktop | Save them as `.pbip` |
| You have a warehouse | Fabric connected to Git: it writes the blueprint for you |

And these are the six common mistakes:

| The mistake | What happens, and what to do |
|---|---|
| Thinking that Git saves the data | It saves the code. The data comes back with the full load |
| A public repository | Anyone can read it. Make it private, from day one |
| A password in a notebook | Its place is the connection, in Fabric. Did you already save it in Git? Change it |
| Clicking **Undo** on a new piece | It deletes it. Save it in Git first |
| Two people in the same workspace and the same branch | They overwrite each other. Each one should have their own |
| Running the load in your new workspace without checking where it writes | You may change everyone's data. Look first at which lakehouse it is |

### 18. The cheat sheet

<!-- video 6 20:41 -->

*Only to read*

One command works for all of it, `/fabric-starter:save-versions`. Did you forget it? Say it in your own words: it understands you too.

| You want to… | Say it like this |
|---|---|
| Save how it is today | “Save a version”, and you give it a name |
| Know what has changed | “What has changed since the last version?” |
| See all your versions | “Show me the history” |
| Go back to what worked | “Go back to version 1, and run the full load again” |
| Have a copy somewhere else | “Upload my versions to GitHub” |

Now you know how to save a version, see what has changed and go back. And remember the rule: the code comes back, but the data has to be loaded again.

And the tax? It was needed, but in its own place: a new total, without touching Sales. And without breaking the report that everyone uses. That is [stage 9](#9-from-tests-to-production).

## 9. From tests to production

It is nine in the morning. You are changing the gold table, and just then the accountants open the report: they see the numbers half done. At the end of this stage you have two workspaces, one to try things in and one for people to use. And what you try in one, you take to the other with one sentence.

You change it in Tests → You check it → You take it to Production

**Tested in Fabric,** except for creating the workspace on the web (step 3), opening it to others and failure emails (in 7 and 8), and publishing from Git (17 to 20). Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you start,** you need a project that is finished, with its report and its pipeline. Here we go on with the café: its report says 19,004.1 in Sales. Have you only done [stage 2](#2-your-first-project)? That works too, with another total: 18,751.9. Is your workspace not called Tests? Where it says Tests, think of yours.

The command of this stage is new: `/fabric-starter:to-production`. If you type `/` in the chat and it is missing, your guide is an older version: [update it](#1-update-the-guide-and-open-a-new-chat).

You do not need all the steps. It depends on who you work with:

| Your case | Your steps |
|---|---|
| You work alone | From 1 to 13. Then, from [21](#21-go-back-to-the-last-good-version) to 27 |
| You are a team | The same, and also from [14](#14-with-buttons-the-deployment-pipeline) to 20: other ways to take the changes, with buttons or from Git. In [23](#23-which-one-is-yours) you choose yours |

### 1. What travels, and what does not

<!-- video 7 2:12 -->

<!-- group Two kitchens -->

*Only to read*

So far you have had one workspace, and you have done everything there: build, try and show. It is like cooking right on the customer's table. People see every mistake, and sometimes before you do.

A restaurant has two kitchens. You are going to have the same:

- **Tests.** The workspace where you change things, and look at them before anyone else. It is the one you already have. *Like the kitchen where recipes are tried.*
- **Production.** The workspace that people use. Only what you have already checked gets there. *Like the kitchen that feeds the customers.*
- **CI/CD.** Moving your changes from tests to production, without breaking anything. You are going to hear these letters a lot. *Like putting a dish on the menu once it comes out right.*

And what goes from one to the other? The recipe, not the dish:

| What | Does it travel? |
|---|---|
| The notebooks, the model, the report and the pipeline | ✓ yes |
| What each role can see, and the descriptions | ✓ yes, they are inside the pieces |
| The data | ✗ no: each workspace has its own lakehouse, which is its fridge, and it is filled separately |
| The people: who opens the report, and who is in each role | ✗ no: you add them there yourself |
| The schedule, the badge (the mark that says: this is the right one) and the contact (who to ask) | ✗ no: you set those up there too |

> **Why is the data not copied?** Because a mistake in the data of Tests would reach people. Each workspace loads its own, from the same files or through the same connection.

### 2. How many workspaces do you need?

<!-- video 7 2:48 -->

*Only to read*

| Your case | How many |
|---|---|
| Only you look at the report | One. Saving versions, as in [stage 8](#8-your-versions-with-git), is enough for you |
| Other people look at it | Two: Tests and Production. It is the minimum that Microsoft recommends |
| Someone has to approve it first | Three: one more in the middle, so that this person can look at it |

In the café there are two, and that is what Claude builds. Do you need three? Look at [step 14](#14-with-buttons-the-deployment-pipeline): that tool already comes with three stops.

**Do you pay double?** Not necessarily. Both workspaces can use the same **capacity**, which is the computing power you pay for. The storage of the data is separate, and you have to count it twice.

**Be careful:** if they share the power, Production feels a very big test too. Leave it for when nobody is looking at the report.

### 3. Create the Production workspace

<!-- video 7 3:33 -->

<!-- group Build Production with Claude -->

*You are in: Fabric*

Only you can do this step, and it takes a minute. It is the same thing you did to create Tests, in [stage 1](#2-create-your-workspace).

![A workspace for Production, in four steps. One: Workspaces, on the left, and New workspace. Two: its name, Production. Three: Advanced, with the same capacity as Tests. Four: Apply. Leave it empty: Claude puts the pieces in it.](../images/workspace-en.svg)

1. Open [Fabric](https://app.fabric.microsoft.com). On the left, click **Workspaces**, and then **New workspace**.
2. Give it a name: `Production`. If somebody is using that one, add yours, such as `Production Ana`.
3. Open **Advanced**, and choose the same as in Tests: the same type, and the same capacity. **Power BI Pro** comes selected, so change it: with the free trial it is **Fabric Trial**.
4. Click **Apply**.

Do not put anything in it. Claude puts the pieces there.

**What to check:** click **Workspaces** again. Both are in the list, Tests and Production, and the new one is empty.

> **Do you not remember which capacity Tests uses?** Open the Tests workspace and click **Workspace settings**, at the top right. It is in **Workspace type**.

> **Does it not let you create it?** Ask whoever manages Fabric in your company. They can give you permission, or create it and make you its **Admin**.

> **Are you on the free trial?** It is perfect for learning. But it lasts 60 days, and Microsoft says that it is not meant for production. Before people depend on this report, ask in your company for a paid capacity.

### 4. Ask for the plan

<!-- video 7 3:59 -->

*You are in: VS Code · the chat with Claude*

Did you close the window? [Go back to your folder and your chat](#when-you-come-back-another-day). Then paste this command. It means what it says, “to production”. If Claude does not ask you which project, say it yourself: “with Coffee sales”.

```
/fabric-starter:to-production
```

> **Claude:** Which project should I use?
>
> **You:** Coffee sales
>
> **Claude:** Which workspace do I take it to? Create it empty, and tell me its name.
>
> **You:** Production

With that, it shows you the plan. First, a table:

| What | In Production |
|---|---|
| The pieces | are created, with the same names |
| The data | comes in again, from your files |
| Access, and the schedule | you set them up there |

And below, which pieces they are, and which files come in:

> **Claude:** There are seven pieces: the lakehouse, the bronze notebook, the silver notebook, the gold notebook, the model, the report and the pipeline.
>
> These files come in: sales.csv, sales_day_2.csv and products.csv.
>
> This is the plan. Nothing has changed yet. Shall I build it?

Do not answer yet. Read it slowly.

**What to check:** the plan names the lakehouse, the three notebooks, the model, the report and the pipeline. And all your files are there.

> **Is there something else in the plan?** That is normal:
>
> | If you also see… | It means |
> |---|---|
> | Eight pieces, and not seven | The eighth is the notebook that looks after the tables, the one from [stage 4](#13-look-after-the-tables) |
> | That what each role lets people see travels inside the model | You have roles, the ones from [stage 6](#6-who-sees-what). You add the people of each role there yourself |
> | A note that says that Tests has a schedule | It does not travel. You sort it out in [step 8](#8-get-it-running-every-night) |
> | That the live data stays in Tests | The pieces of [stage 5](#5-live-data) do not travel for now |
> | That the data comes in through the same connection | Your data is not in files. You do not have to do anything |

> **Does your result go to a warehouse that you already had?** Claude stops, and builds nothing: both workspaces would write to the same place. It asks you where Production goes. The easiest answer is: “to a new one”.

> **Does it say that Tests is missing something?** There is a step that is not finished, or that was done before the last change. Finish it in Tests first, look at its report, and come back here.

### 5. Say yes, and wait

<!-- video 7 4:32 -->

*You are in: VS Code · the chat with Claude*

> **You:** Yes
>
> **Claude:** It is going well. It takes longer than one command can, so I am going on from where I was.

It is not a copy button. Claude builds each piece again, one by one, in the new workspace. That way, each one knows from the start which kitchen it belongs to.

It is the longest wait of this stage: it does in a row what you did in stages 2 and 4. With the café it takes about 18 minutes, in two commands. Leave the window open, and come back in a while.

Meanwhile, look at the files in VS Code. Next to the folder of your project there is another one: `Coffee sales - production`. It is the one for Production, and Claude uses it. Do not change anything there by hand.

**What to check:** Claude writes “Production is ready”. The next step is to read slowly what comes after that.

> **Does it ask for permission to run a program?** It is the guide's program, the one that creates the pieces in Fabric. Click the button that starts with **Yes, allow**, or with **Yes, and don't ask again**.

> **Did it stop halfway, or did you close the window?** Open the chat, and write “take it to production”. It goes on from where it was, and does nothing twice.

### 6. Two matching totals are not enough

<!-- video 7 5:02 -->

*You are in: VS Code · the chat with Claude*

> **Claude:** Production is ready: seven pieces, with the same names.
>
> First things first: **no piece of Production reads the data of Tests**. I looked at them one by one.
>
> And the totals are the same in both: Sales 19,004.1, Units 8,932 and Sales lines 370.
>
> For now, only you can see it. Shall I give you the five steps to share it?

Look at the order, which also works if one day you check it without Claude. First, where each piece reads from. Then, the totals, one by one. And only then, share it. Why are the totals not enough?

An example. Someone opens the report of Production and, by mistake, connects it to the model of Tests. The files are the same, so the total is the same too: 19,004.1 in both. In Fabric you notice nothing, and there is no warning. Until one day you change something in Tests, and it shows up in the report that people use.

Each workspace and each lakehouse have a code that never repeats: their **ID**. It is like the address on an envelope: the letter goes where the address says, whatever is inside. Claude opens each piece of Production, and looks for the address of Tests. It has to be like this:

| Piece | Where it reads from |
|---|---|
| The three notebooks | The lakehouse of their own workspace. They find it by its name |
| The model | The gold table of Production |
| The report | The model of Production |
| The pipeline | It reads nothing: it starts the notebooks of Production |

In doubt some other day? Write “compare Tests and Production”. Claude looks at it again, and changes nothing.

**What to check:** Claude says that no piece of Production reads the data of Tests. Then open the link to the report, which Claude gives you at the end: Sales says 19,004.1.

> **Have you only done stage 2?** Your totals are 18,751.9, 8,806 and 364. What matters is that they are the same in both.

> **Does it say that something is wrong, and the totals match?** It has found just what it was looking for: a piece of Production that reads something of Tests, like the report of the example. It tells you which one, and suggests taking it there again. Say yes, and it checks once more.

### 7. Open it to everyone else

<!-- video 7 6:03 -->

Production already works, but only you can see it. In this step you open it to everyone else, and you add its badge and its contact. The next one has the schedule, each day's file, and closing the link to Tests.

#### 1. Ask for the links

*You are in: VS Code · the chat with Claude*

At the end, Claude asked if it should give you the five steps. Say yes. Is it another day? Write this:

> **You:** Give me the links to share Production

Claude writes five steps for you, with the name of each piece and its links. They are the same ones you did in [stage 6](#10-the-five-steps-in-fabric). Now the links go to the Production workspace.

> **Does it ask you which project?** It can happen in a new chat, with any sentence of this stage. Answer “Coffee sales”.

#### 2. Do the five steps, in Production

*You are in: Fabric*

On each page, look at the top to see that you are in the **Production** workspace. Do them in this order. Did you forget one of them? Click its name: all of it is there, with its drawing.

1. **[Create the card](#1-create-the-card-of-the-workspace).** It is the identity of the workspace. The one from Tests does not work here: each workspace has its own. It has the same name as the workspace, `Production`, and another number. Copy it.
2. **[Say what it can read](#2-say-what-it-can-read).** With that number, the same two parts: that it gets into the lakehouse of Production, and that it reads only the gold table, `gold.sales_summary`.
3. **[Put each person in their role](#3-put-each-person-in-their-role).** The roles have traveled inside the model, but they are empty. Do you have no roles? Then whoever opens the report sees every row.
4. **[Make the model use the card](#4-make-the-model-use-the-card).** Create another connection, such as `Production card`. Leave the box for single sign-on (SSO) unchecked here too: if you check it, the model reads with the account of each person, and not with the card. Choose that connection in **Maps to**, click **Apply**, and refresh the model.
5. **[Share the report](#5-share-the-report).** Always the last one.

**Be careful:** if the model does not use the card, everyone else sees the report empty, or with an error in every chart. You do not notice it with your account: you see everything. Does it use the card now, and you get the error too? The card is missing a permission: go back to [Say what it can read](#2-say-what-it-can-read), and check that both parts are there in Production.

**What to check:** ask one person of each role to open the report of Production with their own account, and to tell you what they see. In the café, the kitchen gets 10,849.2 in Sales. The accountants, 19,004.1.

> **Is there nobody to ask?** Skip 3 and 5, and do the other three. Then open the report of Production yourself: Sales says 19,004.1.

> **Did you make another report for the counter, in stage 6?** That one does not travel: the command only takes the pieces that the guide made. [Make it again](#3-make-another-report-for-the-counter), now in Production, and share that one with the counter.

#### 3. Add the badge, and say who to ask

*You are in: Fabric*

Did you add in Tests [the badge](#6-add-the-badge) and [the contact](#4-say-who-to-ask) from stage 7? They have not traveled. Add them in Production now, with the same steps. And in Tests, take the badge off the model and the report, in the same place where you added it: there is only one good one.

### 8. Get it running every night

<!-- video 7 6:41 -->

People can see it now. It still has to fill up by itself, and nobody should go on looking at the old one.

#### 1. Set the schedule there, and stop the one in Tests

*You are in: VS Code · the chat with Claude*

The schedule of Tests does not travel. Ask Claude for another one, with the name of the workspace:

> **You:** I want Production to load by itself every night
>
> **Claude:** I suggest that Fabric runs the pipeline of Production every day at 03:00. Shall I schedule it?
>
> **You:** Yes, at 03:00
>
> **Claude:** Scheduled: every day at 03:00.

Did Tests have a schedule, the one from [stage 4](#10-give-it-a-schedule)? Stop it. With both of them on, Fabric does the same work twice:

> **You:** Stop the schedule of Tests
>
> **Claude:** Stopped. The tables and the report are still there.

#### 2. Ask for the email, there too

*You are in: Fabric*

The email that tells you about a failure is set on each pipeline. The one you set in Tests does not work for this one:

1. Open the **Production** workspace, and in it the pipeline, `coffee_sales_pipeline`.
2. Click **Schedule**. It is at the top, in the **Home** tab.
3. In **Failure notifications**, write who gets the email, and choose them: you, and somebody else. It saves by itself, as soon as you choose the person: if you reload the page, it is still there. Do you see a **Save** button? Then click it.

**What to check:** in the list of Production, the **Next refresh** column says when the pipeline is due: at 03:00. In the list of Tests, there is nothing next to its pipeline.

#### 3. Upload each day's file to Production

*You are in: VS Code · the chat with Claude*

Is your data in files? Until today you wrote “upload today's file”. From today, say where too:

> **You:** Upload today's file to Production

Paste its path after that. At night it loads. Tests does not need it any more, unless you want to try something with it. And if your data comes from a connection, you do not have to do anything.

> **Have you only done stage 2?** Skip this one: yours is in [step 12](#12-todays-file-arrives).

#### 4. Close the link to Tests

*You are in: Fabric*

People already have the link to Production: you sent it in step 7, when you shared the report. Had you shared the one of Tests too? What is left is to close it, and there is no hurry:

1. Check that you did not forget anyone: whoever looked at the report of Tests needs the one of Production.
2. Has someone told you that they open it with their own account, and see the data? If not, wait.
3. Only then, [stop sharing](#2-then-stop-sharing-the-report) the one of Tests. In the Tests workspace, in the three dots of the report, click **Manage permissions**, and remove the links and the people.

**Be careful:** the roles in Tests, if you have them, stay there. They are inside the model. Without them in Tests, the next trip removes them in Production too, and whoever has the report sees everything.

**What to check:** people open the report of Production. In Tests, only you get in now, or whoever helps you build it.

### 9. Make the change in Tests

<!-- video 7 7:18 -->

<!-- group A change that travels -->

*You are in: VS Code · the chat with Claude*

The accountants ask for one more total: the sales with tax. Tell Claude, with the name of the workspace first, Tests:

> **You:** In Tests, add a total: Sales with tax, at 10%
>
> **Claude:** Done, in Tests: Sales with tax, 20,904.51. Production has not changed.

Claude changes three pieces: the gold notebook, the model and the report. If it asks you before each one, say yes.

Look: it is a new total, next to the others. Sales stays as it is. If you put the tax inside Sales, you change a number that people already know, and nobody knows why.

**What to check:** Claude says 20,904.51, and that Production has not changed.

> **Have you only done stage 2?** Where it says 20,904.51 here, you get 20,627.09.

### 10. Look at it before anyone else

<!-- video 7 7:44 -->

*You are in: Fabric*

Open the report of **Tests**. Nobody else has seen the change yet, so this is the moment to find the mistakes. Ask yourself three questions:

1. **Is the name clear?** Anyone understands “Sales with tax”. Nobody understands “Total 2”.
2. **Does the number make sense?** 19,004.1, plus 10%, is 20,904.51. Do the math.
3. **Is everything else still right?** Sales, 19,004.1. Units, 8,932. Sales lines, 370.

Is there something you do not like? Ask Claude, and look at it again. As many times as you want: people still see Production, as it was.

**What to check:** the report of Tests has four totals. The one of Production, three.

> **Do you already have four totals, and you add another one?** It is worked out in the same way, and it is in the model. But the report of this guide only shows the first four. Tell Claude which ones you want to see.

### 11. Save a version, and take it there

<!-- video 7 8:01 -->

*You are in: VS Code · the chat with Claude*

Before you take it, pick your moment. Not at nine: the accountants are looking. While the change travels, the report of Production can be missing some numbers. Better when nobody is looking at it.

And save a version. It is your way back, if something goes wrong:

> **You:** Save a version: Sales with tax
>
> **Claude:** Version 4, saved: Sales with tax.

If you did not do [stage 8](#8-your-versions-with-git), yours is version 1. Now, go ahead:

> **You:** Take it to production
>
> **Claude:** This is the plan. Nothing has changed yet:
>
> - Three pieces change: the gold notebook, the model and the report.
> - The other four pieces stay as they are.
> - New totals: Sales with tax.
>
> Shall I take it there?
>
> **You:** Yes
>
> **Claude:** Done. I have changed three pieces, and I have not touched the other four. No piece of Production reads the data of Tests. And the four totals are the same in both: Sales with tax, 20,904.51.

This time it is shorter: only what has changed travels. These three pieces take between six and seven minutes. One alone, between three and five.

**What to check:** open the report of Production. It has four totals, and Sales is still 19,004.1.

> **Had you already shared it?** The model has been written again, so Claude asks you if it should check that the others still see their data. Say yes. Do you have roles? Look at it yourself too: in Fabric, in the three dots of the model of Production, click **Security**. Each person still has to be in theirs.

> **Did you change something by hand in Tests?** A chart in the report, for example. It travels too, and the plan says so. Did you add a page? Before you save, go back to the first one: the report opens on the page that you had in front of you.

> **Does it say that there is nothing to take there?** Production is already like Tests. Are you sure that you made the change in Tests, and not in another project?

> **Does it ask about a piece that someone changed in Production?** If you take yours, that change is lost. Do you want to keep it? Make it in Tests too. Is it fine to lose it? Say so: before it takes yours, Claude saves a copy in the folder of Production.

### 12. Today's file arrives

<!-- video 7 8:37 -->

*You are in: VS Code · the chat with Claude*

Now, a day like any other. The café brings the file of the third day, with four sales. It goes to Production, and only there:

> **You:** Do the third day, in Production
>
> **Claude:** Production has added today's four sales: 19,092.1. Tests is still at 19,004.1. If Production were reading the data of Tests, its number would not have moved.

This is how both of them are now:

| Total | Tests | Production |
|---|---|---|
| Sales | 19,004.1 | 19,092.1 |
| Units | 8,932 | 8,976 |
| Sales lines | 370 | 374 |
| Sales with tax | 20,904.51 | 21,001.31 |

This is the test that leaves no doubt: each workspace has its own data. What if you compare them now?

> **You:** Compare Tests and Production
>
> **Claude:** Production has one more file, `sales_day_3.csv`. The totals are not the same any more, and that is right: each workspace has its own data. The ones of Production match its own files. If you want to compare them again, load that file in Tests too.

**What to check:** open both reports. The one of Production says 19,092.1, and the one of Tests is still at 19,004.1.

> **And with your own data?** Write “today's file has arrived, load it in Production”, and paste its path: it loads right away. Can it wait until night? Write “upload today's file to Production”, as in [step 8](#8-get-it-running-every-night).

> **Do you want them to be the same again?** Write “do the third day, in Tests”. Both of them say 19,092.1.

> **Have you only done stage 2?** Your project does not know yet how to load only what is new. Teach it in Tests, with [stage 4](#4-ask-it-to-load-only-what-is-new), and take it to Production as in step 11.

### 13. From today, you change it in Tests

<!-- video 7 9:13 -->

*You are in: VS Code · the chat with Claude*

The rule is short: you change it in Tests, you look at it in Tests, and you take it to Production. Claude follows it too:

> **You:** In Production, change the name of a total
>
> **Claude:** This is the copy in Production. Change it in Tests, and bring it here. Shall I do it in Tests?

**What to check:** Claude changes nothing in Production, and offers to do it in Tests. If you only wanted to see it, say no.

In Production you only do four things:

1. Load each day's data.
2. Set the schedule, and its email.
3. Share the report, with its badge and its contact, and put each person in their role.
4. See what has failed.

**Be careful:** it is a rule, not a lock. In Fabric, anyone with permission can change a piece of Production by hand. So give very few keys there. Whoever only looks at the report does not need one.

**This is what you need if you work alone.** Are you not in a team? Go to [step 21](#21-go-back-to-the-last-good-version), which is for the day when something goes wrong. What comes next are other ways to take the changes, for teams.

### 14. With buttons: the deployment pipeline

<!-- video 7 9:52 -->

<!-- group The tool in Fabric -->

*Only for teams*

Fabric has its own tool to take the changes there, and it works with buttons. It suits a team that wants to see what will change before it goes up.

- **Deployment pipeline.** It joins two workspaces, or more, and takes the pieces from one to another. It does not take the data. *Like a service elevator between the two kitchens: it takes the recipes up, not the dishes.*

To deploy is to take something to where people use it. That is the name of the button: **Deploy**. And do not mix it up with the pipeline that you already have: that one moves the data, and this one moves the pieces.

**Be careful:** do not connect the workspaces that Claude built. The elevator can put the model from Tests in Production. Both ways are good: mixing them is what causes trouble. That is why you are going to practice with two other workspaces here.

And one more warning: for now, moving models with it is in preview. Microsoft can still change it.

**Are you preparing for an exam?** This tool is in both of them, DP-700 and DP-600.

#### 1. Create two workspaces to practice

*You are in: Fabric*

Do [step 3](#3-create-the-production-workspace) again, twice:

1. A workspace called `Practice 1`. It plays the part of Tests.
2. Another one called `Practice 2`. It plays the part of Production.

Both of them, with the same capacity as yours. And both of them, empty.

#### 2. Build another café, in the first one

*You are in: VS Code · the chat with Claude*

Open a new chat, and paste this line. It builds a separate project, called Practice, with the data of the example:

```
/fabric-starter:new-project lang=en project="Practice" workspace="Practice 1" from=example fresh=ask change=all who=report code=yes
```

It is [stage 2](#2-your-first-project) again, and it takes the same time. Say yes to the plan, and then to each step, up to the pipeline.

**What to check:** the workspace `Practice 1` has seven pieces, and all of them start with `practice`. Its report says 18,751.9 in Sales.

#### 3. Create the deployment pipeline

<!-- video 7 10:21 -->

*You are in: Fabric*

1. On the left, click **Workspaces**. At the very bottom, click **Deployment pipelines**.
2. Click **New pipeline**. Give it a name, such as `Practice elevator`, and click **Next**.
3. Fabric suggests three stops: **Development**, **Test** and **Production**. It calls them stages. Decide now how many you want: after this, you cannot change the number. Here there are two. Delete the one in the middle, with its trash can, and click **Create and continue**.
4. In **Development**, where it says **Add content to this stage**, choose `Practice 1`, and click **Assign**, which is a check mark ✓.
5. In **Production**, do the same with `Practice 2`.

**What to check:** each stop has its workspace. The first one shows your seven pieces. The second one, none.

> **Is your workspace not in the list?** It has to meet three conditions: you are its admin, it has a Fabric capacity, and it is not in another deployment pipeline already.

#### 4. Compare, and send it up

<!-- video 7 10:44 -->

*You are in: Fabric*

You always start from the place where things arrive:

1. Click the stop **Production**. Below it there is a list with the pieces of both workspaces.
2. Look at the label of each piece. It tells you how alike the two workspaces are.
3. Next to the button **Deploy** it says where they come from. It has to be **Development**.
4. Select your seven pieces, and click **Deploy**.
5. A window opens, **Deploy to this stage**, with the list of what is going up. Today, all seven are new. Another day, what you have changed is in another tab.
6. The box about going on if something fails comes **checked**. Leave it like that: if one piece fails, the others go up.
7. If you want, write something in **Add a note**. Click **Deploy** again, and wait: it usually takes less than a minute. At the end, a message tells you that it went well.

These are the labels:

| If it says… | It means |
|---|---|
| **Only in source** | It is new: it is not in Production yet |
| **Different from source** | It is in both, and it is not the same. You see it when you change something in the first workspace |
| **Same as source** | It is the same in both: that is how it stays when you send it up. There is no need to do it again |
| **Not in source** | It is only in Production. It stays as it is |

And what does go up? The pieces, and a surprise or two:

| What | Does it go up? |
|---|---|
| The notebooks, the model, the report and the pipeline | ✓ yes |
| The lakehouse | ✓ yes, but empty. You have to fill it there |
| The schedule of the pipeline, and the ones of the notebooks | ✓ yes. With the guide they did not travel |
| The passwords, the permissions, and the people of each role | ✗ no |
| The schedule of the model, the badge and the contact | ✗ no |

**Be careful:** the schedule of the pipeline arrives in Production just as it is in Tests. Is it off there? The one in Production turns off too, and nobody tells you: the next morning there is no new data. The day you use the deployment pipeline for real, do two things:

1. Set the schedule only in Production. In Tests, do not leave one there, not even turned off: delete it. That way, the one in Production stays as it was.
2. After every trip in which the pipeline goes up, open the one in Production, click **Schedule**, and check that its schedule is still on.

> **How do you delete a schedule?** Open the pipeline, and click **Schedule**. In that schedule, click the pencil, **Edit**. At the very bottom, click **Delete schedule**. The switch does not delete it: it only turns it off.

**What to check:** the stop **Production** says that the deployment went well, with its time. And in the workspace `Practice 2` there are the seven pieces, with the same names.

> **Did a piece not go up?** The reason is in **Deployment history**. The others did go up.

> **Is there a new report?** Select its model too: if the model is not there, the deployment fails. The button **Select related** selects it for you.

> **Is there a piece that you cannot select?** It is the SQL analytics endpoint, which goes inside the lakehouse. It is created by itself. Microsoft says that you will be able to send it up from February 2027.

> **Is your screen not like this?** There is a new one and an old one. You go from one to the other with a switch, at the top right.

### 15. The trap: look at where the model reads from

<!-- video 7 11:32 -->

*Only for teams*

Some models do not keep the data: they read it straight from the lakehouse. They are called **Direct Lake**, and the café's model is one of them. They have the address of their lakehouse written inside, and when they go up, they arrive with the old one. You are going to see it, and to fix it.

#### 1. Open the new report

*You are in: Fabric*

1. Open the workspace `Practice 2`. In the three dots of the model, `practice_model`, click **Refresh now**.
2. Open the report. Sales says 18,751.9. It looks as if everything went well.
3. Now open the lakehouse, `practice_data`. It is empty.

So where do those 18,751.9 come from? From `Practice 1`. There is no error, and no warning. And the number matches.

You can also see it in the drawing of the lineage, the one from [stage 7](#12-follow-the-drawing-lineage). Open it in `Practice 2`. The lakehouse has the same name in both workspaces, so do not trust the name: look at which workspace it is in. If it is not `Practice 2`, its card says so.

**What to check:** the report has numbers, and its lakehouse has no data. That is the trap.

#### 2. Fill the second workspace

*You are in: Fabric*

To know which kitchen a number comes from, the two of them have to give a different one. First, get the files ready on your computer:

1. Download the two files of the example: [sales.csv](https://github.com/LargoLujan/fabric-starter/blob/main/skills/new-project/example/en/sales.csv) and [products.csv](https://github.com/LargoLujan/fabric-starter/blob/main/skills/new-project/example/en/products.csv). On each page, the button is **Download raw file**, an arrow that points down, at the top right.
2. Open `sales.csv` with Notepad: right-click, **Open with**, and **Notepad**.
3. The first sale is `1,2026-09-01,1,29,1.5`. Change the 29 to 129, and save. That is 150 more in the sales.

Then upload them to `Practice 2`:

1. Open its lakehouse, `practice_data`. On the left, in the three dots of **Files**, click **New subfolder**. Call it `landing`, and click **Create**.
2. In the three dots of `landing`, click **Upload** and **Upload files**. Choose the two files, and click **Upload**.
3. Go back to the workspace, open the pipeline, `practice_pipeline`, and click **Run**. Wait until it ends. This pipeline already uses the notebooks from here, and not the ones of `Practice 1`.

**What to check:** the lakehouse of `Practice 2` has tables now. Its report should say 18,901.9. But open it: it still says 18,751.9. It is reading from the kitchen next door.

#### 3. Put the address in a parameter

<!-- video 7 12:10 -->

*You are in: Fabric*

You fix the trap with a rule:

- **Deployment rule.** It changes something in a piece as soon as it arrives. Here it says: when this model arrives, change its address to the one here. *Like a note on the door of Production.*

But the rule does not look inside a text. It only knows how to fill in a **parameter**, which is a blank with a name. So, first, the address has to go into one.

Write down the codes of `Practice 1` and of `Practice 2`. There are two for each workspace. Open its lakehouse, and look at the address in the browser: after `groups/` there is the one of the workspace, and after `lakehouses/`, the one of the lakehouse.

Copy this text into Notepad, and in the last line put the two codes of `Practice 1`:

```tmdl
createOrReplace

	expression OneLake =
			let
			    Source = AzureStorage.DataLake(OneLakeSourceUrl, [HierarchicalNavigation = true])
			in
			    Source

	expression OneLakeSourceUrl = "https://onelake.dfs.fabric.microsoft.com/WORKSPACE-CODE/LAKEHOUSE-CODE" meta [IsParameterQuery = true, IsParameterQueryRequired = true, Type = "Text"]
```

And now, take it to the model:

1. In the workspace `Practice 1`, in the three dots of `practice_model`, click **Open** and, inside it, **Open semantic model**.
2. At the top right it says **Viewing**. Change it to **Editing**: if not, it does not let you save anything. A green notice appears: Fabric changes the format of the model, and starts to keep its versions. That is normal.
3. At the bottom there are three tabs. Click the third one, **TMDL view**. It is the model, written as a text. Microsoft is still testing it. The first time, a window introduces it: click the button to try it.
4. Delete the example that comes with it, and paste your text, with your two codes already in it. Paste it just as it is: the gaps at the start of each line count too.
5. Click **Preview**. On the left there is the model as it was, and on the right, as it will be, with what is new in green. If there are lines that are not yours, such as `lineageTag`, Fabric adds them.
6. Check that your two codes are right: you cannot undo what comes next. Click **Apply**, and wait for the message that says that the changes are applied.
7. Go back to the workspace and, in the three dots of the model, click **Refresh now**.

**What to check:** open the report of `Practice 1`. It still says 18,751.9. The address is the same, but now it is in a blank that can be filled in.

> **Does the table show a red triangle?** That is normal after you apply the text. It goes away when you refresh the model.

> **Does it say “Pending changes”?** The model was built with an older version of the guide. [Update the guide](#1-update-the-guide-and-open-a-new-chat), open a new chat, and write: “build the model of Practice again”. Then do this step again.

#### 4. Add the rule, and send it up again

*You are in: Fabric*

You have to send the model up twice. The first trip takes the blank. The second one, with the rule already there, fills it in.

1. Go back to your deployment pipeline. It is in the same place where you created it. Click **Production**, select only `practice_model`, and send it up.
2. In the box of that same stop, click the icon of the rules, **Deployment rules**. A list opens: choose `practice_model`.
3. Open **Parameter rules**, and click **Add rule**.
4. In **From**, choose `OneLakeSourceUrl`. In **To** there is a list, with the address that it has now, the one of `Practice 1`. Open it, and choose **Other**.
5. A box with the address appears. Change its two codes to the ones of `Practice 2`: the one of the workspace goes first, and then the one of the lakehouse.
6. Click **Save**. To leave, close the panel twice: the first time takes you back to the list.
7. Send the model up again. Until the next trip, the rule does nothing.
8. In `Practice 2`, in the three dots of the model, click **Refresh now**. Then open the report.

**What to check:** the report of `Practice 2` says 18,901.9, and the one of `Practice 1` still says 18,751.9. Each one reads from its own kitchen now.

The rule stays there for the next trips. But after each one, always do two things: refresh the model of Production, and look at where it reads from.

> **Does the model say “Different from source”, and you did not touch it?** It is because of the rule: the label changes when you save it. It goes away when you send the model up again.

> **Does the report of `Practice 2` give an error?** The last point is missing: until you refresh it, the model has not read its lakehouse.

> **Does it not let you add the rule?** Only the owner of the model can. Does it belong to someone else? [Stage 7](#19-take-over-the-piece-of-someone-who-is-gone) shows you how to take it over.

> **Did it go up before, and now it fails?** Someone may have removed or changed the parameter in the first workspace. Then the rule does not work any more. Remove it, send the model up, and add it again.

### 16. The variable library

<!-- video 7 13:22 -->

<!-- group What changes in each place -->

*Only for teams*

The recipe is the same, but sometimes one thing changes. For example, the input folder: in Tests, just a few files. In Production, the real ones. If you write it inside the notebook, you have to change it on every trip. And one day, you forget.

That is what the library is for:

- **Variable library.** One more piece in the workspace, with the values that change. The notebook no longer has the folder written in it: it asks, every time. *Like the same recipe, with the ingredients of each kitchen.*
- **Value set.** The values of one place. In each workspace one is active, and only one. *Like the shopping list of each kitchen.*

In the café? You do not need it. The notebooks look for the lakehouse by its name, and it has the same name in both workspaces. And there are two things that the library does not do:

- It does not fix the trap from before: the model and the report do not read it.
- It is not a place for passwords: anyone who opens the library can see the values.

#### 1. Create the library

*You are in: Fabric*

1. In `Practice 1`, click **New item**, and choose **Variable library**.
2. Call it `Settings`, and click **Create**. Names here have only plain English letters.
3. Click **New variable**. For the name, `input_folder`. For the type, **String**, which is a text.
4. In that same line, in **Default value set**, write the folder of Tests: `landing/tests`.
5. Click **Add value set**, and call it `Production`. Do not choose **Set as active**: here, the value of Tests is the one that counts. Click **Create**.
6. Another column appears, `Production`, already filled in with the value of Tests. Change it to the other folder: `landing/daily`.
7. Click **Save**.

**What to check:** there is one line, `input_folder`, with two values. One for each place.

#### 2. Read it from a notebook

*You are in: Fabric*

In `Practice 1`, click **New item**, and choose **Notebook**. It asks you for a name: write `try_settings`. Paste these two lines, and click **Run all**:

```python
settings = notebookutils.variableLibrary.getLibrary("Settings")
print(settings.input_folder)
```

**What to check:** below it says `landing/tests`.

In a real notebook, you use that folder like this, to read a file:

```python
sales = spark.read.csv(f"Files/{settings.input_folder}/sales.csv", header=True)
```

> **And in a pipeline?** It can read it too. At the bottom, in the tab **Library variables**, click **New**, and choose your variable. Then it is in **Add dynamic content**, in the box where you need it.

#### 3. Send it up, and activate its set

<!-- video 7 13:52 -->

*You are in: Fabric*

1. In your deployment pipeline, click **Production**. Select the two new pieces, `Settings` and `try_settings`, and send them up.
2. In `Practice 2`, open `Settings`. In the three dots of `Production`, click **Set as active**. A window opens to confirm it: click **Set as active** again.
3. Click **Save**.
4. Open `try_settings`, and click **Run all**.

**What to check:** now it says `landing/daily`. The notebook is the same, and the folder is another one.

**Be careful:** that choice does not travel. If you forget to activate it there, Production uses the value for Tests, and there is no error.

> **Is the notebook started by a program, and not by a person?** For now, that way it cannot read the library. Keep it in mind for the steps that come next.

### 17. Publish from Git, with fabric-cicd

<!-- video 7 14:53 -->

<!-- group Let it publish by itself -->

*Only for teams*

> **I have not been able to test steps 17 to 20.** They come from the documentation of Microsoft and of GitHub. Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

So far, someone presses a button. It can also press itself. The team's code is in a repository: a change arrives, and a computer at GitHub takes it to Fabric. It is the alarm clock that turns on the coffee maker.

Do you publish alone, once a month? It is not worth it: setting it up takes longer than doing it by hand. This is for a team with programmers, and with its code in Git.

That makes three names that sound alike. Each one does one thing:

| It is called… | And it does this |
|---|---|
| Data pipeline | It moves the data, every night |
| Deployment pipeline | It moves the pieces from one workspace to another. Someone presses a button |
| GitHub Actions. In Azure DevOps, Azure Pipelines | It runs commands on a computer that is not yours. Here, the ones that publish |

The work is done by **fabric-cicd**: an open-source program, supported by Microsoft. It reads a folder in your repository, and publishes all of its pieces to the target workspace. All of them, every time.

Before you start, you need three things:

1. **The team's repository**, `coffee-sales-fabric`. It is the one that Fabric filled, in [stage 8](#13-connect-your-workspace-to-a-repository). The one with your Claude versions is not meant for this.
2. **A target workspace, empty.** Create it as in step 3, and call it `Practice 3`. The day you do it for real, it will be your Production.
3. **A setting in your organization**, the one that lets programs into Fabric. In many companies it is already on.

Do you not know if it is? Send this to your Fabric administrator:

> Hello. Can you check if a setting in Fabric is on? It is in Tenant settings, and its name is “Service principals can call Fabric public APIs”. It is to publish our pieces from GitHub. The program only gets into the workspaces where we give it permission.

**Be careful:** the target cannot be the Production that Claude built, or a workspace of your deployment pipeline. Each workspace, with only one way to take the changes there.

#### 1. Write down three codes

*You are in: Fabric*

The problem of the address is back: the model has the one of Tests written inside. There is no rule here. You tell the program in a file, and for that you need the codes:

1. Open the lakehouse of **Tests**, and look at the address in the browser. After `groups/` there is the code of the workspace, and after `lakehouses/`, the one of the lakehouse.
2. Open the workspace `Practice 3`. Its own code is after `groups/`. It does not have a lakehouse yet.

**What to check:** you have three codes in Notepad, and next to each one, whose it is.

#### 2. Write the three files

*You are in: GitHub*

Open the team's repository, `coffee-sales-fabric`. You create all three in the same way:

1. Click **Add file** and **Create new file**.
2. Write the name with its folder, exactly as it is. When you type the slash, `/`, GitHub creates the folder.
3. Paste the text in the big box.
4. Click **Commit changes**, and again **Commit changes** in the window that opens.

The first one says which address to replace with which. It is called `workspace/parameter.yml`:

```yaml
find_replace:
  - find_value: "TESTS-WORKSPACE-CODE"
    replace_value:
      PROD: "$workspace.$id"
    item_type: "SemanticModel"
  - find_value: "TESTS-LAKEHOUSE-CODE"
    replace_value:
      PROD: "$items.Lakehouse.coffee_sales_data.$id"
    item_type: "SemanticModel"
```

Put your two codes of Tests where it says `CODE`, and leave the quotes. Do not touch what starts with `$`: the program puts the codes of the target there by itself. Is your lakehouse not called `coffee_sales_data`? Write its name.

The second one is the command to publish. It is called `.deploy/fabric_workspace.py`, and you paste it exactly as it is:

```python
import os
from pathlib import Path

from azure.identity import AzureCliCredential
from fabric_cicd import FabricWorkspace, publish_all_items

root = Path(os.getenv("GITHUB_WORKSPACE", ".")).resolve()

production = FabricWorkspace(
    workspace_id=os.environ["WORKSPACE_ID"],
    environment="PROD",
    repository_directory=str(root / "workspace"),
    item_type_in_scope=["Lakehouse", "Notebook", "DataPipeline", "SemanticModel", "Report"],
    token_credential=AzureCliCredential(),
)

publish_all_items(production)
```

The third one is the alarm clock: it tells the computer at GitHub what to do, and in which order. It is called `.github/workflows/publish.yml`, and you paste it exactly as it is too:

```yaml
name: Publish to Production

on: workflow_dispatch

permissions:
  id-token: write
  contents: read

jobs:
  publish:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: '3.12'
      - run: pip install fabric-cicd
      - uses: azure/login@v3
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          allow-no-subscriptions: true
      - run: python .deploy/fabric_workspace.py
        env:
          WORKSPACE_ID: ${{ vars.WORKSPACE_ID }}
```

The line that says `workflow_dispatch` makes it start only when someone presses a button. To begin with, it is better that way.

**What to check:** the page of the repository has two new folders, `.deploy` and `.github`. And inside `workspace`, next to your pieces, there is `parameter.yml`.

> **What is `PROD`?** The name of the place where things arrive. It has to be the same in the first file and in the second one. If not, the addresses are not replaced, and there is no error.

### 18. Give the program its own account

<!-- video 7 15:55 -->

*Only for teams*

That computer has to sign in to Fabric. But it is not a person: it cannot check a code on a phone. It signs in with the account of an application, which you already saw in [stage 6](#15-what-closes-each-door-and-your-case). It is called a **service principal**, and it only gets in where you give it permission.

#### 1. Create the account

*You are in: your browser · Microsoft Entra*

Microsoft Entra is the page where your company keeps its accounts. You sign in with the same one that you use in Fabric.

1. Open [Microsoft Entra](https://entra.microsoft.com). On the left, click **Entra ID**, and then **App registrations**.
2. Click **New registration**.
3. Give it a name, such as `publish-to-fabric`. Leave the rest as it is. Click **Register**.
4. Its page opens. Copy two codes into Notepad: **Application (client) ID** and **Directory (tenant) ID**.

**What to check:** you have both codes. The first one is the one of the program's account, and the second one, the one of your company. They are not passwords.

> **Does it not let you register it?** Your company has closed it. Ask whoever manages the accounts to create it, and to make you its owner. You need that for step 19.

#### 2. Give it a small key

*You are in: Fabric*

1. Open the workspace `Practice 3`, and click **Manage access**.
2. Click **Add people or groups**, and write the name of the account, `publish-to-fabric`. Choose it when it comes up.
3. In the list of roles, choose **Contributor**, and click **Add**.

That key, and only in that workspace. It does not need any in Tests: it takes the pieces from Git.

**What to check:** the list of who has access shows `publish-to-fabric`, and next to it, **Contributor**.

#### 3. Tell GitHub who it is

*You are in: GitHub*

On the page of the team's repository:

1. Click **Settings**, the last tab at the top. On the left, click **Secrets and variables**, and then **Actions**.
2. Click **New repository secret**. For the name, `AZURE_CLIENT_ID`. Paste the code of the account, and click **Add secret**.
3. Make another one like it. For the name, `AZURE_TENANT_ID`. Paste the code of your company.
4. Open the tab **Variables**, and click **New repository variable**. For the name, `WORKSPACE_ID`. Paste the code of the workspace `Practice 3`, and click **Add variable**.

**What to check:** there are two secrets and one variable, and their names are the same as here, in capital letters.

> **And where does the password go?** There is none. It is better that way: nobody can lose it, or copy it. In the next step, GitHub and Microsoft learn to recognize each other. Does another tool ask you for one some day? It goes in GitHub's secrets, or in Azure Key Vault. Never in a file in the repository: the whole team can see it, and it stays in the history forever.

### 19. Publish, and look at where it reads from

*Only for teams*

Microsoft still has to recognize your repository. For that, it needs its exact name, letter by letter. And the easiest way to see it is to run it once, knowing that it is going to fail.

#### 1. Run it, so that it fails

*You are in: GitHub*

1. In the repository, click the tab **Actions**. On the left, click **Publish to Production**.
2. On the right, click **Run workflow**, and again **Run workflow** in the small window.
3. Wait a minute. There is a new line, with a red cross. That is what you are looking for.
4. Open it, and click **publish**. Then open the step with the cross: it is the one of `azure/login`.
5. Look for `subject claim`, and copy what comes after the dash.

It is something like this:

```text
repo:my-team@123456/coffee-sales-fabric@456789:ref:refs/heads/main
```

It is the full name of who is calling: your team, your repository and the branch `main`. GitHub adds the numbers. If your repository is old, it may not have them: copy it as it is.

#### 2. Introduce it to Microsoft

*You are in: your browser · Microsoft Entra*

1. Go back to [Microsoft Entra](https://entra.microsoft.com). In **App registrations**, open `publish-to-fabric`.
2. On the left, click **Certificates & secrets**. Open the tab **Federated credentials**, and click **Add credential**.
3. In **Federated credential scenario**, choose **Other issuer**.
4. In **Issuer**, paste `https://token.actions.githubusercontent.com`.
5. In **Subject identifier**, paste the name that you copied. On some screens, the box is called **Value**.
6. Give it a name, such as `github-main`, and click **Add**.

From now on, Microsoft trusts that repository, and only its main branch. It is called **federation**, and you will see it written as OIDC.

**What to check:** **Federated credentials** shows `github-main`.

> **There is also one for GitHub in the list. Why not that one?** It writes the name for you, but it may leave out the numbers. Then it is not the same, and it does not let you in.

#### 3. Publish

*You are in: GitHub*

1. Go back to **Actions**, and click **Publish to Production**.
2. Click **Run workflow**, and again **Run workflow**. Wait a few minutes.

**What to check:** there is a green check mark. And in Fabric, in the workspace `Practice 3`, there are your pieces.

The green mark means “published”. It does not mean that it is right. The most important part is still missing.

> **Does it fail in `azure/login` again?** The name is not the same. Compare what comes after `subject claim` with what you pasted in Microsoft Entra. Capital letters count too.

> **Does it fail in the last step?** Open it, and read the lines at the end. It is usually one of these two: the account does not have **Contributor** in that workspace, or the setting in your organization is off. Are both of them fine, and it still has no permission? Try the key **Member**.

#### 4. Look at where it reads from

*You are in: Fabric*

The lakehouse has arrived empty, and now that helps you. In `Practice 3`, in the three dots of the model, `coffee_sales_model`, click **Refresh now**. Then open the report:

| The report… | It means |
|---|---|
| Shows no numbers, or a message | ✓ It reads its own lakehouse, which is empty. That is what you want |
| Says 19,004.1 | ✗ It reads the one of Tests. Check the two codes, and that `PROD` is the same in both files |

Does it read its own? Then fill it. It is the same thing that you did in [stage 8](#3-load-only-the-first-day), with the files of the first day. Then refresh the model again.

**What to check:** the report of `Practice 3` says 18,751.9, which is what the first day adds up to. The one of Tests still says 19,004.1.

> **Does it not let you refresh the model?** The program created it, so the program is its owner. [Stage 7](#19-take-over-the-piece-of-someone-who-is-gone) shows you how to take it over.

> **Does the model ask you for a connection?** The first time, you set it by hand. It is in its settings, in **Gateway and cloud connections**, the same place where you chose the card in [stage 6](#4-make-the-model-use-the-card).

### 20. Before you publish, have someone look at it

<!-- video 7 16:29 -->

*Only for teams*

Publishing is easy. The hard part is knowing if you should. Before every trip, three things are needed: a person who says yes, who has really looked at it, and who knows what is going to be deleted.

#### 1. Have someone approve it

*You are in: GitHub*

Right now you have to click **Run workflow**, and whoever clicks it is the one who approves it. For many teams, that is enough.

It can also start by itself, with every change that arrives in `main`. But then you need a door:

- **Environment.** A door with someone who reviews. The trip waits until that person says yes. *Like the head chef, who tastes the dish before it goes out.*

**Be careful:** if your repository is **private**, GitHub asks for the Enterprise plan for this. Do not make it public just for that: anyone would see your code. Without that plan, stay with the button.

> **Do you have that plan, and do you want the door?** There are three changes, in this order. The first one, to create the door:
>
> 1. In the repository, click **Settings**. On the left, click **Environments**, and then **New environment**.
> 2. Call it `Production`, and click **Configure environment**.
> 3. Select **Required reviewers**, and choose who reviews. There can be up to six people: one yes is enough.
> 4. Select **Prevent self-review**. That way, nobody approves their own changes.
> 5. Click **Save protection rules**.
>
> The second one, in Microsoft Entra. With the door, the name of who is calling changes. Add another credential, as in step 19, with the same name and another ending: where it said `ref:refs/heads/main`, write `environment:Production`. What comes before that stays the same.
>
> And the third one, in `publish.yml`. Open it in GitHub, and click the pencil. Replace the `on:` line with these three:
>
> ```yaml
> on:
>   push:
>     branches: [main]
> ```
>
> And below `runs-on`, lined up with it, add one:
>
> ```yaml
>     environment: Production
> ```
>
> Save it with **Commit changes**. That file is a change in `main` too, so the first trip starts right then.
>
> **What to check:** in **Actions** there is a trip waiting. Whoever reviews gets the button **Review deployments**.

> **Do you use Azure DevOps?** It does the same job, with Azure Pipelines, and the approvals are kept apart: whoever changes the file with the steps cannot remove them. Microsoft has a [whole tutorial](https://learn.microsoft.com/en-us/fabric/cicd/tutorial-fabric-cicd-azure-devops). **Be careful:** its example, besides publishing, deletes. Remove the line that says `unpublish_all_orphan_items`.

#### 2. Look at this, before you say yes

<!-- video 7 16:59 -->

*Only to read*

| Look at… | How |
|---|---|
| Where Production reads from. Always the first thing | In the lineage, which workspace the lakehouse is in |
| That no rows are missing, and no sales are repeated | The rows of the table, with the ones of the file |
| That the report says the same as the tables | The total of the report, with the one of gold |
| Who is affected | In the impact analysis, the one from [stage 7](#13-before-you-change-something-look-at-the-impact) |

> **And the model?** It has its own checker, like a spell checker: the **Best Practice Analyzer**. It looks for bad habits: a total with no format, a code that shows and nobody needs, a date saved as text. It does not know if a number is right.
>
> It is in Fabric, on the page of the model, in the menu **Model health**. It opens a notebook that is already written. Click **Run all**, and at the end you get the list.

#### 3. Look at what is going to be deleted

<!-- video 7 17:21 -->

*Only to read*

This is the trap of publishing by itself: some of these tools delete things. For example, `fab deploy`, which runs fabric-cicd from the terminal. By default, it removes from Production everything that is not in your folder: reports, models, notebooks and pipelines. It leaves the lakehouse alone.

The three files of this guide do not delete anything. But if you copy others from the internet, look for these two things:

| If you see… | Do this |
|---|---|
| `unpublish_all_orphan_items`, in a `.py` file | Remove that line |
| A `config.yml`, and nothing that says `unpublish` | Add the two lines below |

```yaml
unpublish:
  skip: true
```

And before you publish, look for anything in Production that is not in your folder. If a report or a model is deleted like that, for now do not count on the recycle bin.

### 21. Go back to the last good version

<!-- video 7 18:02 -->

<!-- group If it goes wrong -->

*Only if something has gone wrong*

*You are in: VS Code · the chat with Claude*

Imagine that you take another change there, and it is wrong: the tax of the café is 10%, and someone typed 21%. People are already seeing it. The first thing you look for is a button to undo it, and there is none. Fabric's own tool does not have one either: its history is only a list.

You fix it the same way you made it: in Tests, and then you take it there. First, go back:

> **You:** In Tests, go back to the last good version, and run the full load again
>
> **Claude:** You have five versions. The last two are number 4, “Sales with tax”, and number 5, “Tax at 21%”. Which one do I go back to?
>
> **You:** Number 4
>
> **Claude:** Done. I put the code of version 4 in Tests, and I ran the full load again. Sales with tax: 20,904.51, as before. What you had a moment ago is not lost: it is version 5.

**Which one is the good one?** The one from before the change that went wrong. Look: if you save a version before every trip, as in step 11, the last one is the very one that fails.

Why the full load? It is explained in [stage 8](#8-run-the-full-load-again): the recipe is back, but not the dish.

Now open the report of Tests, and look at it. Is it as it was before? Take it there:

> **You:** Take it to production

Claude shows you the plan, as always: which pieces change, and which ones stay. Read it, and say yes.

**What to check:** the report of Production is right again. The totals of the two workspaces are not the same if today's file is only in Production. Nothing is wrong: it is the same as in step 12.

> **And to fix it by hand in Production, which is faster?** In a hurry, it is tempting. But the mistake is still in Tests, and it can come back on the next trip.

> **Do you have no version from before?** Then there is nowhere to go back to. Tell Claude what you changed, and ask it to undo it in Tests. Look at it, and take it there. And from today, save one before every trip.

> **Are the pieces right, and the data is what is wrong?** Do not go back to any version. You fix that in [step 22](#22-if-it-is-a-table-fix-it-in-the-table).

> **Did someone delete a piece in Production?** Write “take it to production”. Claude sees that it is missing, and creates it again. Was it the report? It is a new one, with another link: share it again, and give it the badge and the contact again. Was it the model? Its report was deleted with it. Claude creates both: do [step 7](#7-open-it-to-everyone-else) again. Was it the lakehouse? Look first in the [recycle bin](#17-what-comes-back-and-what-does-not): if it is there, it comes back with its data, but you have to share it again. Was it the pipeline? Look first in the recycle bin too: if it is there, it comes back with its schedule and its email. The new one has neither: set them again, as in [step 8](#8-get-it-running-every-night).

### 22. If it is a table, fix it in the table

<!-- video 7 18:32 -->

*Only if the data in Production is wrong*

*You are in: Fabric*

You fix a piece by taking it there again. You cannot do that with a table: the data does not travel. The easiest way is to load everything again.

**Be careful:** does your data come from a place that no longer keeps the old rows? Talk to Claude about it first. The full load only brings in what is still there, and the rest is lost.

If that is not your case, write in the chat with Claude: “In Production, run the full load again”. The pieces stay as they are: only the data comes in again. In the café it takes about four minutes.

And if you cannot do it now? For example, because there is a lot of data, and people are waiting. A lakehouse table remembers how it was. You look at its history, and you go back to the good version. There are two commands, and they go one at a time. The first one shows how it was:

```sql
DESCRIBE HISTORY gold.sales_summary;
```

And the second one goes back to the version that you tell it:

```sql
RESTORE TABLE gold.sales_summary TO VERSION AS OF 12;
```

1. Open the lakehouse that has the table, `coffee_sales_data`. Look at the top to see that it is the one of Production.
2. Click **New SparkSQL Query**.
3. Paste the first command, and click **Run**. The first time it takes about one minute. You get a list. Each line is a version of the table: its number is in `version`, and its time, in `timestamp`. Is it cut off? Drag the right edge of that column.
4. Find the last one from before the mistake, and write its number down. **Be careful with the time:** it ends in Z, and it is not the one on your clock. It is UTC: in New York, take away five hours in winter and four in summer.
5. Delete the command, and paste the second one. Change the 12 to your number before you click **Run**.
6. Go back to the workspace. In the three dots of the model, click **Refresh now**.

**Be careful:** the whole table goes back to how it was then. Whatever came in later is gone. Did you go back to Wednesday? Thursday and Friday are not there any more. And the load of every night does not bring them: it looks for new sales, and silver already has those. As soon as you can, ask for the full load.

**What to check:** open the report. The total is the one from before the mistake.

> **Did the mistake come from further back, from a file or from a silver table?** Fix it there first. Gold is made from what is in silver: if the mistake is still there, it will come back.

> **Does it say that it cannot go back to that version?** The cleanup, `VACUUM`, has already deleted its files. By default it keeps the ones of seven days, as you saw in [stage 4](#13-look-after-the-tables). So do not wait too long.

> **Do you prefer to do it in a notebook?** In the lakehouse, click **Analyze data with**, **Notebook** and **New notebook**. Delete what the cell brings. In the first line write `%%sql`, and below it, the command. Run it with the triangle on the left. When you finish, delete that notebook: it has no place in Production.

### 23. Which one is yours?

<!-- video 7 19:16 -->

<!-- group To finish -->

*Only to read*

There are several ways to take the changes there, and all of them are good. Find your case:

| Your case | With what | Who takes it there |
|---|---|---|
| Only you look at it | One workspace, and your saved versions: [stage 8](#8-your-versions-with-git) | Nobody: it is already there |
| You work alone, and other people look at it | Two workspaces, with the guide and Claude: [step 3](#3-create-the-production-workspace) | Claude, with your yes |
| You are a team, and you prefer buttons | The deployment pipeline, with its rule: [step 14](#14-with-buttons-the-deployment-pipeline) | A person, with a button |
| You have programmers, and the code is in Git | GitHub Actions or Azure Pipelines, with fabric-cicd: [step 17](#17-publish-from-git-with-fabric-cicd) | A program, once someone approves it |

Start with the simplest one that works for you. You can move on to the next one when you need it.

### 24. Five very common mistakes

<!-- video 7 19:45 -->

*Only to read*

They happen to all of us:

| The mistake | What to do |
|---|---|
| Thinking that the data travels | Only the recipe travels. You load the data there: [step 12](#12-todays-file-arrives) |
| Trusting only the totals | First, where each piece reads from: [step 6](#6-two-matching-totals-are-not-enough) |
| Leaving the schedule on in both workspaces | Only in Production: [step 8](#8-get-it-running-every-night) |
| Publishing without seeing what gets deleted | Deletion, turned off. And look first: [step 20](#20-before-you-publish-have-someone-look-at-it) |
| Changing something by hand in Production | You change it in Tests, and you take it there: [step 13](#13-from-today-you-change-it-in-tests) |

### 25. Delete it, if it was a test

Did you build Production only to learn? Remove it like this, in parts. Leave the café in Tests: it is useful to go on practicing.

#### 1. Ask Claude

*You are in: VS Code · the chat with Claude*

Had you shared it? First stop sharing its report, as in step 8. Then write:

> **You:** Delete Production
>
> **Claude:** This is PRODUCTION: what people look at every day, and not a test. I am going to delete seven pieces: the report, the model, the pipeline, the three notebooks and the lakehouse, with all of its data. The workspace stays, empty. And nothing is deleted from Tests. Shall I delete it?

Read the list before you say yes. Did you load files of your own there, which are nowhere else? Keep a copy first: they are in the folder `batches`, inside `Coffee sales - production`, and they are deleted with the rest.

Did you do step 14? Write also “delete the project Practice”.

**What to check:** the Production workspace is empty. And the report of Tests still says 19,004.1.

> **Are you going to keep using the report of Tests?** In steps 7 and 8 you removed its badge, its schedule and its people. If you need them, add them again.

> **Are you completely done, and do you want to delete the café in Tests too?** If you are going on to [stage 10](#10-a-report-in-your-style), wait: it goes on with this café. And always do it later, when Production is gone. If you shared it in stage 6, stop sharing it first, [in the right order](#17-undo-it-in-the-right-order). Then write “delete everything”, and read the list, the same as before.

#### 2. Remove what you made yourself

*You are in: Fabric*

Claude only deletes what it created. The rest you added yourself, by hand. From this list, do only what you have, and in this order:

1. **The deployment pipeline.** Open it. In each stop, at the bottom right, click the three dots and **Unassign workspace**, and then **Unassign**. It goes first: a workspace that is in a deployment pipeline cannot be deleted. Once there is no workspace left in its stops, delete the deployment pipeline too, in the three dots at the top right. It cannot be restored.
2. **The workspaces.** They are Production, and the ones for practice. Open each one. In **Workspace settings**, in **General**, at the very bottom, click **Remove this workspace**, and confirm it. Its card goes with it.
3. **The connection of the card of Production.** It does not go with the workspace. At the top right, click the gear, and **Manage connections and gateways**. Select `Production card`, and click **Remove**.

**Be careful:** a workspace goes with everything that is inside. And the window that asks you does not say its name. Before you remove it, read the name twice: it is right there, in **General**.

**What to check:** click **Workspaces**. Only the ones that you want are left.

#### 3. Remove what is in GitHub, too

*Only for teams*

Did you do steps 17 to 20? There are two things left:

1. **In GitHub**, what the program needs to get in. It is in **Settings**, **Secrets and variables** and **Actions**: delete the two secrets and the variable. And in the repository, delete the file `publish.yml`: without it, nobody can publish again.
2. **In [Microsoft Entra](https://entra.microsoft.com)**, the program's account. In **App registrations**, open `publish-to-fabric`, and click **Delete**.

**What to check:** there are no secrets and no variables left in GitHub, and `publish-to-fabric` is no longer in the list of Microsoft Entra.

### 26. The cheat sheet

<!-- video 7 20:10 -->

*Only to read*

| You want to… | Say it in your own words | Or with the command |
|---|---|---|
| Build Production, or take a change there | “Take it to production” | `/fabric-starter:to-production` |
| Load each day's data | “Today's file has arrived. Load it in Production” | `/fabric-starter:new-data` |
| Leave it uploaded for the night | “Upload today's file to Production” | `/fabric-starter:new-data` |
| Be sure | “Compare Tests and Production” | `/fabric-starter:to-production` |
| Let everyone else see it | “Give me the links to share Production” | `/fabric-starter:data-rules` |
| Have it load by itself | “I want Production to load by itself every night” | `/fabric-starter:table-care` |
| Go back to what worked | “In Tests, go back to the last good version, and run the full load again”. Then, “take it to production” | `/fabric-starter:save-versions` |

You do not need these exact words. Say it your own way: it understands you too.

### 27. What you have now

<!-- video 7 20:37 -->

*Only to read*

You started out cooking on the customer's table. Now you have two kitchens. Remember two sentences:

- The recipe travels, not the dish.
- Two matching totals are not enough: first, where it reads from.

And with this, you have finished a whole block. Look at what you can do now:

- Each person sees what is theirs, and nothing else: [stage 6](#6-who-sees-what).
- People know which report is the good one, and who to ask: [stage 7](#7-order-and-trust).
- You go back to what worked, when something breaks: [stage 8](#8-your-versions-with-git).
- You try things in one place, and take them to another when they are right: this stage.

What comes next is making it better. Begin with what people see the most: [what your report tells, and in which colors](#10-a-report-in-your-style). And if you get stuck, look at the [Help](#help).

## 10. A report in your style

Your report works, but it is the same one for anybody: some totals, a line and some bars, in white and blue. At the end of this stage it tells what you need to know, with the charts that explain it best, and it has your colors. It goes first because what you make after it, the second report and the sheet, already has your style.

You choose what it tells → You choose how it looks → Your report looks like yours

**Tried in Fabric.** I have built three of the ten approaches there from a file: In-store sales, Customer support and Safety at work. I have opened the ten reports there with made-up data, and Power BI gives the same numbers as the guide.

**Before you begin,** you need a report built with the guide. Here we go on with the café. Does it say 19,004.1? Perfect. Does it say 18,751.9? That is the total of the first day, and it is fine too. Is it your data, and not the café? The steps are the same: where it says `coffee_sales`, think of the name of your project.

The command of this stage is new: `/fabric-starter:report-style`. You type `/` in the chat, and it is not there? Your guide is old: [update it](#1-update-the-guide-and-open-a-new-chat). The check there is about another command: this is the one that you have to see.

| What happens to you | Your steps |
|---|---|
| You do not know which numbers to look at | From 1 to 7. First you choose what it tells, and then, the colors |
| The page is fine, and you only want your colors | 1, 2, and from 5 to 7 |
| You have already changed the report by hand | Before you begin, read [step 10](#10-if-you-have-changed-it-by-hand) |
| You have other reports, made without the guide | Also [step 11](#11-take-your-style-to-other-reports) |
| You want to know which data you need | [Step 13](#13-the-ten-approaches-one-by-one) says it, number by number |

### 1. What changes, and what does not

*Only to read*

In a report, two things are chosen, each one on its own:

- **Approach.** What it tells: which numbers, with which charts, and in which order. *Like two newspapers, a sports one and a business one: they talk about the same day, and they do not look alike.*
- **Style.** How it looks: the colors, the background and the font. *Like clothes: you change them, and you are still you.*

Here are four of the ten approaches. It is not the same page in other colors: each one answers other questions.

![Four of the ten pages, in small: Workplace safety, Online sales, Finance and Students. Each one has other charts, in another order.](../images/approaches-en.svg)

What does not change is your data. If the café has sold 19,004.1, it still says so.

Five more words that you are going to see:

- **KPI.** A number that says if something is going well. It is short for “key performance indicator”. *Like a thermometer: 102 is not just another number, it means that you have a fever.*
- **Target.** The number from which you are happy. You set it. *Like the mark on the fuel gauge: below it, the light comes on.*
- **Theme.** The file where Power BI keeps the colors and the font of a report. It works for more than one. *Like a uniform: whoever needs it puts it on.*
- **Color code.** A hash sign and six letters or numbers, such as `#6B4226`. It says one exact color. *Like the reference on a can of paint.*
- **Contrast.** How much the text stands out from what is behind it. *Like a yellow pencil on white paper: it is there, but nobody can read it.*

### 2. See your report in several ways

*You are in: VS Code · the chat with Claude*

Had you closed the window? [Go back to your folder and your chat](#when-you-come-back-another-day). Then, paste this command.

```
/fabric-starter:report-style
```

> **Claude:** Which project is it? The name of its folder is enough.
>
> **You:** Coffee sales
>
> **Claude:** One approach fits your data: In-store sales. I have drawn your report with it, and in twelve styles, on a page that is in the folder of your project: `styles.html`. Look at it. Do you want that approach, or do you keep the usual page and we only change the colors?

The page is in the folder of your project, `Coffee sales`. On the left of VS Code, click `styles.html` with the right button, and choose **Reveal in File Explorer**. There, double-click it: it opens in your browser. The approaches come first, and the styles, below.

**What to check:** each drawing has the name of your project. Is your data in files on your computer, like the café? Then the numbers are yours. Does it come from a database? They are made up, and the page says so: to draw it, there is no need to connect to anything.

### 3. Choose what it tells: the approach

*You are in: VS Code · the chat with Claude*

There are ten, one for each area:

| Approach | What it is for |
|---|---|
| In-store sales | When we sell the most, what sells, and what has the best margin |
| Online sales | Where people leave before buying, and which channel brings the ones who buy |
| Marketing | Which ads bring back more than they cost, and which ones only spend |
| Finance | How much we make, where the money goes, and if it all goes as planned |
| People | How many we are, who comes and goes, and how much time is lost, without singling anyone out |
| Safety at work | Where people get hurt, why, and if it is getting better |
| Students | How many get from the first day to a pass, where they are lost, and which course needs help |
| Operations | If orders go out when they were promised, why some are late, and where the work gets stuck |
| Customer support | Why people contact us, how long they wait, and if we keep up |
| Inventory | What to order now, what there is too much of, and how much money is in the warehouse |

There is no need to try them one by one. Claude looks at the names of your columns, and shows you the ones that come out of your data. The first one is the one that fits best. Is there none for you? The usual page works for any data.

For the café it is easy, because only one fits. Ask for it:

> **You:** The one for in-store sales
>
> **Claude:** Of its seven KPIs, two already come out of your data: Sales, and Average daily sales. One question before we go on: is each row of your file a whole receipt?
>
> **You:** No, a receipt can have several rows
>
> **Claude:** Then I do not count the receipts, because there would be too many. We keep those two.

Take your time to answer. There are things that the data does not say, and only you know. If you say yes here without looking, the average ticket is wrong, and nobody notices.

And the other five? It tells you what they need too:

| To have… | The file of the café needs… |
|---|---|
| Transactions, Average ticket, Units per transaction | How many sales the register rang up |
| Gross margin % | What the things that were sold cost us |
| Return rate | The money that was given back and the sales (before taking anything out) |

That is already half of the help: you know what to write down. If the café adds to its file what each product costs, it gets the margin.

> **Is your data about people?** No approach puts names in the report. In People and in Students, of a group with fewer than five you only see how many they are, and none of its other numbers: that way, nobody is recognized. But whoever opens the report sees all of it. If not everybody should, do [stage 6](#6-who-sees-what) too.

### 4. Keep only a few KPIs

*Only to read*

Which ones are worth it? Ask yourself four questions about each one:

| Ask yourself… | And if the answer is no… |
|---|---|
| Does it answer something that I want to know? | Take it out. It is worked out well, but nobody is going to look at it |
| Can I compare it with something? | 19,004, on its own, does not say if it is a lot. Next to last month, it does. The guide already puts it under each number |
| Can I share it out? | A total says that something is wrong. By days or by products, it says where |
| Would I do something else if it changed? | It is a curiosity, and not a KPI |

Four or five are enough. Each approach begins with the ones that say the most, and shows only the ones that fit. Do you want others? Ask for them by their name: “take Average daily sales out”, or “put Gross margin in too”.

**Do you have a target?** Say it: “I want to sell 250 a day”. When the number falls short, it is shown in red. The guide does not propose any, because the right one depends on your business. You do not have one? Say nothing: the page works the same.

> **Do you want one that is not there?** Tell Claude how it is worked out with your totals. For example: “add Average price, which is Sales divided by Units”.

### 5. Choose how it looks: the style

*You are in: VS Code · the chat with Claude*

Each approach brings a style that goes well with it. The one for shops brings Earth: brown, like coffee. Do you like it? Say nothing. Would you rather have another one? There are twelve:

![The report of the café in the twelve styles of the guide, two in each row: Corporate blue, Navy and gold, Forest green, Burgundy, Graphite and orange, Turquoise, Violet, Earth, One color, High contrast, Night and Clean. All of them have the same numbers: Sales, 19,004.1. Night is the only dark one, and Clean is white, with the colors of Microsoft.](../images/styles-en.svg)

| Style | Good for |
|---|---|
| Corporate blue | Almost everybody: offices, services, public bodies. If you do not know which one, this one |
| Navy and gold | Finance, law and boards: serious, like a printed annual report |
| Forest green | Farming, food, nature and sustainability |
| Burgundy | Wine, hotels, culture and universities |
| Graphite and orange | Industry, building work, logistics and workshops |
| Turquoise | Health, sport, travel and care for people |
| Violet | Education, marketing, design and new companies |
| Earth | Cafés, bakeries, crafts and small shops: warm, like coffee |
| One color | Reports that are printed in black and white: each color is also lighter or darker than the next one |
| High contrast | People who see little, old projectors and rooms with a lot of light |
| Night | Screens on a wall and rooms with little light. It is not for printing |
| Clean | Whoever wants Power BI as it comes: white, with the colors of Microsoft. The report has no theme of its own |

You tell Claude in one sentence. There are three ways:

| If you have… | Say… |
|---|---|
| A style that you like | “Use Forest green” |
| The colors of your brand | “With the colors of my company: #1F5FA8 and #E07B26” |
| Your logo, in a PNG or SVG file | “Take the colors from my logo. It is in the folder of the project, and it is called logo.png” |

One color is enough. Two are better: the first one is the main color, and the second one, the accent. The main color is everywhere, and the accent, only in a few places. That is on purpose: if everything stands out, nothing does.

![The report of the café in the style Earth, with three numbers. One, the main color, brown: the band at the top, the line and the bars. Two, the accent color, orange: a thin line next to each total. Three, the background and the font.](../images/colors-en.svg)

If you want, ask for two more things. **The background:** any of the twelve can be dark. **The font:** there are eight, Segoe UI, Arial, Verdana, Tahoma, Trebuchet MS, Georgia, Calibri and Cambria. You do not know which one? Say nothing: each style brings its own.

> **What are the codes of your brand?** Whoever made your logo or your web page knows them. Do you have the logo in a file? Then you do not need them: copy it to the folder of your project, and tell Claude its name. It is read on your computer, and it goes nowhere.

> **Is your logo a JPG?** Its colors cannot be taken well: they get mixed when it is saved. Open it in Paint, save it as PNG, and give that one.

### 6. Read the plan of the report, and say yes

*You are in: VS Code · the chat with Claude*

Do you save versions, as in [stage 8](#8-your-versions-with-git)? Save one now. If you are not convinced, you go back to the one of before.

Tell Claude what you have chosen:

> **You:** In-store sales, with its style

Claude shows you how it is going to be, and nothing has changed yet:

| What | How it is going to be |
|---|---|
| Approach | In-store sales. When we sell the most, what sells, and what has the best margin |
| KPIs | Sales, Average daily sales |
| Style | Earth. Cafés, bakeries, crafts and small shops: warm, like coffee |
| Colors | #6B4226, in the band of the title and in the bars; #C4782C, to mark what matters |
| Font | Trebuchet MS |
| Background | Light |
| Measured | The text is easy to read, and its colors can be told apart, with color blindness too |

> **Claude:** Average daily sales is Sales divided by the days with data. The other totals give the same as now. Nothing new is created: `coffee_sales_3_gold`, `coffee_sales_model` and `coffee_sales_report` are written again. Shall I do it?
>
> **You:** Yes

It takes about four minutes. When it finishes, Claude shows you what each KPI says:

| KPI | Now | Beside before |
|---|---|---|
| Sales | 19,004 | ▲ Better: Nov 244 → Dec 263 |
| Average daily sales | 207 | ▲ Better: Nov 244 → Dec 263 |

The arrow compares with the same days of before. In the café, December only has one day. That is why it goes next to the first day of November, and not to the whole month.

> **Claude:** I have worked out the two KPIs apart, with your files, and they are the same. If you had the report open, reload the page.

Not convinced by the plan? Do not say yes: ask for something else. Claude shows it to you again, and puts what you have chosen first in `styles.html`, so that you see it before. Do it as many times as you want.

### 7. Open it, and look at the numbers

*You are in: Fabric*

Open the link that Claude gives you, or go into your workspace, **Tests**, and click `coffee_sales_report`. Did you have it open? Press the **F5** key, which reloads the page.

![The report of the café with the approach In-store sales, in the style Earth. At the top, two big numbers: Sales, 19,004, and Average daily sales, 207. Below, what is sold on each day of the week, the best sellers, and the sales of each month. A button says How to read it.](../images/focus-en.svg)

It is read from top to bottom. First, the KPIs, with how they were before. Then, where it happens: which day and which product. At the end, if it is going up. Each chart has a question for a title, and the answer, below.

Does the last column look like a disaster? It is not: December only has one day, and the line below the title says so.

At the top, on the right, there is the button **How to read it**. It takes you to another page, which explains each number: what it answers, how it is worked out, and what to be careful with.

**What to check:** Sales says 19,004. It is your 19,004.1, without the decimal. You have changed what the report tells, and not the data.

> **Had you shared it already?** The link is the same, and the next time that they open it, the new page is there. Did you make a copy for the counter, in stage 6? That one stays as it was.

> **Do you see it white and blue, as before?** Press **F5** again. If it is still the same, tell Claude: “the report still has no style”.

### 8. Do not trust only your eyes

*Only to read*

A nice color can be hard to read. On your screen it is fine, and on the projector of the meeting room, it is not. And some people cannot tell red from green: more or less, one in twelve men, and one in two hundred women.

That is why the plan has a row called **Measured**. The colors are not chosen by eye: they are measured, and they have to pass five checks.

| What is measured | What for |
|---|---|
| The text is easy to read | So that nobody has to get close to the screen |
| Bars and lines stand out from the background | So that the chart is clear on a projector |
| Two colors side by side are told apart | So that two bars in a row do not look like one |
| They are told apart with color blindness too | So that nobody is left out |
| Good and bad do not depend on red and green | So that a warning is seen even if its color is not |

And if the color of your brand does not pass them? In the band it goes as it is: it is your brand. The charts and the text use the same color, a little darker, and the plan tells you. For example, with a yellow:

> **Claude:** #FFE600 goes as it is in the band. In the charts it goes as #BA7D00, and in the text as #946200: the same color, darker, so that it is easy to see.

Of the twelve, only one does not pass them all: Clean, which has the colors of Power BI as they come. The plan says that too.

### 9. Change it as many times as you want

*You are in: VS Code · the chat with Claude*

There is no need to paste the command again. In the same chat, say it in your own words:

| If you want… | Say… |
|---|---|
| A target | “I want to sell 250 a day” |
| Other KPIs | “Take Average daily sales out” |
| Another approach | “Show it to me with the one for Finance” |
| To go back to the usual page | “Take the approach off” |
| To have it on a screen on the wall | “Make it dark” |
| To print it in black and white | “Use One color” |
| To read it on an old projector | “Use High contrast” |
| Another font | “The same one, in Georgia” |
| To leave it without colors | “Take the style off” |

Each time, Claude shows you the plan and waits for your yes. It writes again only what it has to: for a target or a color, the report. For another approach, gold and the model too, and it takes longer.

### 10. If you have changed it by hand

*Only if you have changed something of the report in Fabric*

Claude writes the whole report. If you have moved a chart, or added a page, it sees it and stops before touching anything:

> **Claude:** Somebody has changed the report in Fabric since the last time. Shall I leave it as it is, or write it again? If I write it, I save a copy of yours first.

| If you choose… | What happens |
|---|---|
| To leave it | Nothing is touched |
| To write it again | Your changes leave the report. There is a copy in the folder of your project, inside `copies` |
| Only the colors | Your changes stay. Ask for the theme: “give me the theme in a file”. Put it in yourself, in Fabric: in the report, click **Edit**, **View** and **Theme**. In **Theme settings**, click **Import theme**, choose the file, and save |

### 11. Take your style to other reports

*Only if you use Power BI Desktop*

**Power BI Desktop** is the Power BI of your computer: a free program to make reports. Your colors work there too, even if the guide did not make the report. The approach cannot be taken this way: it is charts, and not colors.

#### 1. Ask for the file

*You are in: VS Code · the chat with Claude*

Say: “give me the theme in a file”. It leaves it in the folder of your project, with a name such as `theme-earth.json`.

#### 2. Put it in the other report

*You are in: Power BI Desktop*

1. Open the report and, at the top, click **Design**.
2. Click **Import theme**.
3. Find the file in the folder of your project, and click **Open**.

> **Is Design not there?** Your Power BI Desktop is an older one. Click **View** and, in **Themes**, the small arrow. Choose **Browse for themes**.

**What to check:** the charts change color right away. The band at the top is not there: it is a piece of your report, and it does not go in the theme.

### 12. If you have Production

*Only if you have done stage 9*

All of this is changed in Tests, like everything else. Look at it there, and take it like any other change: with [step 11 of stage 9](#11-save-a-version-and-take-it-there). If it is only colors, the plan will say that one piece changes, the report. With a new approach, there are more.

Do you ask for it with the folder of Production? Claude says no, and sends you to Tests.

### 13. The ten approaches, one by one

*Only to read*

Look for yours. It says what each KPI answers, and what your data needs to have for it to come out. You do not have it like that? Sometimes it comes out of two other columns: the sales, for example, out of the units and the price.

The name of each KPI goes to the page that its definition comes from. Some of them are in Spanish. The numbers in the drawings are made up.

> **What is in In-store sales?** When we sell the most, what sells, and what has the best margin. Everything goes by the day of the sale.
>
> ![The page of the approach In-store sales, with practice data.](../images/approach-shop-en.svg)
>
> | KPI | What it answers | What it needs |
> |---|---|---|
> | [Sales](https://help.loyverse.com/es/help/sales-summary-report-back-office) | How much did we sell? | The sales (without what was returned) |
> | [Transactions](https://help.loyverse.com/es/help/receipts-section-reports-back) | Are people buying more or fewer times? | How many sales the register rang up and the sales (without what was returned) |
> | [Average ticket](https://www.shopify.com/blog/average-transaction-value) | How much do people spend each time they buy? | The sales (without what was returned) and how many sales the register rang up |
> | [Gross margin %](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/analytics-fields) | Out of every $100 sold, how much is left after paying for the goods? | The sales (without what was returned) and what the things that were sold cost us |
> | [Average daily sales](https://calculator.academy/average-daily-sales-calculator/) | How much do we sell on a normal day? | The sales (without what was returned) and the day of the sale |
> | [Units per transaction](https://www.shopify.com/blog/basket-size) | How many things do people take each time they buy? | How many things were sold and how many sales the register rang up |
> | [Return rate](https://www.shopify.com/blog/retail-metrics) | Out of every $100 sold, how much comes back? | The money that was given back and the sales (before taking anything out) |

> **What is in Online sales?** Where people leave before buying, and which channel brings the ones who buy. Everything goes by the date of each row: the day of the visit or of the order.
>
> ![The page of the approach Online sales, with practice data.](../images/approach-online-en.svg)
>
> | KPI | What it answers | What it needs |
> |---|---|---|
> | [Conversion rate](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/analytics-fields) | Out of every 100 visits, how many end in an order? | The visits that ended in an order and the visits |
> | [Sales](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/analytics-fields) | How much did we sell online? | The sales (without what was returned) |
> | [Sales per visit](https://www.sitecore.com/resources/insights/ecommerce/revenue-per-visit) | How much is each visit worth? | The sales (without what was returned) and the visits |
> | [Cart abandonment %](https://baymard.com/lists/cart-abandonment-rate) | Out of every 100 carts, how many are never paid? | The visits that ended in an order and the carts with something in them |
> | [Checkout abandonment %](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/analytics-fields) | Out of every 100 who start to pay, how many leave? | The visits that ended in an order and how many started to pay |
> | [Average order value](https://woocommerce.com/document/woocommerce-analytics/) | How much do people spend on each order? | The sales (without what was returned) and how many orders there were |
> | [Orders](https://woocommerce.com/document/woocommerce-analytics/) | How many orders came in? | How many orders there were |
> | [Return rate](https://nrf.com/media-center/press-releases/consumers-expected-to-return-nearly-850-billion-in-merchandise-in-2025) | Out of every $100 sold, how much comes back? | The money that was given back and the sales (before taking anything out) |

> **What is in Marketing?** Which ads bring back more than they cost, and which ones only spend. Everything goes by the day of the ad, even if the sale came later.
>
> ![The page of the approach Marketing, with practice data.](../images/approach-marketing-en.svg)
>
> | KPI | What it answers | What it needs |
> |---|---|---|
> | [Return (ROAS)](https://support.google.com/google-ads/answer/13405059) | How much comes back for each dollar I spend on ads? | The sales that came from the ads (in money) and what the ads cost |
> | [Cost per conversion](https://support.google.com/google-ads/answer/6270625) | How much do I pay for each sale or lead? | What the ads cost and how many sales or leads there were |
> | [Profitability (ROI)](https://support.google.com/google-ads/answer/1722066) | Do I make or lose money once I count the product cost? | The sales that came from the ads (in money), what the products that were sold cost you and what the ads cost |
> | [Sales from ads](https://support.google.com/google-ads/answer/6270625) | How much did I sell thanks to my ads? | The sales that came from the ads (in money) |
> | [Ad spend](https://support.google.com/google-ads/answer/2454071) | How much have I spent on ads so far? | What the ads cost |
> | [Conversion rate](https://support.google.com/google-ads/answer/2684489) | Out of every 100 clicks, how many do what you wanted? | How many sales or leads there were and the clicks |
> | [Click-through rate](https://support.google.com/google-ads/answer/2615875) | Out of every 100 times the ad shows, how many get a click? | The clicks and how many times the ad was shown |
> | [Cost per click (CPC)](https://support.google.com/google-ads/answer/14074) | How much do I pay for each click? | What the ads cost and the clicks |

> **What is in Finance?** How much we make, where the money goes, and if it all goes as planned. Everything goes by the month it belongs to, and not by the day it is paid.
>
> ![The page of the approach Finance, with practice data.](../images/approach-finance-en.svg)
>
> | KPI | What it answers | What it needs |
> |---|---|---|
> | [Profit or loss this year](https://www.boe.es/buscar/act.php?id=BOE-A-2007-19966) | Are we making or losing money? | The revenue, the expenses and the month |
> | [Profit margin](https://openstax.org/books/principles-financial-accounting/pages/a-financial-statement-analysis) | Out of every $100 that we bring in, how much do we keep? | The revenue, the expenses and the month |
> | [Profit vs. budget](https://openstax.org/books/principles-managerial-accounting/pages/7-5-explain-how-budgets-are-used-to-evaluate-goals) | Are we doing better or worse than planned? | The revenue, the expenses, what was planned, if it comes in or goes out and the month |
> | [Spending vs. budget](https://openstax.org/books/principles-managerial-accounting/pages/7-5-explain-how-budgets-are-used-to-evaluate-goals) | How much of the spending that was planned have we used? | The expenses, what was planned, if it comes in or goes out and the month |
> | [Revenue this year](https://www.boe.es/buscar/act.php?id=BOE-A-2007-19966) | How much revenue did we bring in? | The revenue and the month |
> | [Expenses this year](https://www.boe.es/buscar/act.php?id=BOE-A-2007-19966) | How much does it cost to keep the business running? | The expenses and the month |
> | [Payroll to revenue](https://www.banque-france.fr/system/files/2023-10/note115_0.pdf) | Out of every $100 that we bring in, how much goes to the team? | What the team costs, the revenue and the month |
> | [Margin of safety](https://openstax.org/books/principles-managerial-accounting/pages/3-5-calculate-and-interpret-a-companys-margin-of-safety-and-operating-leverage) | How far can sales fall before we lose money? | The expenses, if the cost is fixed or variable, the revenue and the month |
> | [Planned profit](https://openstax.org/books/principles-managerial-accounting/pages/7-5-explain-how-budgets-are-used-to-evaluate-goals) | How much did we plan to make by this point of the year? | What was planned, if it comes in or goes out and the month |

> **What is in People?** How many we are, who comes and goes, and how much time is lost, without singling anyone out. Everything goes by month, with the people that there are on its last day.
>
> ![The page of the approach People, with practice data.](../images/approach-people-en.svg)
>
> | KPI | What it answers | What it needs |
> |---|---|---|
> | [Headcount](https://revista.seg-social.es/2019/09/17/que-es-el-informe-de-vida-laboral-de-empresas/) | How many people are on the team right now? | How many people there are on the last day of the month |
> | [Turnover this year](https://www.boe.es/doue/2023/2772/L00001-00284.pdf) | Out of every 100 people, how many have left since January? | How many people left the company (sick leave does not go here), how many people there are on the last day of the month and the month |
> | [Lost worktime rate](https://www.adeccoinstitute.es/wp-content/uploads/2026/07/xv-informe-absentismo-anual-2026.pdf) | Out of every 100 scheduled hours, how many are lost? | The hours lost to absences (without vacation or holidays), the hours that people had to work, how many people there are on the last day of the month and the month |
> | [New hires](https://www.bls.gov/opub/hom/jlt/concepts.htm) | How many people have joined? | How many people joined and how many people there are on the last day of the month |
> | [Separations](https://www.bls.gov/opub/hom/jlt/concepts.htm) | How many people have left? | How many people left the company (sick leave does not go here) and how many people there are on the last day of the month |
> | [Overtime %](https://www.ine.es/metodologia/t22/t2230187.pdf) | For every 100 scheduled hours, how many extra ones are worked? | The overtime (in hours and not in money), the hours that people had to work, how many people there are on the last day of the month and the month |
> | [Monthly cost per person](https://www.ine.es/metodologia/t22/t2230187.pdf) | How much does each person cost per month? | What the team costs the company, how many people there are on the last day of the month and the month |

> **What is in Safety at work?** Where people get hurt, why, and if it is getting better. Everything goes by the day it happened.
>
> ![The page of the approach Safety at work, with practice data.](../images/approach-safety-en.svg)
>
> | KPI | What it answers | What it needs |
> |---|---|---|
> | [Lost-time case rate](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/37-serie-ntp-numeros-1191-a-1214-ano-2024/ntp-1211-estadisticas-de-accidentabilidad-en-la-empresa-2024) | Are there more or fewer accidents for the hours that we work? | How many accidents had days off, the hours worked and the day it happened |
> | [Severity rate](https://www.mites.gob.es/estadisticas/eat/eat25/FuentesyNotas.pdf) | How many days of work do accidents cost us? | The days off, the hours worked and the day it happened |
> | [Days without accidents](https://www.osha.gov/laws-regs/standardinterpretations/2012-03-12-0) | How long is it since somebody had to stay at home after an accident? | How many accidents had days off, the hours worked and the day it happened |
> | [Near misses this year](https://www.aiche.org/sites/default/files/docs/pages/ccps_process_safety_metrics_-_v4.1.pdf) | Do people report the scares before somebody gets hurt? | How many near misses there were and the day it happened |
> | [Accidents this year](https://www.mites.gob.es/estadisticas/eat/eat25/FuentesyNotas.pdf) | How many accidents kept somebody off work? | How many accidents had days off and the day it happened |
> | [Days off for each case](https://www.mites.gob.es/estadisticas/eat/eat25/FuentesyNotas.pdf) | When somebody gets hurt, how many days away does it mean? | The days off, how many accidents had days off and the day it happened |

> **What is in Students?** How many get from the first day to a pass, where they are lost, and which course needs help. Everything goes by the day of the exam.
>
> ![The page of the approach Students, with practice data.](../images/approach-students-en.svg)
>
> | KPI | What it answers | What it needs |
> |---|---|---|
> | [Success rate](https://www.ciencia.gob.es/dam/jcr:c97a27d7-06aa-4e5b-bde6-1b04ee488a08/Metodologia_IRA.pdf) | Out of every 100 enrollments, how many end in a pass? | How many passed and how many enrolled |
> | [Exam pass rate](https://www.ciencia.gob.es/dam/jcr:c97a27d7-06aa-4e5b-bde6-1b04ee488a08/Metodologia_IRA.pdf) | Out of every 100 who take the exam, how many pass? | How many passed, how many took the exam and how many enrolled |
> | [Completion rate](https://www.ciencia.gob.es/dam/jcr:c97a27d7-06aa-4e5b-bde6-1b04ee488a08/Metodologia_IRA.pdf) | Out of every 100 enrollments, how many reach the final exam? | How many took the exam and how many enrolled |
> | [Attendance rate](https://edsight.ct.gov/relatedreports/ReportNotes_AttendanceDashboard.pdf) | Out of every 100 possible classes, how many are attended? | How many classes were attended, how many classes could be attended and how many enrolled |
> | [Withdrawal rate](https://www.ciencia.gob.es/dam/jcr:c97a27d7-06aa-4e5b-bde6-1b04ee488a08/Metodologia_IRA.pdf) | Out of every 100 enrollments, how many are dropped? | How many withdrew and how many enrolled |
> | [Average grade](https://web-pro3.uhu.es/unidad-calidad/sites/unidad-calidad/files/2024-02/catalogo-indicadores-siiu.pdf) | What is the average grade? | The final grade (out of 10) and how many enrolled |
> | [Enrollments](https://web-pro3.uhu.es/unidad-calidad/sites/unidad-calidad/files/2024-02/catalogo-indicadores-siiu.pdf) | How many enrollments are there? | How many enrolled and how many passed |

> **What is in Operations?** If orders go out when they were promised, why some are late, and where the work gets stuck. Everything goes by the promised day.
>
> ![The page of the approach Operations, with practice data.](../images/approach-operations-en.svg)
>
> | KPI | What it answers | What it needs |
> |---|---|---|
> | [On-time orders](https://scor.ascm.org/performance/reliability/RL.2.2) | Do we deliver when we said we would? | If it was on time and the promised day |
> | [Overdue and still open](https://scor.ascm.org/performance/reliability/RL.3.38) | What is late and still not finished? | The promised day and the day it was delivered |
> | [Average time per order](https://scor.ascm.org/performance/responsiveness/RS.1.1) | How long does an order take from start to finish? | The day it was delivered and the day it came in |
> | [Errors and redone orders](https://asq.org/quality-resources/quality-glossary/f) | How many go wrong or have to be redone? | How many were redone or rejected and how many units |
> | [Minutes per order](https://support.toasttab.com/en/article/Kitchen-Reports-Overview?lang=en_US) | How many minutes does it take to prepare an order? | The minutes that each order takes |
> | [Orders completed](https://support.toasttab.com/en/article/Kitchen-Reports-Overview?lang=en_US) | How many orders did we finish? | The day it was delivered |
> | [Units per hour worked](https://www.bls.gov/news.release/prod2.tn.htm) | How much do we make in each hour of work? | How many units and the hours worked |
> | [Availability](https://www.oee.com/calculating-oee/) | Is the machine running when we need it? | How long it was stopped and the planned time |
> | [Machine effectiveness](https://www.oee.com/calculating-oee/) | How much of the planned time turns into good parts? | How many came out well, the ideal time of each unit and the planned time |

> **What is in Customer support?** Why people contact us, how long they wait, and if we keep up. Everything goes by the day each case came in.
>
> ![The page of the approach Customer support, with practice data.](../images/approach-support-en.svg)
>
> | KPI | What it answers | What it needs |
> |---|---|---|
> | [Open cases](https://support.zendesk.com/hc/en-us/articles/4408827693594-Metrics-and-attributes-for-Zendesk-Support) | How many cases are still not solved today? | The day it was solved |
> | [Solved on time](https://support.freshdesk.com/support/solutions/articles/50000000041-support-metrics-in-freshdesk-analytics) | Do we solve cases within the time that we promised? | If it met the deadline and the day it came in |
> | [Days to solve](https://support.freshdesk.com/support/solutions/articles/50000000019-average-resolution-time-in-analytics-helpdesk-performance-) | How long does it take to solve a case? | The days until it was solved and the day it came in |
> | [Satisfaction](https://support.zendesk.com/hc/en-us/articles/4408827693594-Metrics-and-attributes-for-Zendesk-Support) | Of those who rate us, how many are happy? | The rating (from 1 to 5) and the day it came in |
> | [Hours to reply](https://support.zendesk.com/hc/en-us/articles/4408827693594-Metrics-and-attributes-for-Zendesk-Support) | How long does someone wait until we answer? | The hours until the first reply and the day it came in |
> | [New cases](https://support.freshdesk.com/support/solutions/articles/50000000041-support-metrics-in-freshdesk-analytics) | Are more or fewer people contacting us than before? | The day it came in |
> | [Solved at first contact](https://support.zendesk.com/hc/en-us/articles/4408827693594-Metrics-and-attributes-for-Zendesk-Support) | How many are solved without writing to us again? | If it was solved at first contact and the day it came in |
> | [Reopened cases](https://learn.microsoft.com/en-us/dynamics365/customer-service/use/case-metrics) | How many cases did we close that were not really solved? | How many times it was reopened, the day it was solved and the day it came in |

> **What is in Inventory?** What to order now, what there is too much of, and how much money is in the warehouse. Everything goes by the day when somebody looked at what there was.
>
> ![The page of the approach Inventory, with practice data.](../images/approach-stock-en.svg)
>
> | KPI | What it answers | What it needs |
> |---|---|---|
> | [Below minimum](https://www.eoi.es/sites/default/files/savia/documents/eoi_mbapt_stocks.pdf) | How many products do I need to order now? | How many there are and the minimum (from which you order more) |
> | [Days of supply](https://scor.ascm.org/performance/assets/AM.2.2) | How many days will my stock last? | How many there are, how many went out and the day of the count |
> | [Stockout rate](https://www.ghsupplychain.org/sites/default/files/2019-07/5-Key%20Performance%20Indicators-2018.pdf) | Out of every 100 products, how many are at zero? | How many there are |
> | [Inventory value](https://scor.ascm.org/performance/assets/AM.2.8) | How much money is tied up in inventory? | What all that there is costs |
> | [Inventory turnover](https://openstax.org/books/principles-financial-accounting/pages/10-5-examine-the-efficiency-of-inventory-management-using-financial-ratios) | How many times did the stock turn over? | How many went out, what one of them costs you, what all that there is costs and the day of the count |
> | [Inventory accuracy](https://www.ghsupplychain.org/sites/default/files/2019-07/Measuring%20SC%20Perf.pdf) | Can I trust what the computer says I have? | How many were counted by hand and how many the computer said that there were |
> | [Fill rate](https://scor.ascm.org/performance/reliability/RL.3.46) | Out of every 100 units ordered, how many do I ship? | How many of those you sent and how many they asked you for |
> | [Units on hand](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/analytics-fields) | How many units do I have left? | How many there are |

### 14. The cheat sheet of the report

*Only to read*

| I want… | What I do |
|---|---|
| To see which approaches fit, and the twelve styles | `/fabric-starter:report-style`, and I open `styles.html` |
| To choose what it tells | “The one for in-store sales” |
| A target | “I want to sell 250 a day” |
| To choose how it looks | “Use Forest green”, “in dark”, “in Georgia” |
| The colors of my brand, or the ones of my logo | “With these colors: #1F5FA8 and #E07B26”, “take the colors from my logo, logo.png” |
| The same colors in another report | “Give me the theme in a file” |
| The usual page | “Take the approach off” |

Remember three sentences:

- First the question, and then the chart.
- You set the target.
- Do not trust only your eyes: measure it.

Your report tells what you need now, in your colors. The ones of the next two stages have your colors too, but they keep their own totals. And if somebody asks you something that is not on the page? That is [stage 11](#11-a-model-that-answers-more).

## 11. A model that answers more

Your report says how much you have sold. It does not say if that is a lot. Is it more than last month? How much is it this year? What part of it is coffee? At the end of this stage you have another report, with several pages, that answers it. The usual one stays as it is.

You ask a question → You read the plan → You say yes → You open the new report

**Tried in Fabric almost whole.** I have built the model and its report there, the numbers come out right, and I have clicked the buttons of the report. The questions in DAX (step 7) I have run in Power BI Desktop. What is missing is to see it on a phone. Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you begin,** you need a project built with the guide, at least until its model. Its totals have to have a date, and gold has to be in a lakehouse, which is what the guide proposes. Is that not your case? Claude sees it when it looks, tells you, and creates nothing. Here we go on with the café. Does it say 19,004.1? Perfect. Does it say 18,751.9? That is the total of the first day: it is fine too, and some of your numbers will be different. Is it your data, and not the café? The steps are the same: where it says `coffee_sales`, think of the name of your project.

The command of this stage is new: `/fabric-starter:better-model`. You type `/` in the chat, and it is not there? Your guide is old: [update it](#1-update-the-guide-and-open-a-new-chat). The check there is about another command: this is the one that you have to see.

| What you want | Your steps |
|---|---|
| Only to know how much, as until now | None. Stay with your usual report |
| To compare one month with another, or to see what part each thing is | From 1 to 6 |
| To understand how it works things out, or to take the DP-600 | Also [step 7](#7-see-how-it-works-it-out) |
| Others to see it | Also [step 8](#8-if-others-are-going-to-see-it) |

### 1. Why another model is needed

*Only to read*

Your usual model reads just one table, and that table is already added up: one row for each day, product and category. To say how much, it is the best one: small and fast.

To compare, it takes another shape. The sales go in the center. Around them goes what you look at them by: the products and the days.

![The three tables of the model. At the top, Sales, with one row for each sale: 370. It is joined to two more. Products, with 4 rows, by the product id. And Calendar, with 365 rows, by the date. In each line there is an asterisk on the side of Sales, and a 1 on the other side.](../images/star-en.svg)

Because of that shape, it is called a **star schema**. With two points, it hardly looks like one. With customers, stores and employees, it looks more like it.

The asterisk means “many”, and the 1 means “one”: one product is in many sales, and each sale is of only one product.

Do you keep the history of your products, as in [stage 4](#2-do-you-want-to-remember-how-it-was)? If one changed its category, each sale counts with the one that it had that day. Your plan will say “one row for each version of each product”.

Five words that you are going to see:

- **Fact table.** One row for each thing that happened: a sale, with its day and its totals. *Like the receipts of the till, one after another.*
- **Dimension.** One row for each thing that you look by: a product, with its name and its category. *Like the label of a product: it is written once, and not on every receipt.*
- **Relationship.** The line that joins two tables, by something that is in both. *Like the number of the cloakroom: with it, each coat finds its owner.*
- **Measure.** A total with a name. It is worked out when somebody looks, with what they are looking at. *Like the total key of the till: it adds up what is in front of it.*
- **Calendar.** One row for each day, also the ones when you sold nothing. *Like the one on the wall: the days are there, even if nothing is written on them.*

### 2. Ask the question

*You are in: VS Code · the chat with Claude*

Had you closed the window? [Go back to your folder and your chat](#when-you-come-back-another-day). Then, paste this command.

```
/fabric-starter:better-model
```

> **Claude:** Which project? The name of its folder is enough.
>
> **You:** Coffee sales
>
> **Claude:** This is what your model answers today, and what it would answer with the star. What do you want to know?

| Question | Today | With the star |
|---|---|---|
| How much is Sales, by day, by month, by Product or by Category? | yes | yes |
| How much was it the month before? If the last month is halfway, it counts only the same days | no | yes |
| How much has it gone up or down since the month before, in %? | no | yes |
| How much since January 1? | no | yes |
| How much each day, on average, in the last 7 days? The days without data do not count | no | yes |
| What part of the total is each Product or Category? | no | yes |
| In which position is each Product or Category, from the most to the least? | no | yes |
| How does it compare with the same month of last year? | no | not yet |

**What to check:** what you want to know says “no” in the column **Today**. Does it already say “yes”? Then you do not need another model, and you can leave it here.

### 3. Read the plan, and say yes

*You are in: VS Code · the chat with Claude*

> **You:** I want to know if I sell more than last month, and what part each product is

Claude shows you a plan, and it has not done anything yet. It has the tables of the drawing, what is created and the new totals. It proposes six for Sales, and the same for Units and for Sales lines. Is one enough for you? Say it: “only the previous month”.

| New total | What it answers |
|---|---|
| Sales, previous month | How much was it the month before? If the last month is halfway, it counts only the same days |
| Sales, change | How much has it gone up or down since the month before, in %? |
| Sales, in the year | How much since January 1? |
| Sales, 7-day average | How much each day, on average, in the last 7 days? The days without data do not count |
| Sales, share of the total | What part of the total is each Product or Category? |
| Sales, position | In which position is each Product or Category, from the most to the least? |

> **Claude:** With your yes, three pieces are created in Tests: a notebook that makes the tables, a model and its report. Your usual model, its report and its roles stay as they are. Is this OK?
>
> **You:** Yes

Do you want to think about it? Say no: nothing is created, and everything stays as it is.

It takes a few minutes, and meanwhile it gives you the numbers. They are these:

| What it looks at | What has to come out |
|---|---|
| The rows of each table | 370 sales, 4 products and 365 days |
| The totals, against your clean data | 19,004.1 in Sales, 8,932 in Units and 370 in Sales lines |
| The totals, against your usual model | The same three |

**What to check:** each total matches twice. If one does not match, Claude stops before it makes the report, and tells you which one.

> **Does it say that there are sales that do not find their product?** They are not lost. They go to a row of their own, which is called “(none)”, and the total does not change.

### 4. Open the new report

*You are in: Fabric*

Open the link that Claude gives you, or go to your workspace, **Tests**, and click `coffee_sales_star_report`. This is its first page, with the style Earth of [stage 10](#10-a-report-in-your-style). If you did not choose one, it comes out with the colors of Power BI.

![The first page of the new report, with four numbers. One, a card for each total: Sales, 263.20 in the latest month, and 244.30 one month before. Two, the bars of the products: the croissant is first. Three, the bars of the categories: food is first. Four, the buttons that go to the other pages.](../images/summary-en.svg)

**What to check:** the first card says 263.20. Below it is what there was one month before, 244.30, and how much it went up, 7.7%. And the croissant is the first of the products.

> **Do you only have the first day?** Your latest month is November, and it is whole. The card says 6,847.40, and one month before, 6,384.70.

> **Does the latest month have only one day?** That is right: the café goes until December 1. That is why it is compared with November 1, and not with the whole of November. If not, it would look as if you were selling 96% less.

### 5. Ask it with the mouse

*You are in: Fabric*

This report is not a photo. It answers what you point at and what you click:

1. Put the mouse on the bar of the croissant, without clicking. A small window comes out: how it has gone, month by month.
2. Click the bar of **Food**. The rest changes, and is only about food. Click it again, and everything comes back.
3. At the top right there is a button that says **Choose a bar on the left to see its profile**. Click the bar of the croissant, and the button changes: **See its profile**. Click it: it is the page of the croissant, and of nothing else. To leave it, **Back**.
4. At the top, next to **Summary**, click **Detail**. The numbers are there, one by one. At the top you choose the month and the category.

**What to check:** in **Detail**, the croissant of November says 2,217.60. The total of that table is the usual one, 19,004.10.

> **Does the button not change?** The profiles are for the products, and not for the categories: click a bar of **Sales by product**.

### 6. Check the numbers

*You are in: VS Code · the chat with Claude*

A nice percentage proves nothing. Ask Claude to prove it:

> **You:** Did I really sell more in November?
>
> **Claude:** Yes: 6,836.4 in November, and 6,384.7 in October. That is 7.07% more. I have done the same sums apart, without this model, and they come out the same in every month.

| Year and month | Sales | previous month | change | in the year | 7-day average |
|---|---|---|---|---|---|
| 2026-09 | 5,519.8 | — | — | 5,519.8 | 191.26 |
| 2026-10 | 6,384.7 | 5,519.8 | 15.67% | 11,904.5 | 212.16 |
| 2026-11 | 6,836.4 | 6,384.7 | 7.07% | 18,740.9 | 236.83 |
| 2026-12 | 263.2 | 244.3 | 7.74% | 19,004.1 | 240.67 |

**What to check:** Claude says that everything matches. Some things look strange, and are right:

| What you see | Why it is like that |
|---|---|
| September has no previous month | The café starts in September. Before it there is nothing to compare with |
| December goes up 7.74% with only one day | A day is compared with a day: December 1 with November 1 |
| “In the year” ends at 19,004.1, the total of everything | All your sales are from 2026. In January it starts from zero again |
| If you look at a whole year, the previous month is empty | A year has no previous month |

> **Is it with your data?** Two more things. If your first month began after its first week, the second one is not compared: too many days are missing. And if you sold nothing in the last days of a month, it is compared only up to your last sale.

> **Did you make roles in [stage 6](#6-who-sees-what)?** Claude also asks as if it were each one, and compares it with your usual model. It is a couple of minutes more. If one of them sees something that is not for them, it tells you not to share this report yet.

### 7. See how it works it out

*Only if you like to know how things work, or you are taking the DP-600*

#### 1. Look at the star

*You are in: Fabric*

1. In your workspace, look for `coffee_sales_star_model`. In its three dots, click **Open** and, inside it, **Open semantic model**.
2. There are the three tables and their lines, as in the drawing of step 1. It opens only for looking: you cannot break anything.

Are you taking the exam? Your usual table is *denormalized*: it has everything together, and the name of the product is repeated in many rows. The star takes it apart.

#### 2. Ask it a question yourself

*You are in: Fabric*

1. Go back to your workspace, click the three dots again, and choose **Write DAX queries**. Is it not in the list? Look inside **Open**. Is it grayed out? [Turn it on in your workspace](#9-your-model-with-dax).
2. Delete what is there, paste what is below, and click **Run**.

```dax
EVALUATE
SUMMARIZECOLUMNS(
    'Calendar'[Year and month],
    "This month", [Sales],
    "The one before", [Sales, previous month]
)
ORDER BY 'Calendar'[Year and month]
```

**What to check:** four months come out, with the numbers of step 6.

That language is called **DAX**, and it is the one that Power BI does its sums with. That question is read like this: “for each month, give me the sales and the ones of the previous month”.

#### 3. Read one of the totals

*Only to read*

Each total of the model is a sentence in DAX. This is how “Sales, previous month” is written:

```dax
VAR __first =
    CALCULATE(
        MIN('Calendar'[Date]),
        REMOVEFILTERS(),
        'Calendar'[With data] = 1
    )
VAR __last =
    CALCULATE(
        MAX('Calendar'[Date]),
        REMOVEFILTERS(),
        'Calendar'[With data] = 1
    )
VAR __known =
    FILTER(
        VALUES('Calendar'[Date]),
        NOT ISBLANK('Calendar'[Date])
            && 'Calendar'[Date] <= __last
    )
VAR __before = DATEADD(__known, -1, MONTH)
RETURN
    IF(
        HASONEVALUE('Calendar'[Year and month])
            && __first <= MINX(__before, 'Calendar'[Date]) + 6,
        CALCULATE([Sales], __before)
    )
```

| The piece | What it does |
|---|---|
| `VAR` and `RETURN` | It keeps a result with a name, and at the end it says what it gives back. What is kept is called a variable |
| `MIN` and `MAX`, with `REMOVEFILTERS` | It looks for the first day with sales and the last one, whatever you have chosen |
| `With data` | A hidden column of the calendar: it says 1 on the days with sales. This way, the last day is the same for everybody, also for whoever only sees a part |
| `FILTER` | It takes away the days that have not come yet |
| `DATEADD` | It goes one month back, with the same days |
| `CALCULATE` | It does the sum again, now with those days |
| `HASONEVALUE` | It only answers if one month is chosen. If there are several, it leaves it empty |
| `MINX`, with the `+ 6` | It looks for the first day of the previous month. If your data begins more than six days later, it does not compare |

#### 4. Where it reads the data from

*Only to read*

A model can read in three ways. Your two models, the usual one and this one, use the first way:

| Way | What it does | It is like |
|---|---|---|
| Direct Lake | It reads your tables where they are, without copying them | Cooking with what is in the fridge |
| Import | It makes a copy, and the copy has to be brought up to date | Doing the shopping for the week |
| DirectQuery | It asks the source each time that somebody looks | Going down to the store for each thing |

### 8. If others are going to see it

*Only if you have done stage 6*

It is another model, and the permissions of the usual one do not work for it. Look at three things:

1. **The roles.** They come ready, the same as in the usual one: what somebody does not see there, they do not see here either. Check it first with [step 6](#6-check-the-numbers): Claude asks as if it were each one.
2. **The people.** Those roles come empty. Put each person in theirs: in your workspace, the three dots of `coffee_sales_star_model`, and **Security**.
3. **The card.** It is the same one as in stage 6: do not make another one. From its [five steps](#10-the-five-steps-in-fabric), you do three again. In step 2, open your role `ReportReader` and, in **Data in role**, click **Edit data**: check `gold.fact_sales`, `gold.dim_products` and `gold.dim_calendar` too, and click **Add data**. In step 4, with this model, choose the connection that you already have, `coffee_sales_card`. And in step 5, share this report.

**What to check:** the same as in stage 6. Look at it as if you were another person, before you share it.

> **Do you change a role later on?** After that, come back to this command and say: “remake the star”. Until then, this model goes on with the rule of before, and Claude tells you if you look at it.

### 9. Let whoever looks choose

*Only if you make your own reports*

There are two more things that are not in the plan. They have to be asked for, because each one is one more thing to learn:

| If you want… | Say… | What it is called |
|---|---|---|
| Whoever looks to choose how a chart is split: by product, by category or by month | “Let them choose: product, category or month” | *Field parameter* |
| To see any total as it was the previous month, without making one for each | “Let any total be seen as it was the previous month” | *Calculation group* |

They go in the model, and the report of this stage comes without them. They are for a report of your own, such as the one in [stage 15](#9-let-another-person-make-their-own-report):

1. Click **Edit**. In **Visualizations**, choose **Slicer**.
2. In **Data**, look for **Period**, and drag it in. Whoever looks chooses **Now**, **Previous month** or **Change**, and the totals of the page change.
3. With **See by**, do the same. And drag it to the axis of your chart too.

> **Is something empty?** In **Previous month** the share of the total does not come out, and in **Change**, neither does the position. It is made like that: that number would mislead.

### 10. When something changes

*Only to read*

| What changes | What you do |
|---|---|
| New data arrives, and you have a pipeline | Nothing. From now on, the pipeline makes these tables too, at the end of each load |
| New data arrives, and you have no pipeline | “Load the star again” |
| You add a total, or a column | First, your project, as always. Then, “remake the star” |
| You start keeping the [history](#2-do-you-want-to-remember-how-it-was) of a table, or you stop | “Remake the star”. Until then, its notebook stops, and Claude tells you |
| Somebody changes something of it in Fabric | Claude stops, and asks you. It does not write over it without your yes |
| You already [looked after the tables](#13-look-after-the-tables) of your project | “Look after my tables”, again: now it also counts the ones of the star |
| You have Production, from [stage 9](#9-from-tests-to-production) | The star stays in Tests, for now |
| You are not convinced | For now it stays: Claude can only delete it with the whole project. Nothing that you had before depends on it |

Do you want to compare with the same month of last year? This guide does not work that out yet. And it would take the data of both years.

### 11. The cheat sheet of the model

*Only to read*

| I want to… | What I do |
|---|---|
| Know what my model answers today | `/fabric-starter:better-model` |
| Compare with last month | “Do I sell more than last month?” |
| See what part each thing is | “What part is each product?” |
| Know if the numbers are right | “Check the star” |
| Load new data, if you have no pipeline | “Load the star again” |
| Have it follow a change in my project: a total, a column or a role | “Remake the star” |

Remember two sentences:

- In the center, what happened. Around it, what you look at it by.
- A percentage is worth nothing until you check it apart.

Now you have two reports: the usual one says how much, and the new one says if that is a lot. And if somebody wants it on paper? That is [stage 12](#12-a-report-to-print).

## 12. A report to print

The accountant of the café does not want a link: they want a sheet of paper. At the end of this stage you have it, with your totals, the name of your project at the top and the page number at the bottom. You save it as a PDF, you print it or you send it by email, and it comes out the same each time.

You ask for the sheet → You read the plan → You say yes → You print it

**Not tried in Fabric yet.** It works on my computer, with a program that imitates Fabric, and the file of the sheet follows the rules that Microsoft publishes. What is missing is to create it there, because my account does not have the license that it takes. Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

> **The first thing that I am going to try.** That Fabric lets you create the sheet, and that the sheet can read your model. Microsoft says that it can, and I have not seen it yet. Does it give an error? You have done nothing wrong: [tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you begin,** you need two things. A Power BI license: a paid one, or [its free trial](#2-create-your-workspace), which is not the one of Fabric. And a project built with the guide, at least until its model. Here we go on with the café. Does it say 19,004.1? Perfect. Does it say 18,751.9? That is the total of the first day, and it is fine too. Is it your data, and not the café? The steps are the same: where it says `coffee_sales`, think of the name of your project.

The command of this stage is new: `/fabric-starter:print-report`. You type `/` in the chat, and it is not there? Your guide is old: [update it](#1-update-the-guide-and-open-a-new-chat). The check there is about another command: this is the one that you have to see.

| What you want | Your steps |
|---|---|
| A sheet with everything | From 1 to 6 |
| The one of a month, or of a category | The same ones. You choose it in [step 5](#5-choose-what-comes-out-on-it) |
| To have it arrive by itself, every Monday | Also [step 9](#9-have-it-arrive-by-email). Read its warning first |

### 1. The screen and the sheet

*Only to read*

Your report is made for looking at on a screen. If you print it, a photo comes out: what did not fit is not there. Paper needs another piece.

| | Your report | The sheet |
|---|---|---|
| It is for | Looking at it, clicking on it, asking it more things | Printing it, signing it, sending it, keeping it |
| A long table | It shows what fits, and you move through it | All the rows come out, on as many sheets as it takes |
| Each time | As each person has left it | The same, with the dates that you ask for |

Both read the same model. That is why they say the same numbers. This is the one of the café:

![The sheet of the café, for paper. At the top, the name of the project, what it has and its dates. Below, a table with the sales, the units and the sales lines of each product, in two parts: Drinks, 8,154.90, and Food, 10,849.20. At the end, the total of everything: 19,004.10. At the bottom, the day when it was made and the page number.](../images/paper-en.svg)

Three words that you are going to see:

- **Paginated report.** A report made for paper: its table goes on in the next sheet, with its titles again. *Like an invoice of several pages.*
- **Parameter.** What the sheet asks you before it opens, such as the dates. *Like a waiter: first the question, and then the plate.*
- **Subscription.** An order to have it arrive by email by itself, each day or each week. *Like the newspaper in the mailbox.*

### 2. Ask for your sheet

*You are in: VS Code · the chat with Claude*

Had you closed the window? [Go back to your folder and your chat](#when-you-come-back-another-day). Then, paste this command.

```
/fabric-starter:print-report
```

> **Claude:** Which project is it? The name of its folder is enough.
>
> **You:** Coffee sales

It does not ask you anything else. It looks at what your model has, and it proposes a whole sheet: it is easier to change something that you can see.

### 3. Read the plan, and say yes

*You are in: VS Code · the chat with Claude*

This is the one of the café. Nothing has been made yet:

| | |
|---|---|
| On each sheet | The name of the project, the dates that were chosen, the day when it was made and the page number |
| A part for each | Category, with its total |
| A row for each | Product |
| What is added up | Sales, Units and Sales lines. At the end, the total of everything |
| Before it opens, it asks | From, To and Category. If nobody touches anything, everything comes out |
| The sheet | Letter, the size of the United States, upright |

> **Claude:** With your yes, one piece is made in Tests: `coffee_sales_to_print`. Nothing of what you have changes. Is it right like this?
>
> **You:** Yes
>
> **Claude:** Done. I have added up the sheet, and it says the same as your model: 19,004.1 in Sales, 8,932 in Units and 370 in Sales lines. Here is its link.

You want something else? Do not say yes: tell it, as in [step 8](#8-change-it-as-you-like). Claude shows you the plan again.

> **Does Claude say that it could not take the sheet out to add it up?** Some companies do not allow it. Nothing is wrong: it gives you the totals that have to come out, and you look at them in the next step.

### 4. Open it, and look at the last line

*You are in: Fabric*

Open the link that Claude gives you, or go into your workspace, **Tests**, and click `coffee_sales_to_print`. At the top are the questions, already answered so that everything comes out. Below, your sheet.

**What to check:** the last line says Total, and 19,004.10. It is the number of your report. On paper, money always has two decimals.

> **Does it come out blank?** Click **View report**, at the top. Sometimes it waits for you to click it.

> **Does it have several pages?** At the top there are two arrows to go from one to another. The total of everything is on the last one.

### 5. Choose what comes out on it

*You are in: Fabric*

The accountant wants November, and only the drinks. Those are the questions at the top:

![The questions of the sheet, and its PDF, in four steps. One: Parameters, at the top. Two: from November 1 to November 30, and only Drinks. Three: View report. Four: Export, and PDF. The total at the bottom says 2,895.30.](../images/print-en.svg)

1. If you do not see the questions, click **Parameters**.
2. In **From**, put November 1. In **To**, November 30. In **Category**, leave only Drinks checked.
3. Click **View report**.

**What to check:** now the total is 2,895.30: the coffee, 1,957.50, and the tea, 937.80. At the top it has the dates, and “Category: Drinks”. The sheet always says what it has: like that, nobody takes it for the one of everything.

### 6. Save it as a PDF, and print it

*You are in: Fabric*

1. At the top, click **Export**, and choose **PDF**. It is step 4 of the drawing above.
2. It is downloaded to your computer. Open it, and print it like any other: hold the **Ctrl** key, and press **P**.

Excel and Word are in that same list. With Excel, the accountant can go on adding up.

**What to check:** the PDF says the same as the screen. At the bottom, on the left, is the day when you made it. On the right, the page number.

### 7. Ask for the link, ready to use

*You are in: VS Code · the chat with Claude*

And if you have to choose the same thing each month? Do not choose it: ask Claude for it.

> **You:** Give me the PDF of November, only the drinks
>
> **Claude:** Here is the link. When you open it, the PDF is downloaded, with November and only the drinks. It gives permission to nobody: whoever opens it has to be able to see the sheet.

Keep it, and open it whenever you want: it has what you chose inside, and the data of that day.

> **Be careful with names.** What you choose can be read in the link. If it is the name of a person, whoever has the link sees it. Claude warns you.

### 8. Change it as you like

*You are in: VS Code · the chat with Claude*

Say it in your own words:

| If you want… | Say… |
|---|---|
| A month in each row | “A row for each month” |
| Only one table, without parts | “Do not separate it by category” |
| Room for more totals | “Put it on its side” |
| Only one total | “Only the sales” |
| To be asked something else | “Ask about the product too” |
| The paper of Europe | “In A4” |

Claude shows you the plan, and waits for your yes. It is the same piece, with the same link. Your usual report does not change.

Have you put a style on your report, in [stage 10](#10-a-report-in-your-style)? The sheet has the same colors, on white. Like that, it does not spend ink on the background.

### 9. Have it arrive by email

*You are in: Fabric*

You do this one yourself, because Fabric does not let Claude do it. To send it to other people you need a paid license, such as Power BI Pro. First, a warning:

> **Look at who makes it.** The email has what **the person who creates the subscription** can see, and not what each person may see. If you shared your report in [stage 6](#6-who-sees-what), and you see everything, the kitchen gets everything too. In that case, do not do it like this.

1. Open the sheet and, at the top, click **Subscribe**.
2. Click **Create a subscription**, and give it a name.
3. Write who gets it. Choose **PDF**.
4. In **Repeat**, choose how often, and the time.
5. Click **Save**. To try it, **Run now**.

**What to check:** the email arrives with the PDF, and its total is the one of the sheet.

> **Do you want it to send always the month before?** This sheet cannot do it yet: in a subscription, the dates that you choose stay fixed. If you choose none, it sends everything.

### 10. When something changes

*Only to read*

| What changes | What you do |
|---|---|
| New data arrives | Nothing. The sheet asks for it each time that it is opened |
| You add a total, or a column | First, your project, as always. Then, Claude tells you that the sheet is from before, and writes it again with your yes |
| Somebody changes it in Fabric | Claude stops, and asks you. It does not write over it without your yes |
| You have Production, from [stage 9](#9-from-tests-to-production) | The sheet stays in Tests: the guide cannot take it there yet |
| You are not convinced | For now it stays: Claude can only delete it with the whole project. If you do not open it, it does nothing |

Do you want another design, with your logo or with another shape? It is made with **Power BI Report Builder**, a free program of Microsoft for Windows. The guide does not use it.

### 11. The cheat sheet of the sheet

*Only to read*

| I want… | What I do |
|---|---|
| A sheet with my totals | `/fabric-starter:print-report` |
| The one of a month | “Give me the PDF of November” |
| The one of a category | “Only the drinks” |
| To change it | “Put it on its side”, “a row for each month” |
| To know if it adds up right | “Does the sheet say the same as my model?” |
| To have it arrive by itself | In Fabric, **Subscribe** |

Remember two sentences:

- The screen is for asking, and the sheet, for keeping the answer.
- The email has what the person who sends it can see.

Now you have your sheet. Are there a lot of you, and do people come and go? [Stage 13](#13-one-rule-for-everybody) swaps the roles for a list. Are there only a few of you? Skip it, and go to [stage 14](#14-ask-your-data-yourself).

## 13. One rule for everybody

In [stage 6](#6-who-sees-what) you made three roles: the kitchen, the counter and the accountant. With three, it is fine. With fifty stores, and people who come and go each week, nobody can look after that. At the end of this stage there is only one role, and a list in a file of yours that says what each person sees. Somebody changes, and you only change the list.

You write the list → You read the plan → You say yes → You change the list when you want

**Tried in Fabric, but not with another person.** I have put a list of four there, and I have asked the model with my account: exactly its part comes out. What is missing is for someone to open it with theirs. This is no place for trust: if you use it, do not skip [step 7](#7-check-it-before-you-share-it). Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you begin,** you need a project built with the guide, at least until its model. Here we go on with the café. Did you make the roles of stage 6? Do not take them out yourself: they leave when the list arrives. It is one thing or the other. Is it your data, and not the café? The steps are the same: where it says `coffee_sales`, think of the name of your project.

**Look at two things first.** Do you have Production, from [stage 9](#9-from-tests-to-production)? With the list, Claude takes no change there: the list does not travel yet. Do you have the second model, the one of [stage 11](#11-a-model-that-answers-more), or do you want it? It does not know the list either. If you need either of them, stay with the roles.

The command is the one of stage 6: `/fabric-starter:data-rules`. What is new is what you ask for. Has it been a while since you updated the guide? [Update it](#1-update-the-guide-and-open-a-new-chat) first: with an old one, the command is there too, and it does not know how to make the list.

A reminder from stage 6. **The card** is the account of your workspace: the model reads the data with it for everybody else. **A key of the workspace** is the Admin, Member or Contributor one: no role filters whoever has one.

| What you want | Your steps |
|---|---|
| There are only a few of you, and people hardly ever change | None. Stay with the roles of stage 6 |
| There are a lot of you, or people change often | From 1 to 7 |
| You have the list already, and somebody comes in or leaves | [Step 6](#6-somebody-comes-in-and-another-person-leaves) |
| To know if your report is really closed, with a list or without it | [Step 8](#8-ask-if-it-is-really-closed) |
| Nobody to take the data to Excel | [Step 9](#9-decide-if-the-data-can-be-taken-away) |

### 1. A role for each group, or a list

*Only to read*

A role of stage 6 has its filter inside: “Kitchen, only the food”. For each new group, another role.

With a list, the role is always the same one. Its rule does not say “food” or “drinks”. It says: “see who has come in, and look for them in the list”.

| | A role for each group | A list |
|---|---|---|
| It is good for | A few groups, which do not change | Many people, or changes each week |
| Somebody new comes in | You put them in their role, in Fabric | You put them in the list, and in the group with everybody |
| A new group | Another role, and the model is uploaded again | One more row. The model is not touched |
| What has to be looked after | That nobody is in two roles | The list: whoever changes it, changes what is seen |

- **Dynamic rule.** The same rule for everybody, which looks in a list for what each person can see. In the exam it is called *dynamic row-level security*. *Like the person at the door with the guest list: there is one door, and they look for your name.*
- **List of people.** A file of yours with two columns: the account of each person, and what they see. *Like that guest list: whoever is not on it does not come in.*

### 2. Write the list

*You are in: Excel*

One row for each person and each thing that they see. The first row is for the titles, and you choose them:

| Account | What they see |
|---|---|
| *the account of Ana* | Food |
| *the account of Luis* | Food |
| *the account of Marta* | Drinks |
| *the account of Pablo* | Food |
| *the account of Pablo* | Drinks |
| *the account of Carla* | * |

1. **Account** is the email that the person signs in to Microsoft with: all of it, with its @. Sometimes it is not the one they write from: ask them.
2. **What they see** is written as in your data. Capital letters do not matter.
3. Do they see two things? Two rows, as Pablo has. Do they see everything? An asterisk, as Carla has.
4. Save it on your computer, outside the folder of the project: it has emails. An Excel or a CSV is fine.

**What to check:** there are no more columns than those two. Whoever is not in the list is not going to see anything.

> **Is Claude going to read it?** No. The program of the guide reads it, and it only tells Claude how many people there are, and how many see each thing. The emails are not in the chat, or in your project, or in your versions of [stage 8](#8-your-versions-with-git).

### 3. Ask Claude for it

*You are in: VS Code · the chat with Claude*

Had you closed the window? [Go back to your folder and your chat](#when-you-come-back-another-day). Then, paste this command, the one of stage 6.

```
/fabric-starter:data-rules
```

> **Claude:** Which project? The name of its folder is enough.
>
> **You:** Coffee sales. There are a lot of us: I want a list of people, and not a role for each group
>
> **Claude:** Which column is it shared out by? It can be Product or Category.
>
> **You:** By category
>
> **Claude:** Where is your list?
>
> **You:** C:\Lists\people.xlsx

### 4. Read the plan, and say yes

*You are in: VS Code · the chat with Claude*

Claude shows you who is going to see what, without a single name. It has not done anything yet:

| What they see | People | Sales |
|---|---|---|
| Category = Drinks | 2 | 8,154.9 |
| Category = Food | 3 | 10,849.2 |
| Everything | 1 | 19,004.1 |
| Whoever is not in the list | — | Nothing |

Five people, and the table adds up to six: Pablo is there twice, because he sees two things.

Below it there are some lines. Look at these four:

| The line | What it means |
|---|---|
| “Kitchen, Counter and Accountant go away” | The roles of stage 6 leave. Whoever was in them sees nothing until you put them in the new one |
| “The list is saved in a table” | It stays in your lakehouse, and hidden in the report. Whoever has a key of the workspace can read it, and change it |
| “This is in the list, and not in the data” | It only comes out if something is written wrong, such as “Foods”. Correct it in your file, and ask again |
| “This goes in two rounds” | It is only there if you have already shared your report. First, the list; then, a step of yours in Fabric; and then, the model |

Do you want to think about it? Say no: nothing is created, and everything stays as it is.

> **You:** Yes
>
> **Claude:** I have saved the list: 5 people. Your model has not changed, and people see the same as before. One thing is left for you, in Fabric: let the card read the list. It is the first thing in step 5. Tell me when it is done
>
> **You:** It is done
>
> **Claude:** Done. Your model has only one role, “Their own data”. I have asked it as somebody of that role who is not in the list: they see 0. Now it is your turn, with the second thing in step 5

Have you not shared your report yet? Then it does not stop: it does everything in one go.

**What to check:** the number of people is yours. And the total of the model is still 19,004.1: the list does not change the data.

### 5. Your two things in Fabric

*You are in: Fabric*

The list already says what each person sees. What is missing is for Fabric to let them through. Did you share the report in stage 6? Only two of its [five steps](#10-the-five-steps-in-fabric) change:

1. **The card has to read the list too.** In your lakehouse, `coffee_sales_data`, open **Manage OneLake security**, and click the role that you made for it, `ReportReader`. In **Data in role**, click **Edit data**. Open `gold`, check `sales_summary_access` too, and click **Add data**.
2. **Everybody in the same role.** In the three dots of `coffee_sales_model`, open **Security**. Choose **Their own data**, and type the group of everybody, or their emails. Click **Add**, and then, **Save**: without that, it does not stay.

Have you not shared it yet? Do the five of them. Ask Claude for them: “give me the steps to share it”.

**What to check:** the report opens, and you see 19,004.1. If all the charts give an error, the first of these two is missing.

### 6. Somebody comes in, and another person leaves

*You are in: VS Code · the chat with Claude*

This is what you gain. Luis leaves, and Nora comes in, at the counter. Change the rows in your file, save it, and say so:

> **You:** I have changed the list
>
> **Claude:** Since the last time, people who come in: 1. Who are not in it any more: 1. Who see another thing: 0. Is this OK?
>
> **You:** Yes

It takes a minute or two. The model is not touched, and nobody loses their place. Luis loses his access as soon as it ends: whoever is not in the list sees nothing.

And in Fabric, or in your group, take Luis out and put Nora in. It takes both things:

| | In the role | Not in the role |
|---|---|---|
| **In the list** | They see what is theirs | They see nothing |
| **Not in the list** | They see nothing | They see nothing |

Did you share the report with the group? Then Nora can open it already. With separate emails? Share it with her too.

**What to check:** the three numbers that Claude says are yours. Do more people come in than the ones you put? Do not say yes, and look at the file.

### 7. Check it before you share it

*You are in: VS Code · the chat with Claude*

> **You:** Does the list work?
>
> **Claude:** I have asked the model as if I were each person of the list: 5 of 5 see what it says. Your account is not in it, and with that role it sees 0: that is right.

Sometimes Fabric does not let anybody ask in the name of another person. Then Claude tells you, and it has only tested the rule.

**What to check:** the usual thing is missing. Ask one person of each kind to open the report with their own account, and to tell you which total they see: 10,849.2 for the food, and 8,154.9 for the drinks. Until then, it is not proven.

> **Does somebody see more than the list says?** Almost always, they have a key of the workspace: Admin, Member or Contributor. No role filters whoever has one.

> **Does somebody from another company see nothing?** Fabric can call them by their email, or by a long form: `ana_other.com#EXT#@yourcompany.onmicrosoft.com`. Add to the list another row like theirs, with that form. And in the role, put them with their email, and not inside a group. [Microsoft explains it here](https://learn.microsoft.com/en-us/fabric/security/service-admin-row-level-security#considerations-for-external-b2b-guest-users).

### 8. Ask if it is really closed

*You are in: VS Code · the chat with Claude*

This works with the roles of stage 6 too. A report can have good roles, and an open door beside them:

> **You:** Is it really closed?

Claude answers with eleven questions. It looks at the first six in Fabric, and says **Yes** or **No**. The other five cannot be seen from outside, and it tells you where they are:

| The question | Who looks |
|---|---|
| Are you the only one with a key to the workspace? | Claude |
| Is it true that nobody comes in as a Viewer? | Claude |
| Does the model read with an account of its own? | Claude |
| Are there roles? | Claude |
| Is taking the data to Excel turned off? | Claude |
| Is this the only report on that model? | Claude |
| Is each person in a role, and in only one? | You, in Fabric |
| Is it true that nobody can do more than look? | You, in Fabric |
| Is it true that no email goes out with everything? | You, in Fabric |
| Is it true that it is not on the Internet? | You, in Fabric |
| Is it true that no name is left in a filter? | You, in Fabric |

The model's “account of its own” is the card. And if you have the second model, or the sheet to print, below that it tells you what happens with them.

**What to check:** begin with each **No**. An “I do not know” is not a yes: look at it.

### 9. Decide if the data can be taken away

*You are in: VS Code · the chat with Claude*

In the three dots of a chart there is an **Export data**: what is seen ends up in an Excel. If nobody chooses, the rows below it too. You decide:

| If you want… | Say… |
|---|---|
| Nobody to take anything | “Do not let them export” |
| Them to take only what is seen in each chart | “Let them export only what they see” |
| Them to take the rows below it too | “Let them export everything” |

**What to check:** with “do not let them export”, that option does not take anything out any more. It is not a lock: whoever sees a number can copy it, or take a photo of it. What each person sees is closed by the roles.

### 10. Go back to the roles

*Only if the list does not convince you*

*You are in: VS Code · the chat with Claude*

> **You:** I want to go back to the roles of before: the kitchen, the counter and the accountant

Claude shows you the plan, and with your yes the three of them come back. The table with the list is deleted, because it keeps emails. Then, put each person in their role, as in [stage 6](#3-put-each-person-in-their-role).

### 11. What the list does not do yet

*Only to read*

| This | What happens |
|---|---|
| Take it to Production, [stage 9](#9-from-tests-to-production) | It does not travel yet. Claude stops, and tells you. With the roles of stage 6, it does |
| Share out by two columns at once | No: the list looks at only one |
| Close a column to somebody | Not with the list. That is done with roles, in [stage 6](#12-close-off-a-column) |
| The second model, the one of [stage 11](#11-a-model-that-answers-more) | It does not use it. If you already have it, it stays with the roles of before: stop sharing it. Claude tells you. If you do not have it, Claude does not build it while there is a list |
| Read the list from a website, or from SharePoint | No: it has to be on your computer |

The sheet of [stage 12](#12-a-report-to-print) does follow it: it reads your usual model.

### 12. The cheat sheet of the list

*Only to read*

| I want to… | What I do |
|---|---|
| Go from the roles to a list | `/fabric-starter:data-rules`, and “I want a list of people” |
| Give or take access | I change the file, and “I have changed the list”. And the group, in Fabric |
| Know if it works | “Does the list work?” |
| Know if there is another door open | “Is it really closed?” |
| Not let them take the data | “Do not let them export” |

Remember two sentences:

- The roles do not change. The list changes.
- Whoever is not in the list sees nothing. Whoever has a key of the workspace sees everything.

Now you give and take access from a list. And if somebody asks you something that the report does not say? That is [stage 14](#14-ask-your-data-yourself).

## 14. Ask your data yourself

Until now, Claude did the sums, and you looked at the report. But one day somebody asks you something that the report does not say. At the end of this stage you know how to ask your data yourself, in the three languages of Fabric. Nearly always with the same question: “how much have I sold of each category?”.

You open a blank sheet → You write the question → You run it → You save it with a name

**Tried in Fabric almost whole.** I have done steps 2 to 7 there, with a lakehouse. The questions in DAX (step 9) I have run in Power BI Desktop, and I have not clicked the buttons of that step. The one in KQL (step 8) has not been tried: there I have worked out the numbers separately. Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you begin,** you need the café's sales in Fabric, from [stage 2](#2-your-first-project). Open your report, and look at the total. Does it say 19,004.1? Perfect. Does it say 18,751.9? That is the total of the first day: it is fine too, and some numbers will be different for you. Is it another project? Change the names of the tables and of the columns for yours.

This time there is no new command. You are the one who writes, in Fabric.

| What you want | Your steps |
|---|---|
| Know which language each place uses | [1](#1-which-language-for-each-place) |
| Ask your tables | From 2 to 5 |
| Ask without writing | [2](#2-open-a-sql-sheet) and [6](#6-the-same-by-dragging) |
| Save a question, so that you do not write it again | [7](#7-save-it-with-a-name) |
| Ask what arrives live | [8](#8-what-arrives-live-with-kql), if you did stage 5 with an Eventhouse |
| Ask your model | [9](#9-your-model-with-dax) |
| Have Claude write it | [10](#10-have-claude-write-it) |

### 1. Which language for each place

*Only to read*

To ask your data something is to write a **query**, and to run it. The ones in this stage only look: you can make a mistake, and your data stays the same.

- **Query.** A written question. The answer is a table. *Like what you ask the waiter for: they go to the kitchen, and bring it to you.*
- **SQL.** The language for asking tables. *Like the one of a library: it works in nearly all of them.*
- **KQL.** The language of the Eventhouses, where what arrives live goes. *Like looking at the score while the match is on.*
- **DAX.** The language of the models. *Like the till of the café: the total is already made, and you only ask for it.*

The same has to come out in the three: 10,849.20 for food and 8,154.90 for drinks. In total, 19,004.10.

> **Do you have to know the three?** No. Begin with SQL: it is the one that you will find most, outside Fabric too.

### 2. Open a SQL sheet

*You are in: Fabric*

Of the four doors of [stage 6](#6-who-sees-what), two belong to your lakehouse. Today you use the SQL one: it is called the **SQL analytics endpoint**, and Fabric makes it by itself. Through it, your tables can only be read: you cannot change any row.

1. In your workspace, **Tests**, open your lakehouse: click its name, `coffee_sales_data`.
2. At the top, on the right, open the menu **Analyze data with**.
3. Choose **SQL analytics endpoint**.
4. At the top, click **New SQL query**. Does a menu come out? Click **New SQL query** again there.

**What to check:** a blank sheet opens. On the left is the **Explorer**. Open **Schemas**, `gold` and **Tables**: `sales_summary` is there.

> **Do you not see that menu?** Go back to your workspace. There is another item with the same name as your lakehouse, and its type is SQL analytics endpoint. It is the same door.

> **Is your result in a warehouse, or in a SQL database?** Open it by its name, and go on from point 4. For [step 5](#5-join-two-tables), open your lakehouse: silver is there. And a SQL database has no visual editor: skip [step 6](#6-the-same-by-dragging).

### 3. Your first question, line by line

*You are in: Fabric*

1. Copy this query, and paste it in the sheet.
2. Click **Run**.

```sql
SELECT category, ROUND(SUM(total_sales), 2) AS sales
FROM gold.sales_summary
GROUP BY category
ORDER BY sales DESC;
```

**What to check:** at the bottom, in **Results**, two rows come out:

| category | sales |
|---|---|
| Food | 10849.2 |
| Drinks | 8154.9 |

They are the numbers from before, written the way SQL does it: with a point, and without separating the thousands. They add up to 19,004.10, the total of your report.

This is what each line asks for:

| Line | What it asks for |
|---|---|
| `SELECT` | The columns that you want to see. Here, the category and a sum |
| `SUM(total_sales)` | The sum of that column. `ROUND(…, 2)` leaves it with two decimals, and `AS sales` gives it a name |
| `FROM` | From which table: its layer, `gold`, a dot, and its name |
| `GROUP BY` | A row for each category, with what is in it already added up. Like a pivot table in Excel |
| `ORDER BY … DESC` | The order: from most to least |

There is a rule that many people forget: a column that you do not add up goes in `GROUP BY` too. Do you add `product` in the first line? Add it in that one too.

> **Does an error come out?** It is in **Messages**. `Invalid column name` means that no column has that name. Look at it letter by letter: with no accents, with no spaces, and in lower case.

> **Does the old total come out?** If you have just loaded data, the SQL door can take a little to find out. Wait a minute, and run it again.

### 4. Only November, and only food

*You are in: Fabric*

To keep some rows there is `WHERE`. It goes before `GROUP BY`, because first the rows are chosen, and then they are added up. Delete the query from before, paste this one, and click **Run**:

```sql
SELECT product, ROUND(SUM(total_sales), 2) AS sales
FROM gold.sales_summary
WHERE month = '2026-11' AND category = 'Food'
GROUP BY product
ORDER BY sales DESC;
```

**What to check:** the two food products come out. They add up to 3,941.10:

| product | sales |
|---|---|
| Croissant | 2217.6 |
| Sandwich | 1723.5 |

Change the line of `WHERE`, and you change the question:

| You want… | Write… |
|---|---|
| October and November | `WHERE month IN ('2026-10', '2026-11')` |
| From one day to another | `WHERE date BETWEEN '2026-11-01' AND '2026-11-15'` |
| What begins with C | `WHERE product LIKE 'C%'` |
| Only what adds up to more than 2,000 | Another line, under `GROUP BY`: `HAVING SUM(total_sales) > 2000` |

`WHERE` looks at each row. `HAVING` looks at the sum, when it is already made.

> **Do no rows come out?** Look at the text that you want to find: `'food'` is not the same as `'Food'`. And it goes between single quotes, not double ones.

### 5. Join two tables

*You are in: Fabric*

The sales one by one are in silver, and each one only has the number of its product. The category is in another table, the one of the products. The two are joined by what they share, `product_id`:

```sql
SELECT p.category, ROUND(SUM(s.units * s.price), 2) AS sales
FROM silver.sales AS s
JOIN silver.products AS p ON p.product_id = s.product_id
GROUP BY p.category
ORDER BY sales DESC;
```

**What to check:** 10849.2 and 8154.9, as in step 3. The same comes out in two ways: that is how you know that gold adds up right.

- `AS s` and `AS p` are nicknames, so that you do not write the whole name of the table each time.
- `JOIN … ON` looks for the product of each sale. Like VLOOKUP in Excel.
- With `JOIN`, a sale that does not find its product does not come out. With `LEFT JOIN`, it does, and its category is empty.

> **Do you keep the history of your products?** It is chosen in [stage 4](#2-do-you-want-to-remember-how-it-was). Then a product can have several rows, and its sales would be counted several times. Add `AND p._current = 1` at the end of the line of `JOIN`: it only looks at the current row. Did one of them change its category? Then the two numbers are not the same: gold counts each sale with the one that it had that day.

### 6. The same, by dragging

*You are in: Fabric*

In the **visual editor** you do not write: you drag the table, and click buttons. It is like Power Query. Underneath, Fabric writes the SQL.

1. At the top, beside **New SQL query**, click the arrow, and choose **New visual query**.
2. In the **Explorer**, find `sales_summary`, the one in gold, and drag it to the middle.
3. In the box of the table, click **+**. A long list comes out, with a search box at the top.
4. Write `group` in the search box, and choose **Group by**.
5. Choose the column `category`.
6. In **New column name**, write `sales`.
7. In **Operation**, choose **Sum**.
8. In **Column**, choose `total_sales`.
9. Click **OK**.

**What to check:** the usual two rows come out underneath, 10849.2 and 8154.9. Do they have many more decimals? It is the same number: nobody has rounded it here.

> **It cannot be dragged?** Right-click the table, and choose **Insert into canvas**.

> **Only November?** Filter it before you group. In the table underneath, click the arrow in the heading `month`, and leave only `2026-11` ticked.

### 7. Save it with a name

*Only if you are going to ask the same question more times*

Your sheets are saved by themselves, in **My queries**. Saving one with a name is another thing: it stays beside your tables, and you can ask it. There are three ways:

- **View.** A query with a name, which you use as a table. It keeps no copy: each time you look at it, it asks again. *Like a TV channel: what is on now comes out.*
- **Function.** A query with a gap, which you fill in when you ask. *Like a formula in Excel: you give it a value, and it answers.*
- **Stored procedure.** A task with a name: several orders, one after another. In SQL, just `PROCEDURE`. *Like a recipe: you say its name, and all the steps are done.*

In a lakehouse and in a warehouse they are saved the same way. One thing changes: in the lakehouse, a procedure can only ask.

Each block of this step goes alone. Delete what is in the sheet, paste it, and click **Run**.

#### 1. A view

*You are in: Fabric*

```sql
CREATE OR ALTER VIEW dbo.v_by_category AS
SELECT category, ROUND(SUM(total_sales), 2) AS sales
FROM gold.sales_summary
GROUP BY category;
```

It is the query of step 3, with a name in front. `dbo` is a drawer that Fabric brings: what is yours goes there, and does not mix with what the guide made. The order is not kept in the view: you ask for it when you look.

Now, ask it as if it were a table. The `*` means “all its columns”:

```sql
SELECT * FROM dbo.v_by_category
ORDER BY sales DESC;
```

**What to check:** again, 10849.2 and 8154.9. And on the left, inside `dbo`, your view is in **Views**.

#### 2. A function, with a gap

*You are in: Fabric*

```sql
CREATE OR ALTER FUNCTION dbo.f_by_month (@category varchar(50))
RETURNS TABLE
AS
RETURN
    SELECT month, ROUND(SUM(total_sales), 2) AS sales
    FROM gold.sales_summary
    WHERE category = @category
    GROUP BY month;
```

The gap is `@category`. What comes after it, `varchar(50)`, says what fits in it: a text of up to 50 letters. Fill it in when you ask:

```sql
SELECT * FROM dbo.f_by_month('Food')
ORDER BY month;
```

**What to check:** four rows come out, one for each month. The one of November, 3941.1, as in step 4.

#### 3. A procedure

*You are in: Fabric*

```sql
CREATE OR ALTER PROCEDURE dbo.p_month_summary @month varchar(7)
AS
SELECT category, ROUND(SUM(total_sales), 2) AS sales
FROM gold.sales_summary
WHERE month = @month
GROUP BY category
ORDER BY sales DESC;
```

It has a gap too, `@month`. Here the recipe has only one step, and it could have more. To run it you do not ask: you give the order, with `EXEC`.

```sql
EXEC dbo.p_month_summary @month = '2026-11';
```

**What to check:** 3941.1 for food and 2895.3 for drinks.

> **Do you want to delete one?** With the view, `DROP VIEW dbo.v_by_category;`. With the other two, `DROP FUNCTION` and `DROP PROCEDURE`, and their name. Your tables are not touched.

**Be careful:** you have made this by hand, and the guide does not know about it. Your report does not use it. And if you take your project to Production, it does not travel: there it has to be run again.

### 8. What arrives live, with KQL

*Only with Eventhouse*

Did you not do [stage 5](#5-live-data) with an Eventhouse? Go to [9](#9-your-model-with-dax).

You read KQL from top to bottom. The first line says the table. Each of the others takes what comes out of the one above, and does something to it. The bar `|` means “and then”.

#### 1. Bring your gold table closer

*You are in: Fabric*

In the Eventhouse are the live sales, and not the usual ones. To see them from there you make a **shortcut**: it leads to the table of your lakehouse, and does not copy it. Like the icons on your desktop.

1. In your workspace, open the KQL database, `coffee_sales_4_kql`.
2. Click **+**, and choose **New**.
3. Choose **OneLake shortcut**.
4. Choose **Microsoft OneLake**.
5. Choose your lakehouse, `coffee_sales_data`, and click **Next**.
6. Open **Tables**, open `gold`, and tick `sales_summary`.
7. Click **Next**, and then, **Create**.

**What to check:** in the **Explorer**, inside **Shortcuts**, is `sales_summary`.

> **Are there two items with that name?** One is the Eventhouse. The other is the database that it has inside: open that one.

> **Does it ask you for the connection method?** Leave the one that is already set, **Pass-through**: each person looks with their own account.

#### 2. The same question, in KQL

*You are in: Fabric*

1. On the right of the database, click **Explore your data**. A window with examples opens.
2. Delete what is there, paste this, and click **Run**.

```kql
external_table('sales_summary')
| summarize sales = round(sum(total_sales), 2) by category
| order by sales desc
```

**What to check:** 10849.2 for food and 8154.9 for drinks. The same as in SQL.

`external_table` means that the table is not here, but in your lakehouse. `summarize … by` adds up and groups. Only November, and only food? Put this line under the first one: `| where month == '2026-11' and category == 'Food'`. There, the equals sign is written twice. One row comes out, 3941.1, what it added up to in step 4.

#### 3. The live sales

*You are in: Fabric*

These ones do live here, and their table goes without `external_table`. Which are the three biggest?

```kql
silver_live_sales
| project sale_id, moment, amount = units * price
| top 3 by amount
```

`project` chooses the columns, and `amount` is a new one, which you work out right there. `top` keeps the first ones, from most to least.

**What to check:** if you sent all the ones of stage 5, they are 1012, with 15; 1010, with 9, and 1007, with 8.8.

### 9. Your model, with DAX

*You are in: Fabric*

Your report does not ask the tables: it asks the model. There the total is already made, and it has a name, `[Sales]`. That is why you do not write any sum here.

1. In your workspace, find the model, `coffee_sales_model`. The model, not the report.
2. Click its three dots, and choose **Write DAX queries**. Is it not in the list? Look inside **Open**.
3. Delete what is there, paste this, and click **Run**.

```dax
EVALUATE
SUMMARIZECOLUMNS(
    'sales_summary'[Category],
    "Total", [Sales]
)
ORDER BY [Total] DESC
```

**What to check:** 10,849.20 for food and 8,154.90 for drinks. The same as with SQL, and without writing the sum. The decimals can come out in another way.

> **Is Write DAX queries grayed out?** It is a setting of your workspace. Click **Workspace settings**, open **Power BI** and **General**, and check *Users can edit data models in the Power BI service*. Then, reload the page.

`EVALUATE` means “show me this table”. `SUMMARIZECOLUMNS` makes a row for each category. And `"Total", [Sales]` puts the total of your model beside it, with the name that you give it.

For November and food, the same table goes inside `CALCULATETABLE`, and the conditions, after it:

```dax
EVALUATE
CALCULATETABLE(
    SUMMARIZECOLUMNS(
        'sales_summary'[Product],
        "Total", [Sales]
    ),
    'sales_summary'[Category] = "Food",
    'sales_summary'[Month] = "2026-11"
)
ORDER BY [Total] DESC
```

**What to check:** 2,217.60 for the croissant and 1,723.50 for the sandwich. In DAX, texts go between double quotes. In SQL, between single ones.

> **Does another number come out than in SQL?** Maybe the model still has the data from before. In its three dots, click **Refresh now**, and ask again.

### 10. Have Claude write it

*You are in: VS Code · the chat with Claude*

There is no need to know all this by heart. Claude knows the three languages, and the names of your tables are in the folder of your project. Your part is to understand each line before you run it.

Had you closed the window? [Go back to your folder and your chat](#when-you-come-back-another-day). Then, ask in your own words:

> **You:** With the gold table of my project, write me in SQL how much I have sold each month of each category. Do not run it yourself. Explain each line to me, and I will paste it in Fabric
>
> **Claude:** Here it is. `SELECT` asks for the month, the category and the sum. `FROM` says the table. `GROUP BY` makes a row for each month and category. And `ORDER BY` puts them by month

Before you paste it in Fabric, look at three things:

1. That it begins with `SELECT`. Do you see a `DELETE`, an `UPDATE`, an `INSERT` or a `DROP`? Those orders change or delete. Do not run it, and ask what it is there for.
2. That the table and the columns are yours.
3. That you know what each line does. Is there one that you do not? Ask about it: “what does `GROUP BY` do here?”.

*You are in: Fabric*

Is everything all right? Paste it in a SQL sheet, and click **Run**.

**What to check:** eight rows come out, two for each month. Look for one that you know already: the food of November, 3941.1, as in step 4. If a number that you know comes out well, you can trust the others more.

> **Does it give an error?** Copy what **Messages** says, and paste it in the chat. The error, and not the rows: the chat is no place for data about people. Tell it too that it is T-SQL: that is the name of the SQL of these sheets.

> **Do you want it in another language?** “Put it in DAX, for my model”. And compare the two: they have to give the same.

### 11. The cheat sheet of the questions

*Only to read*

The same question, in the three languages:

| What you do | SQL | KQL | DAX |
|---|---|---|---|
| Say the table | `FROM` | The first line | In front of each column |
| Keep some rows | `WHERE` | `where` | `CALCULATETABLE` |
| Group and add up | `GROUP BY` and `SUM` | `summarize … by` | `SUMMARIZECOLUMNS` |
| Choose the columns | `SELECT` | `project` | The ones that you write inside |
| Put in order | `ORDER BY` | `order by` | `ORDER BY` |
| Look for a text | `= 'Food'` | `== 'Food'` | `= "Food"` |

Remember two sentences:

- Each place has its language: SQL for the tables, KQL for what arrives live, and DAX for the model.
- The same question has to give the same number. If it does not, stop and look for the reason.

Now you know how to ask your data, and how to check a number in another way. And how does everything get to the others, with only one link? That is [stage 15](#15-share-your-report).

## 15. Share your report

In [stage 6](#6-who-sees-what) you shared your report with a link. With only one, that is fine. But now you have a sheet to print too, and maybe another report: three links, and nobody knows which one was which. At the end of this stage there is an app: only one place, with only one link, where each group finds what is theirs. And you know what to do when somebody asks you for an email each Monday, or wants to make their own report with your data.

You build the app → You make an audience for each group → You give them access → You keep it up to date

**Not tried in Fabric yet.** There is no program of mine here: these are buttons of Fabric and of Power BI, and you click them. Their names, and what each one does, come from the pages of Microsoft, read in December 2026. What is missing is to click them. Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you begin,** you need two things from [stage 6](#6-who-sees-what): the card of your workspace, and the roles, or the list of [stage 13](#13-one-rule-for-everybody). Without the card, the others open the app and see no data. Without roles or a list, they see everything. Here we go on with the café.

> **Do you have Production already?** Build the app in that workspace, and not in Tests: it is the one that people use. The sheet of [stage 12](#12-a-report-to-print) does not get there yet, so for now only the report goes in.

| What you want | Your steps |
|---|---|
| Somebody to open your report, and nothing else | None. The link of stage 6 is enough |
| The report and the sheet, in the same place | From 1 to 5 |
| The report to reach them by itself, by email | [Step 6](#6-have-it-arrive-by-email) |
| To see your project from the inside, or to pass on a template | [Step 7](#7-your-project-in-text-files) and [step 8](#8-a-template-and-an-address) |
| Another person to make their own report | [Step 9](#9-let-another-person-make-their-own-report) |
| To prepare for DP-600 | From 7 to 10 |

### 1. Five ways for them to see it

*Only to read*

All of them show the same report. What separates them is a question: when it opens, does Fabric look at who you are?

| The way | What reaches them | Do they see only what is theirs? |
|---|---|---|
| A link, the one of stage 6 | A report | Yes, what their role says |
| An app | Several reports, with a menu | Yes, what their role says |
| Inside Teams or PowerPoint | The report, without leaving there | Yes, what their role says |
| An email | A photo of the report | No: what the person who creates it sees |
| Paper, or a PDF | The sheet of stage 12 | No: what the person who makes it sees |

The first three are doors: each person comes in with their account, and they need access and their role. The last two are photos: whoever has them, sees them.

> **There is a sixth one, and do not use it.** In **File → Embed report** there is **Publish to web (public)**. It leaves your report open on the Internet: anybody sees it, without an account, and they can get to the data underneath too.

**Do you have to pay?** It depends on two things:

- **License.** What your account can do in Power BI. With the free one, you work for yourself. With a paid one, such as Power BI Pro, you also share. *Like a membership card: one lets you in, and another one lets you bring guests.*
- **Capacity.** The power of Fabric that you have, in sizes. The one of the free trial can be F4 or F64. *Like the electric power of a house.*

| The way | What you need | What the person who looks at it needs |
|---|---|---|
| Link, app, Teams or PowerPoint | A paid license, or [the free trial of Power BI](#2-create-your-workspace) | With a capacity smaller than F64, the same as you. With F64 or more, the free one is enough |
| An email to other people | A paid license | To read the email, nothing |
| Paper, or a PDF | The same as to open the sheet | Nothing |

> **How do you put it in Teams?** In the channel, click **+**, choose **Power BI**, and click **Save**. Paste the link in **Paste a Power BI link**, and click **Add tab**. Putting it there gives permission to nobody.

> **And in PowerPoint?** In the report, click **Share**, and **Open in PowerPoint**. That gives permission to nobody either. Do not choose **Public snapshot**: that one is already a photo, and anybody who opens the presentation sees it.

### 2. Build the app

*You are in: Fabric*

- **App.** A place with your report, your sheet and whatever you want to add, with a menu and only one link. In Fabric it is called an *org app*. *Like a store: people see what you have put in the window, and not the storeroom.*

1. Go into your workspace: Tests, or the one of Production if you have it already. Click **New**. If you do not see it, it is **New item**.
2. Choose **Org app**, and give it a name: `Coffee sales`.
3. Click **Create**.
4. Click **Add content**. Check `coffee_sales_report` and, if you made it, the sheet: `coffee_sales_to_print`.
5. Click **Add to app**. Does **Next: Visibility** come out first? Click it, and leave the two pieces checked.
6. Click **Save**.

**What to check:** click **View app**. In the menu are the report and the sheet, and the report says 19,004.1. Outside your workspace, nobody sees it yet.

> **Is Org app not there?** It may be turned off in your company. The setting is called *Users can discover and create org apps*, and whoever looks after Fabric can turn it on: ask them. Meanwhile, the workspace app will do: it is at the end of [step 5](#5-keep-it-up-to-date).

**Do you have to pay?** The app is not paid for separately. It takes the same as the link, and that is true for steps 2 to 5.

> **Do you want a cover?** Click **Add**, and **Overview**: a page with everything that is inside. What opens first is the first thing in the menu. To move it up, in its three dots, click **Move up**, and save again.

> **And the badge, and the description?** The app has its own, separate from the ones of your report. You add them in its **Settings**. What each badge means is in [stage 7](#5-the-three-badges).

> **Does it not let you save?** You do not have permission to share what you have put inside. In practice, it takes the Admin key of the workspace, or the Member one.

### 3. An audience for each group

*You are in: Fabric*

The report is for everybody. The sheet, only for the accountants. You do not need two apps: two audiences are enough.

> **Is your accountant another company?** Then the app is not for them: only people from your own company come in here. Send them the sheet as a PDF, as in [stage 12](#6-save-it-as-a-pdf-and-print-it).

Do you not have the sheet, or are you building the app in Production? Then the audience that comes already made is enough. Go on to [step 4](#4-give-them-access-and-check-it), and put everybody in it.

- **Audience.** Some people, and what is in their menu. In Fabric it has the same name. *Like the menus of a restaurant: one for the little ones, another one for the grown-ups, and only one kitchen.*

1. Open the app, and click **Edit app**.
2. Click **Manage audiences**. There is one audience already.
3. In the three dots of that audience, click **Rename**, and call it `Team`.
4. Click **New audience**, and call it `Accountants`.
5. Check what each one sees. There is a box for each piece and each audience: leave them as in the table below.
6. Click **Save**.

| The piece | Team | Accountants |
|---|---|---|
| `coffee_sales_report` | Yes | Yes |
| `coffee_sales_to_print` | No | Yes |

> **An audience is not a lock.** It says which pieces are in the menu of each group. It does not say which rows. The kitchen and the counter are in the same audience, and they open the same report. What makes each one see only what is theirs is the roles of [stage 6](#6-who-sees-what), or the list of [stage 13](#13-one-rule-for-everybody).

**What to check:** open **Manage audiences** again. The sheet is checked in Accountants, and not in Team.

> **Can they open a piece that is not checked?** As a rule, no: when you clear the box, the app takes its permission away too. But there is an option that changes it, **Access to hidden content**, inside **Item access setting**. If you turn it on in only one audience, everybody can open everything. Leave it off.

> **Did you make another report for the counter, in stage 6?** Then there are three audiences. In the one of the counter, check only its copy, `coffee_sales_report_counter`. And in Team, the kitchen stays, with the usual report.

### 4. Give them access, and check it

*You are in: Fabric*

1. In the app, click **Share**, and **Add person or group**.
2. Write the group of the kitchen and the one of the counter, or their emails, and choose the audience Team. Did you skip step 3? There is only one: choose that one.
3. Is there an option for them to share it too? Leave it unchecked.
4. Do the same with the accountants, and the audience Accountants.
5. Fabric tells them by email. Is it a group without email? Then pass on the link yourself: **Share**, and **Copy link to this app**. It only opens for people who already have access.

And no key of the workspace. The roles do not filter a person who has one.

**What to check:** you cannot do it with your account, because it shows you everything. **Preview app** is no good either: it is your account. Ask one person of each group to open it with theirs, and to tell you what they see:

| Who | What is in their menu | Which total they see |
|---|---|---|
| The kitchen | The report | 10,849.2 |
| The counter | The report | 8,154.9 |
| The accountants | The report and the sheet | 19,004.1 |

In the sheet, the total of the accountants has two decimals: 19,004.10. It is the same one.

And one more question, for Claude: “is it really closed?”. It is [step 8 of stage 13](#8-ask-if-it-is-really-closed), and it looks for other open doors. It does not look at the audiences of the app: you look at those yourself.

> **Does the app open, and the report has no data?** The app opens the door, and the model gives the data. If it happens to one person, what is missing is their [role](#3-put-each-person-in-their-role), or their row in the [list](#6-somebody-comes-in-and-another-person-leaves). If it happens to everybody, look at the [card](#4-make-the-model-use-the-card).

> **Did you give them access, and they say that they do not have it?** With a large group it can take a while. After that, they sign out of Fabric and sign in again.

> **Where do they find it another day?** In Fabric, on the left, in **Apps**. It is not in **My apps** yet.

> **And the links of stage 6?** They still open. If nobody needs them now, remove them: in the three dots of the report, **Manage permissions**, and **Links**. That way you look after only one door.

### 5. Keep it up to date

*You are in: Fabric*

Inside the app there is no copy of your report: it is yours. That is why almost everything stays up to date, and you do nothing:

| You change… | When people see it |
|---|---|
| The data, with a new load | The next time that they open the report |
| The report: a color, a chart | As soon as it is saved in Fabric |
| What is in the app, or its audiences | When you click **Save** |

**To add a report:**

1. Open the app, and click **Edit app**.
2. Click **Add content**, and check the report.
3. Fabric asks you which audiences see it. Choose them, and click **Add to app**.
4. Click **Save**.

**To take a person out:**

1. Click **Share**, and **Manage access**.
2. In the menu of that person, click **Remove access**.

They lose what the app gave them. Did they have a link too, or a key of the workspace? That still opens: take it away as well.

**What to check:** click **View app**. The new report is in the menu.

> **And if a change goes wrong?** People see it right away. That is what [Production](#9-from-tests-to-production) is for: you change it in Tests, you look at it, and they go on with what they had until you take it there.

There is another kind of app, the **workspace app**. It is the one that was there before, and maybe your company uses that one. It is for the same thing, and this is different:

| | The one of this stage | The workspace app |
|---|---|---|
| How it begins | **New**, and **Org app** | **Create app**, in your workspace |
| How many there can be | As many as you want | One in each workspace |
| When a change is seen | Right away | When you click **Update app** |
| The sheet to print | It brings its permission | You have to give permission yourself, in the model |
| If you take somebody out | They lose the permission of the model too | You take that permission away yourself |

### 6. Have it arrive by email

*You are in: Fabric*

A photo of the report in their email, each Monday. It is called a subscription, and the buttons are the ones of the sheet: they are in [stage 12](#9-have-it-arrive-by-email). Before you click them, decide who creates it, because the email has what **the person who creates it** sees:

| If… | It is created by… |
|---|---|
| Everybody may see everything | You, and you write the emails of the others |
| Each person sees what is theirs | Each person, their own |

With the report, three things are different:

1. The email has the photo of one page, and in **Report page** you say which one. The whole report, as a PDF, takes a Premium capacity, which in Fabric is F64 or larger, or a Premium per user license.
2. There is a box, **Permission to view the report/dashboard in Power BI**. With it, whoever did not have access to the report gets it. Leave it unchecked: you give access in the app.
3. The report can be asked for from inside the app. The sheet cannot: that one, from your workspace.

**What to check:** click **Run now**, and open the email. If somebody from the kitchen asked for it, it says 10,849.2. Does it say 19,004.1? Somebody who sees everything created it: delete it.

**Do you have to pay?** To send it to other people, yes: a paid license. To ask for yours, also, except if your workspace is in a Premium capacity: in Fabric, F64 or larger. With the free trial of Fabric, it does not reach anybody outside your company.

> **Do you want to delete it, or has it stopped arriving?** You delete it in **Subscribe**, with the small drawing of the trash can. And it stops arriving after a year, or if you change the name of the page. Then, create it again.

### 7. Your project, in text files

A Power BI report can be saved in two ways. In a closed block, the `.pbix`. Or opened up, in a folder with text files, which can be read, compared and kept in Git. The second one is called a project, and its file ends in `.pbip`.

#### 1. Look at yours

*You are in: VS Code*

The guide has written yours like that from the beginning. Had you closed the window? [Go back to your folder](#when-you-come-back-another-day). Open the one of your project and, inside, `fabric`. Only to look, without changing anything:

| Folder or file | What it is |
|---|---|
| `coffee_sales_model.SemanticModel` | Your model: a folder |
| Inside, `definition/tables/sales_summary.tmdl` | Your table, with its columns and its totals |
| Inside, `definition/expressions.tmdl` | Which lakehouse it reads from |
| `coffee_sales_report.Report` | Your report: another folder |
| Inside, `definition/pages` | Its pages, with a file for each chart |
| Inside, `definition.pbir` | Which model it asks |

**What to check:** open `sales_summary.tmdl`, and look for `measure 'Sales'`. Next to it is its formula: `SUM('sales_summary'[total_sales])`.

#### 2. Make one on your computer

*Only if you use Power BI Desktop*

*You are in: Power BI Desktop*

In case you want to make a report yourself, with the mouse, on the same model. The way of [stage 8](#16-the-other-files) is another one: it opens the model to change it. This one only asks it, and it cannot spoil it.

1. Sign in with your account, and open **Home → Get data → Power BI semantic models**.
2. Choose `coffee_sales_model`, and click **Connect**.
3. Put in a chart, any one that you want.
4. Open **File → Save as**. For the type, choose `.pbip`.

**What to check:** in the folder there is a `.pbip` file, and another folder that ends in `.Report`. The file is only a shortcut to open it: your report is the folder. The model is not there. It is still in Fabric, and your report asks it.

**Do you have to pay?** No. Power BI Desktop is free, and saving on your computer is too. To upload that report and share it, look at the table of [step 1](#1-five-ways-for-them-to-see-it).

> **Are you going to send the folder to somebody?** First, look if there is another one inside with the name `.pbi`, and do not send it: it can have a copy of the data.

### 8. A template, and an address

*Only if you use Power BI Desktop*

They are two files to pass on to another person. Neither of them has data or passwords:

- **Template (.pbit).** A report that is already built, with its pages and its formulas, and empty. *Like a cake pan: you put in the batter.*
- **Address (.pbids).** Where the data is, and nothing else. Whoever opens it signs in with their account. *Like a card with the address, and without the key.*

#### 1. Save the template

1. Open a report of yours, and remove the filters that have a name in them. The data does not go in the template, but what a filter says does.
2. Open **File → Export → Power BI template**.
3. Write what it is for, and click **OK**.

#### 2. Save the address

*Only if your data comes from a database*

With the report of step 7 it cannot be done: it asks a model of Fabric, and an address does not know how to open one. It takes another report, which reads from a place that the other person can get to as well, such as a database.

1. In that report, open **File → Options and settings → Data source settings**.
2. Choose the source, and click **Export PBIDS**.

**What to check:** open them with a double-click. The template opens a new report, already built, and goes to get the data with your account. The address asks you to sign in and, after that, which tables you want.

**Do you have to pay?** No, for neither of them.

> **And an address for the data of the café?** It could only go to your lakehouse, through its SQL door, and there the roles of the model do not count: whoever has permission sees the whole table. It is for people who prepare the data with you, and not for people who only look. For another person to use your model, go on with step 9.

### 9. Let another person make their own report

*You are in: Fabric*

Somebody on the team wants another chart, and another one, and another one. Do not send them a file: give them permission to use your model. That way, Sales means the same thing in their report and in yours.

- **Build permission.** It lets them make new reports with your model, and it does not let them change it. *Like lending your kitchen: each person makes their own dish, and nobody touches your recipes.*

1. In the three dots of `coffee_sales_model`, click **Manage permissions**.
2. In **Direct access**, click **Add user**.
3. Write the email of that person.
4. There are three boxes. Leave checked only the one to build: **Allow recipients to build content with the data associated with this semantic model**. The other two would let them change your model, or share it.
5. Click **Grant access**.

That person opens it in Power BI Desktop, as in [step 7](#2-make-one-on-your-computer). And they see more than with the app:

| | With the app | With the build permission |
|---|---|---|
| The rows | The ones of their role | The ones of their role |
| The hidden columns | They do not see them | They see all of them |
| Taking the data to Excel | What you decide, in [stage 13](#9-decide-if-the-data-can-be-taken-away) | Yes, and the rows underneath too |
| Coming in with other programs | No | Yes, to look |

That is why in stage 6 you left that box unchecked. Give this permission only to people who make reports with you, and never to a whole audience. Is there a column that they must not see? Hiding it is not enough: [close it off](#12-close-off-a-column).

**What to check:** ask them to put Sales in their report, and to tell you what it says. If they are from the kitchen, 10,849.2: the role rules there too. Does nothing come out? What is missing is their role.

**Do you have to pay?** Yes. To save their report in a workspace and share it, that person needs a paid license too. With the free one, they can only do it for themselves, in **My workspace**, and if your capacity is F64 or more.

> **And if you delete your model one day?** Their report stops working. Before you change it or delete it, look at who uses it: that is the [impact analysis](#13-before-you-change-something-look-at-the-impact).

### 10. The door for other programs

*Only to read*

There are programs that are not part of Fabric and know how to work with a model. They come in through a door called **XMLA**, with the address of your workspace: it begins with `powerbi://`, and it is in [stage 8](#16-the-other-files). It is enough to know that it exists, and what it is for:

| You want… | Do you need it? |
|---|---|
| People to see your report | No |
| Another person to make reports with your model | No: [step 9](#9-let-another-person-make-their-own-report) is enough |
| To know why a formula takes so long, with DAX Studio | Yes, to read |
| To change the model, with Tabular Editor | Yes, to write. In a project of the guide, ask Claude for it instead: that way it stays in your versions |

With the build permission, people ask through that door and change nothing, and the roles still count. With an Admin, Member or Contributor key, they see everything. And they can change it, if the person who looks after the capacity has allowed it.

**Do you have to pay?** The workspace has to be in a capacity, or in Premium per user, which is another paid license. DAX Studio and Tabular Editor 2 are open source, and free.

### 11. What is still missing

*Only to read*

| This | What happens |
|---|---|
| Having Claude build the app | It does not build it. The guide has no command for that: you click the buttons |
| Taking it to Production | With the command of the guide it does not travel: build it there by hand, and give the accesses again. If your workspaces go with Git, or with a deployment pipeline, Microsoft says that it does travel, except the people |
| Deleting it with the project | It is not deleted, because Claude did not create it. In its three dots, click **Delete**. Your reports stay, and people lose what the app gave them |
| The sheet, inside Production | Not yet: it stays in Tests |
| Sharing with people outside your company | It is not here. Ask the person who looks after Fabric in your company |
| Seeing this work | The first thing that I am going to look at is the table of [step 4](#4-give-them-access-and-check-it), with other accounts |

### 12. The cheat sheet of sharing

*Only to read*

| I want… | What I do |
|---|---|
| One person to see my report | The link of stage 6 |
| To put several reports in one place | **New**, and **Org app** |
| Each group to find what is theirs | An audience for each one, in **Manage audiences** |
| Each person to see only their rows | Their role, or their row in the list. An audience does not do it |
| To take somebody out | **Manage access**, and **Remove access** |
| The report to arrive by itself | **Subscribe**. If there are roles, each person asks for theirs |
| Another person to make reports | Build permission, in the three dots of the model |

Remember two sentences:

- An audience says which pieces are there. A role says which rows.
- An email and a sheet of paper have what the person who makes them sees.

Now it is shared: only one link, and each person finds what is theirs. And if one day the report is slow? That is [stage 16](#16-when-your-model-grows).

## 16. When your model grows

The café has 370 sales, and its report is fast. What if there were 300 million? Almost everything that you have built still works. But one day a report is slow, and each person has a theory: that it needs more power, that it is the network, that it has to be done again. At the end of this stage you know how to look before you touch: where the data is, what takes long and what to try first.

You know where the data is → You measure what takes long → You try the cheap remedies → And if that is not enough, the big ones

**Tried in Fabric only in part.** I have looked at the switch of step 2 there, and it keeps its word: what the pipeline loads shows in the report without clicking anything. The two questions of step 6 I have run in Power BI Desktop. The other buttons I have not clicked: their names come from the pages of Microsoft, read in December 2026. And I do not give any times, because I have not measured them. Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you begin,** you need the café of [stage 2](#2-your-first-project). Does your report say 19,004.1? Perfect. Does it say 18,751.9? That is the total of the first day: it is fine too, and some numbers will be different for you.

> **With the café, here you only look.** Steps 2, 3, 4 and 6 do not change anything. Steps 7 to 10 tell you about things that do change a model, and some of them cannot be undone. If you want to try them, do it with another model, one that you can delete.

| What you want | Your steps |
|---|---|
| To know why you see an old number | [Step 2](#2-what-refresh-now-does-in-yours) |
| Your report to go faster | From 4 to 6 |
| To build a model with a lot of data | 1, 3, 7 and 8 |
| To prepare for DP-600 | All of them |

### 1. Where the data is when you ask

*Only to read*

Each chart asks the model. And the model, where does it get the answer from? Each one of its tables does it in its own way. You saw three in [stage 11](#4-where-it-reads-the-data-from), and there is one more:

- **Direct Lake.** It reads the files of your tables in Fabric, and brings to memory only the columns that it is asked for. *Like cooking with what is in the fridge.*
- **Import.** It keeps a copy of everything inside the model. *Like doing the shopping for the week.*
- **DirectQuery.** It keeps nothing: it asks the source each time. *Like going down to the store for each thing.*
- **Dual.** It answers with its copy, or asks the source, depending on which table it goes with. *Like having salt at home, and knowing where they sell it.*

| Way | What has to be reloaded | When it is good for you |
|---|---|---|
| Direct Lake | No data: it only looks at which files are the latest | Your data is already in Fabric. It is the one that you have |
| Import | The whole copy, or [only the new days](#7-reload-only-the-new-days) | The data is outside Fabric, or you do not have a capacity |
| DirectQuery | Nothing | You have to see what there is right now, and the source can take the questions |
| Dual | Its copy | A small table that is joined to some Import ones and to other DirectQuery ones |

The first two answer from memory. DirectQuery waits for the source in each chart, and that is why it is usually the slowest.

### 2. What Refresh now does in yours

*You are in: Fabric*

In an import model, **Refresh now** copies all the data again. In yours it does not copy any: it looks at which files are the latest in each table, and keeps that list. This is called *framing*.

That is why you sometimes see the old number: the report shows what there was the last time that the model looked. You almost never have to click the button, because there is a switch that does it by itself. Find it, without changing it:

1. In your workspace, click the three dots of `coffee_sales_model`, and choose **Settings**.
2. Open **Refresh**.

**What to check:** **Keep your Direct Lake data up to date** is on. It comes like that, and Microsoft recommends leaving it.

And if the number is still the one from yesterday?

| What can be happening | What you do |
|---|---|
| The load has failed, or has not ended | [Ask why](#12-if-it-fails-ask-why). The model has nothing new to show |
| The switch is off | Turn it on, or click **Refresh now** after each load |
| The model gave an error when it looked, and Fabric stopped trying | Fix the error, and click **Refresh now**. If it ends well, it looks by itself again |

> **And who clicks it in your project?** If you load the data with Claude, in the chat, it refreshes the model at the end and compares the totals. The schedule at night does not: there you count on the switch.

### 3. Which of the two you have, and how much fits

*You are in: VS Code*

There are two kinds of Direct Lake, and they do not do the same when something does not fit. Look at which one is yours, without changing anything:

1. [Go back to your folder](#when-you-come-back-another-day), and open the one of your project.
2. Open `fabric`, then `coffee_sales_model.SemanticModel`, and inside it, `definition`.
3. Open `expressions.tmdl`.

**What to check:** it says `AzureStorage.DataLake`. Yours is on OneLake: it reads the files directly. If you look at the one of another person and it says `Sql.Database`, or `OneLake.SqlAnalytics`, that one goes through the SQL door, the one of [stage 14](#14-ask-your-data-yourself).

| | On OneLake, yours | Through SQL |
|---|---|---|
| Where it can read from | Several places in Fabric | Only one |
| A SQL view, as a table | It does not work | It works, but it goes to DirectQuery |
| Putting it together with Import tables | You can | You cannot |
| If something does not fit | The refresh fails, and the report does not answer until you fix it | It goes to DirectQuery: it answers, but more slowly |

- **Fallback.** Going to DirectQuery when the other way is not possible. *Like taking the stairs when the elevator does not work.*

Yours does not have it. In one that goes through SQL, the DAX query `EVALUATE TABLETRAITS()` tells you if it is happening.

And how much fits? It depends on your capacity. These are two of the limits, from [the table of Microsoft](https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview#fabric-capacity-requirements), read in December 2026:

| Your capacity | Rows in a table | Files in a table |
|---|---|---|
| F2, F4, F8, F16 or F32 | 300 million | 1,000 |
| F64 | 1,500 million | 5,000 |

The free trial can be F4 or F64. You can reach the limit of files long before the one of rows: many small loads are enough, and a table that nobody looks after.

### 4. Measure before you touch

*You are in: Fabric*

“It is slow” does not say anything. You need to know which chart takes long, and in what. Power BI has a clock for that:

1. Open your report, `coffee_sales_report`, and click **Edit**.
2. Open **View → Performance Analyzer**.
3. Click **Start recording**.
4. Click **Refresh visuals**.
5. When all of them have come out, click **Stop**.

**What to check:** there is a row for each chart, with what it has taken, in thousandths of a second. Open the one with the most, and look at where it has gone:

| What it says | What it is | If it is what takes the longest |
|---|---|---|
| **DAX query** | The model looks for the answer | Look at its formula, in [step 6](#6-the-same-sum-slow-and-fast) |
| **Direct query** | The source answers. It only comes out with DirectQuery | Look at the source, or at the fallback of step 3 |
| **Visual display** | The drawing, on your screen | Show fewer things, or choose another chart |
| **Other** | It gets ready, and waits for the others to end | Take charts out of that page |

Measure twice: the first time, the model may be bringing the columns to memory. Is only that one slow? Then that is it.

To leave, click **Reading view**. If it asks you about the changes, do not save them: that way your report stays as Claude left it.

### 5. Five cheap remedies

*Only to read*

They go before paying for a larger capacity. Try one, and measure again:

| Remedy | Why it helps |
|---|---|
| Fewer charts on a page | Each one asks its question, and some wait for others. Move the extra ones to another page |
| Filtering first | A table with all the sales asks for all of them, even if nobody reads them. Show a month, or the ten largest |
| Fewer columns | In an import model, all of them take memory. In yours, the ones that somebody uses. The one that nobody looks at does not have to reach gold |
| Whole numbers in the keys | The column that joins two tables works better with numbers than with texts. Your [star](#11-a-model-that-answers-more) already joins the products like that |
| Looking after the tables | Many small files cost more than a few large ones. Ask Claude for it: [stage 4](#13-look-after-the-tables) |

### 6. The same sum, slow and fast

*You are in: Fabric*

Two formulas can give the same number, and one can cost more. Ask your model, as in [stage 14](#9-your-model-with-dax): it does not change anything.

1. In your workspace, click the three dots of `coffee_sales_model`, and choose **Write DAX queries**. Is it not in the list? Look inside **Open**. Is it grayed out? [Turn it on in your workspace](#9-your-model-with-dax).
2. Delete what is there, paste this, and click **Run**.

```dax
EVALUATE
ROW(
    "With the whole table",
    CALCULATE([Sales], FILTER('sales_summary', 'sales_summary'[Category] = "Food")),
    "With one column",
    CALCULATE([Sales], 'sales_summary'[Category] = "Food")
)
```

**What to check:** both say 10,849.20, the sales of food. The decimals can come out in another way.

The first one goes through the table row by row, to keep a few of them. The second one filters only one column, and that is what Power BI is made for. With 370 sales you are not going to notice it. With millions, maybe you do.

> **Are you going to change one in a report?** In a chart by category they are not the same: the second one also puts the food in the row of the drinks. For it to respect the row, write `KEEPFILTERS('sales_summary'[Category] = "Food")`.

And do not do the same sum twice: keep it with `VAR`. This says how much more food than drinks you sell:

```dax
EVALUATE
VAR Food = CALCULATE([Sales], 'sales_summary'[Category] = "Food")
VAR Drinks = CALCULATE([Sales], 'sales_summary'[Category] = "Drinks")
RETURN
    ROW("How much more", DIVIDE(Food - Drinks, Drinks))
```

**What to check:** 0.33 and more decimals come out: 33% more. `Drinks` is twice in the last line, and its sum is done only once.

### 7. Reload only the new days

*Only if your model is an import one*

Yours does not need it, because it does not copy anything. An import one copies everything each time, also the sales from three years ago, which do not change any more. With the incremental refresh, it keeps the old ones and brings only the last days. It is what you did with the tables in [stage 4](#4-ask-it-to-load-only-what-is-new), but inside the model.

You prepare it once, in Power BI Desktop:

| What | How |
|---|---|
| Two parameters, `RangeStart` and `RangeEnd` | **Transform data → Manage Parameters**. Those are their names, letter by letter, and their type is **Date/Time** |
| A filter on the date | After or equal to `RangeStart`, and before `RangeEnd`. The “equal”, only in one: if it is in both, some rows come out twice |
| The rule | Right-click the table, and **Incremental refresh**. There you say how much you keep, and how much you reload each time |
| Publish it, and refresh it | The first time brings everything. The next ones, only the days that you have said |

A Power BI Pro license is enough. And the source has to know how to filter by date, like a database.

There are three things that surprise people:

- **The days are counted from today,** and not from your last sale. The ones of the café end on December 1, 2026: the last seven days would not bring any now.
- **If you publish it again,** the copy is lost, and everything has to be brought again.
- **It cannot be downloaded any more.** Keep your Power BI Desktop file.

### 8. The large format

*Only to read*

An import model has a limit. To go over it, up to what your capacity gives, there is a switch. Before you touch it, it is good to know what it costs:

| Question | Answer |
|---|---|
| When is it needed? | [Microsoft](https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-large-models) gives two numbers, with the data already compressed: the normal limit is 1 GB, and to go over 10 GB you have to turn it on. It also helps if other programs write in the model, through [XMLA](#10-the-door-for-other-programs) |
| Where do you turn it on? | In **Settings** of the model: **Large semantic model storage format** |
| What does it cost? | While it is on, your workspace cannot be moved to a capacity in another region |
| What cannot be undone? | Turning it off: the versions that Fabric keeps of that model are deleted |
| Does yours have it already? | Maybe. Fabric turns it on by itself when you open the model to change it: it is the green notice of [stage 9](#15-the-trap-look-at-where-the-model-reads-from) |

### 9. A model with tables from two places

*Only to read*

Your sales are in Fabric, and the goals for each month, in an Excel file. Both fit in a model, each table in its own way:

- **Composite model.** It puts together tables that are read in different ways. *Like a meal with your stew and a dessert from the store.*

| What you put together | Where you do it |
|---|---|
| Direct Lake on OneLake, with Import | On the web: open the model, change it to **Editing**, and click **Get data** |
| Import, with DirectQuery | In Power BI Desktop. If they come from the same source, set to Dual the small tables that join them |
| Direct Lake through SQL, with others | You cannot |

Before you do it, think about two things:

- **Changing a table from Direct Lake to Import cannot be undone.** Try it in a model that you can delete.
- **With DirectQuery, your data can travel.** To answer, Power BI can put names from your Excel file in the question that it asks the database. If they are sensitive, do not put them together.

### 10. When both sides have many

*Only to read*

In your star, a product has many sales, and each sale, only one product. With promotions it is not like that any more: the croissant is in two, and each one has several products. For that, you put a table in the middle:

- **Bridge table.** One row for each pair: this promotion, with this product. *Like the lists at the gym: a person goes to several classes, and in each class there are several people.*

The promotions and the products are joined to the bridge, and not to each other. In the relationship of the bridge with the products, **Cross filter direction** is set to **Both**. Without that, when you choose a promotion, the sales do not find out.

With the sales of the café, this would come out:

| Promotion | What it has | What it sells |
|---|---|---|
| Breakfast | Coffee and croissant | 11,420.70 |
| Afternoon snack | Tea and croissant | 8,640.60 |

**The trap:** if you add them up, you get 20,061.30. The whole café sells 19,004.10, and that is with the sandwich, which is not in any of them. The croissant has counted twice. Each promotion is right, and adding them up is not.

### 11. What is still to be tried

*Only to read*

| This | What happens |
|---|---|
| A model that is really slow | The one of the café is not. What is missing is to build one with a very large table, and to measure it |
| Having Claude measure, or build steps 7 to 10 for you | The guide has no command for that. To look after the tables it does: `/fabric-starter:table-care` |
| The first thing that I am going to look at | The analyzer of step 4, with the café in front of me |

### 12. The cheat sheet of a model that grows

*Only to read*

| If this happens to you… | Look here |
|---|---|
| You see the number from yesterday | The load, and then the switch: [step 2](#2-what-refresh-now-does-in-yours) |
| Only one chart takes long | Its DAX query, and its formula: [step 6](#6-the-same-sum-slow-and-fast) |
| All the ones on a page take long | How many there are: [step 5](#5-five-cheap-remedies) |
| Each month it is a little worse | The files of your tables: [stage 4](#13-look-after-the-tables) |
| The refresh fails, and the table is huge | How much fits: [step 3](#3-which-of-the-two-you-have-and-how-much-fits) |
| The refresh copies years that do not change any more | The incremental refresh: [step 7](#7-reload-only-the-new-days) |
| The parts add up to more than the total | Something counts twice: [step 10](#10-when-both-sides-have-many) |

Remember two sentences:

- Measure before you touch, and measure again after.
- Before you pay for more power, take out what you do not need.

Now you know what to look at before you touch anything. And if the data that you need is already in another place in Fabric? That is [stage 17](#17-data-from-somewhere-else-without-a-copy).

## 17. Data from somewhere else, without a copy

The café is going to open a web store, and it needs the list of products. That list already exists: it is in your lakehouse, in `silver.products`. If you copy it, you will have two, and one day they will not say the same. At the end of this stage, you know how to read it from another lakehouse, without copying it. And you know how to set a rule that writes to you when something happens in Fabric.

You choose between copying and pointing → You make a shortcut → You count the rows → You set a rule → You remove it

**Tried in Fabric only in part.** Steps 3 and 4, and removing the shortcut (step 11), I have done there. The other buttons I have not clicked: their names come from the pages of Microsoft, read in December 2026. The numbers are checked, with the files of the example. Does something not come out as it does here? [Tell me](https://github.com/LargoLujan/fabric-starter/issues).

**Before you begin,** you need the café of [stage 2](#2-your-first-project), in your Tests workspace. Does your report say 19,004.1? Perfect. Does it say 18,751.9? That is the total of the first day: it is fine too, and some numbers will be different for you. What you make is separate, and at the end you remove it. Had you closed the window? [Go back to your folder and your chat](#when-you-come-back-another-day).

| What you want | Your steps |
|---|---|
| To read a table of another lakehouse | From 1 to 4 |
| To read files that are outside Fabric | [Step 5](#5-to-a-place-outside) and [step 6](#6-who-can-read-what-is-behind-it) |
| To have a whole database in Fabric | [Step 7](#7-mirror-a-whole-database) |
| Fabric to write to you when something happens | [Step 9](#9-the-real-time-hub) and [step 10](#10-have-it-tell-you) |

### 1. Copy, point or mirror

*Only to read*

The guide has almost always copied your data. There are two other ways, and the first one already came up in [stage 14](#1-bring-your-gold-table-closer):

- **Shortcut.** A table that you see in your lakehouse, and that is somewhere else. *Like the icons on your desktop: they open the program, and they are not the program.*
- **Mirrored copy (mirroring).** A copy of a whole database, which Fabric makes and keeps up to date without you. *Like a mirror: what moves in front of it, moves inside it.*

| Your data | The best way | Who keeps it up to date |
|---|---|---|
| It is already in Fabric, in another lakehouse | A shortcut | Nobody: it is the same data |
| It is files of Azure, of Amazon or of SharePoint | A shortcut | Nobody: it is the same data |
| It is in a database that changes all day long | A mirrored copy | Fabric |
| It has to be cleaned, or you want to keep how it was before | A copy, as in [stage 3](#3-with-your-own-data) | Your pipeline |

**Not sure?** Try the shortcut first: it takes no space, and you remove it in a minute.

### 2. If somebody deletes the original

*Only to read*

| If… | Then… |
|---|---|
| You delete the shortcut | The original stays as it was |
| They delete the original, move it or change its name | The shortcut is still there, and it may stop working |
| A row of the original changes | You see it changed |
| You write in the shortcut, and you have permission in both places | You write in the original |
| You point to a schema or to a folder, and you delete something **inside** it | It is deleted in the original |

The last one is the dangerous one. That is why here you point to only one table, and not to a schema.

**Be careful:** never point from Production to Tests. The day somebody deletes Tests, the report that everybody uses is left without data.

### 3. Make one, by hand

#### 1. A lakehouse for the store

*You are in: Fabric*

1. In your workspace, **Tests**, click **New item**.
2. Choose **Lakehouse**, and name it `web_store`.
3. Leave the box **Lakehouse schemas** checked.
4. Click **Create**.

**What to check:** it opens empty. On the left, in the **Explorer**, inside **Tables**, is `dbo`.

#### 2. The shortcut

*You are in: Fabric*

1. Click the three dots of `dbo`, and **New table shortcut**.
2. In **Internal sources**, choose **Microsoft OneLake**.
3. Choose the lakehouse of the café, `coffee_sales_data`, and click **Next**.
4. Does it ask you for the connection method? Leave **Pass-through**, and click **Connect**.
5. Open **Tables**, open `silver`, and check `products`.
6. Click **Next**, and then, **Create**.

**What to check:** inside `dbo` is `products`. Click it: they are the four products of the café. In its three dots, open **Properties**. At the bottom it says **Shortcut Type**: it is not a copy.

### 4. See it from SQL and from a notebook

You use it as one more table.

#### 1. From SQL

*You are in: Fabric*

1. In `web_store`, at the top, on the right, click **Analyze data with**, and choose **SQL analytics endpoint**.
2. Click **New SQL query**.
3. Paste this, and click **Run**.

```sql
SELECT COUNT(*) AS row_count
FROM dbo.products;
```

**What to check:** in **Results** it says 4, as in the original. Does it not find the table? Click **Refresh**, in the **Explorer**, and wait a minute.

Now join it to the sales of the café. The name of their lakehouse goes in front:

```sql
SELECT p.category, ROUND(SUM(s.units * s.price), 2) AS sales
FROM coffee_sales_data.silver.sales AS s
JOIN dbo.products AS p ON p.product_id = s.product_id
GROUP BY p.category
ORDER BY sales DESC;
```

**What to check:** 10849.2 of food and 8154.9 of drinks, as in [stage 14](#5-join-two-tables).

#### 2. From a notebook

*You are in: Fabric*

1. Go back to `web_store`. Click **Analyze data with**, **Notebook** and **New notebook**.
2. At the top, click the gear, **Settings**. In **Name**, write `store_test`, and close that panel.
3. Delete what the cell brings, and paste this.
4. Run it with the triangle on the left. The first time it takes about a minute.

```sql
%%sql
SELECT COUNT(*) AS row_count
FROM dbo.products
```

**What to check:** 4 again.

> **Was the shortcut needed?** In SQL, and in the same workspace, no: it is enough to put the name of the lakehouse in front, as with the sales. For another workspace, files from outside or a model of the store, yes.

### 5. To a place outside

*Only to read*

In step 3, instead of the internal sources, you choose one of **External sources**:

| Where the data is | What Fabric asks you for |
|---|---|
| Azure Data Lake Storage | The address (URL), and an account that can read it |
| Amazon S3 | The address, and a key with its secret. You can only read there |
| OneDrive or SharePoint | The address of your site, and your work account |
| A server of your company | The address, the key and a [gateway](#3-ask-if-you-need-a-gateway) |

You type the key, or the password, yourself in the window of Fabric, and it is kept in a connection, like the ones of [stage 3](#2-create-the-connection-if-you-need-one). **Claude never asks you for it,** and it is not pasted in the chat. Have you pasted it by mistake? Ask for a new one, and have the old one canceled.

> **Are they loose files, such as a CSV?** The shortcut goes in **Files**, with **New shortcut**, and a notebook reads them.

### 6. Who can read what is behind it

*Only to read*

It depends on which account opens the door at the back:

| How they read it | With which account | Who sees the data |
|---|---|---|
| A shortcut inside Fabric, from a notebook | The one of each person | Whoever has permission in both places |
| The same one, from SQL, as it comes | The one of the owner of the lakehouse, which is you | Whoever can use that SQL, even without permission in the original |
| A shortcut to a place outside | The one of the connection | Anybody who can get into your lakehouse |

In the last two, you give permission for what is yours, and they see what is behind it too. Think about it before you give access, as in [stage 6](#6-who-sees-what).

### 7. Mirror a whole database

*Only to read*

Here there is a copy, and Fabric makes it: it brings the database, and then each change, almost at once.

| Question | Answer |
|---|---|
| Which databases work? | Azure SQL, SQL Server, Azure Cosmos DB, PostgreSQL of Azure, Oracle, SAP, Snowflake and Google BigQuery, among others |
| How much does copying cost? | Nothing: it does not use your capacity |
| And keeping the copy? | Free up to 1 TB (a thousand gigabytes) for each unit of your capacity. With the smallest one, F2, it is 2 TB |
| And asking it questions? | The usual: each query uses your capacity |
| And if I pause the capacity? | It stops copying, and what is stored is charged |

The café does not need it: its data is two files. Do you? The steps change with each database, and something has to be changed in it. Show [the page of Microsoft](https://learn.microsoft.com/en-us/fabric/mirroring/overview) to the person who looks after it.

### 8. Have your own data go out to OneLake

*Only with an Eventhouse, or with a model that keeps its data*

OneLake is the disk of Fabric: you can point to what is there. Two things do not go out by themselves, and each one has its switch.

#### 1. A table of the Eventhouse

*You are in: Fabric*

1. Open the KQL database of [stage 5](#5-live-data), `coffee_sales_4_kql`.
2. Click the table `bronze_live_sales`, the one that keeps everything that arrives.
3. On the right, in **OneLake**, change **Availability** to **Enabled**.
4. Does **Apply to existing tables** come out? Check it, so that what was already there goes out too.
5. Click **Enable**.

**What to check:** in `web_store`, begin another shortcut, and choose `coffee_sales_4_kql` instead of the lakehouse. That table is in the list.

**Be careful:** turn it on for a table, and not for the whole database. While it is on, Fabric does not let anyone empty it, and Claude empties `silver_live_sales_rows` when you ask “do the live data again, from the beginning”, or if you change the key or a type in the plan. Is it on for all of them? Turn it off before, and turn it on after.

#### 2. The tables of a model

*You are in: Fabric*

The model of the café does not need it: it reads your tables where they are. This is for one that keeps the data inside, like almost all the ones of Power BI Desktop, and that is in a Fabric workspace.

1. In your workspace, open the three dots of the model, and **Settings**.
2. Open **OneLake integration**, set it to **On**, and click **Apply**.
3. Refresh the model. Until then, nothing goes out.

**What to check:** begin another shortcut, and choose the model: its tables are there. Its totals, the measures, are not.

### 9. The Real-Time hub

*You are in: Fabric*

What is happening right now has its own page, which already came up in [stage 7](#9-look-for-it-in-the-catalog). It is called the *Real-Time hub*.

1. In the bar on the left, click **Real-Time**.
2. Look at **Streaming data**, the first page.
3. In the column **Source item**, find `coffee_sales_5_events`: it is your Eventstream.

**What to check:** it is there, if you built the live part with an Eventstream. With files, there is nothing of yours, and that is fine.

| The page | What is there |
|---|---|
| **Streaming data** | The streams and the KQL tables that you can see |
| **Fabric events** | What happens in your items: a load ends, or a file arrives |
| **Azure events** | What happens in your files of Azure |
| **Rules** | The alerts that you have set. It is in preview |

### 10. Have it tell you

*You are in: Fabric*

The email of [stage 4](#11-ask-for-an-email-if-it-fails) only tells you if a load of the schedule fails. A rule also watches the ones that you run yourself, and tells you about what you choose. The piece is called **Activator**. Begin with something that you can try now: a load that ends well.

1. In the Real-Time hub, open **Fabric events**.
2. Put the mouse over **Job events**, and click **Set alert**.
3. In **Rule name**, the name of the rule, write `Load finished`.
4. In **Source**, click **Select source events**.
5. In **Event types**, leave only `Microsoft.Fabric.ItemJobSucceeded`: it has ended well.
6. Leave **By item**. Choose your workspace, Tests, and your pipeline, `coffee_sales_pipeline`.
7. Click **Next**, and **Save**.
8. In **Check**, choose **On each event**.
9. In **Select action**, choose **Send email**, and type your work email.
10. In **Save location**, choose Tests and **Create a new item**. Name it `coffee_alerts`.
11. Click **Create**, and **Done**.

**What to check:** open `coffee_sales_pipeline`, click **Run**, and wait for it to end. Does it ask you about `full`? Leave `false`. In a few minutes you get an email.

- **And if it fails?** Make another one like it, with `Microsoft.Fabric.ItemJobFailed`. It also goes off if the load is canceled.
- **Who can it write to?** Only to people of your organization.
- **Do you have to pay?** It uses a little of your capacity every hour, even if it never tells you anything. Stopping it is not enough: it uses capacity until you delete it.

> **Does it only know how to write emails?** It also writes in Teams, or starts a pipeline or a notebook. That way, a load begins when a file arrives.

### 11. Remove it, without deleting the original

*You are in: Fabric*

Before you delete each piece, read the window: it tells you [if it comes back or not](#17-what-comes-back-and-what-does-not).

1. In `web_store`, click the three dots of `products`, and **Delete**. The window has to talk about a **shortcut**. If it does, confirm.
2. Open `coffee_sales_data`, and in `silver` click `products`. The four are still there.
3. In your workspace, delete `store_test`, and then, `web_store`.
4. In the Real-Time hub, open **Rules**. In the three dots of `Load finished`, click **Delete**.
5. In your workspace, delete `coffee_alerts` too.
6. Did you turn on something in step 8? Turn it off in the same place.

**What to check:** ask in the chat “what does my gold table add up to?”. It is still 19,004.1: your project is the same.

### 12. What is still missing

*Only to read*

| This | What happens |
|---|---|
| Having Claude do it | The guide has no command for this |
| Taking it to Production | It does not travel. There you do it again, and you point to what is in Production |
| Deleting it with the project | No: Claude only deletes what it has created. Use [step 11](#11-remove-it-without-deleting-the-original) |
| Setting up mirroring | Here it is only explained |
| Seeing it work | The first things that I am going to try: the email of [step 10](#10-have-it-tell-you), and the table of [step 6](#6-who-can-read-what-is-behind-it) with another account |

### 13. The cheat sheet of data from outside

*Only to read*

| I want… | What I do |
|---|---|
| To read a table of another lakehouse | **New table shortcut**, in the three dots of `dbo` |
| To read files from outside | The same, and I choose in **External sources** |
| To have a whole database, always up to date | Mirroring, with the person who looks after that database |
| Fabric to tell me | **Set alert**. If I no longer want the rule, I delete it |

Remember two sentences:

- Deleting the shortcut deletes nothing. Deleting something inside it does.
- Before you share a lakehouse, look at where its shortcuts go.

And that is the end of the guide. You started with two files. Now you have a report that loads by itself, where each person sees what is theirs, and that opens with only one link. And now? Do it again with your own data, from [stage 3](#3-with-your-own-data). And if you get stuck, look at the [help](#help).

## Help

Look here for what you need. You do not have to read all of it.

### If something fails

First of all, ask Claude: “what happened?”. It reads the message, and tells you the reason and what you can do. If it does not know, the guide asks it to say so.

Or look for your case: [when you install](#when-you-install), [when you build or load](#when-you-build-or-load), [with a connection](#with-a-connection), [when you share the report](#when-you-share-the-report), [when you put it in order](#when-you-put-it-in-order), [with your versions](#with-your-versions), [when you take it to Production](#when-you-take-it-to-production), [when you make it better](#when-you-make-it-better) or [in a team](#in-a-team-with-git-or-with-buttons).

#### When you install

| You see | What to do |
|---|---|
| The terminal does not know `claude`, `git` or `python` | Close VS Code completely and open it again. If nothing changes, do [step 2](#2-install-what-you-are-missing) again |
| The terminal does not know `fab` | Paste `python -m pip install ms-fabric-cli`, and close and open VS Code |
| `Command 'git' not found`, or Claude says that Git is not there | Git is missing. Paste `winget install Git.Git` in the terminal, and close and open VS Code. Then do again what you were doing |
| You type `/` in the chat, and the commands of the guide are not there | The guide is not installed. [Install it](#5-install-the-guide-and-sign-in-to-fabric), and then close VS Code and open it |
| You type `/` in the chat, and `data-rules`, `save-versions`, `to-production`, `report-style`, `better-model` or `print-report` is not there | Your guide is not up to date. [Update it](#1-update-the-guide-and-open-a-new-chat), and open a new chat |
| `openpyxl` or `pyarrow` is missing | It is to read an Excel or a Parquet file. Claude gives you a line: paste it in the terminal |

#### When you build or load

| You see | What to do |
|---|---|
| Fabric does not accept your sign-in | Paste `fab auth login` in the terminal, and repeat the step |
| There is no connection to Fabric | Nothing is lost. When the network is back, ask for the same step again |
| The workspace has no capacity | Do you not have one? [Start the free trial](#1-start-the-free-trial-of-fabric). Do you already have it? Assign it to the workspace: open it, and click **Workspace settings**, at the top right. It is in **Workspace type** |
| `NOT FINISHED YET` | That is normal: Fabric is taking longer. Claude repeats the same step, and goes on from where it was |
| Claude stops, and talks about a `limit` | You have reached the limit of your Claude plan. You have not broken anything. Wait until the time that it says, and write: “check how the project is, and go on”. If it asks whether you want to pay for more, you can say no |
| The window was closed, or the computer was turned off, halfway through a step | Nothing is created twice. Write: “check how the project is, and go on” |
| You changed the report or the model in Fabric, and Claude stops | Nothing is lost. It asks whether you keep yours or it writes it again. If you changed a notebook, it keeps it and goes on: it asks only if it has to write it again |
| You changed the name of a piece in Fabric, and Claude stops | It looks for the pieces by their names. It tells you which one it had: [put it back in Fabric](#2-a-name-that-people-understand), and ask for the same step again |
| It does not find the table | Check the name. Claude tells you which ones there are |
| Last night's load failed | Ask Claude: “has the load of Coffee sales failed?”. It tells you why, and who can fix it. [It is nearly always one of four things](#12-if-it-fails-ask-why). If it fails many times in a row, Fabric turns the schedule off: when you have fixed it, tell Claude to turn it on again |
| Nothing has failed, and today's data is not in the report | Is your data in files? Fabric does not look for them on your computer: [upload the one from today](#10-give-it-a-schedule), and it goes in at night. If you do not want to wait, write: “a sales file has arrived”, and its path. Does it come from a connection? Ask: “what did the last load bring?” |
| The live data was cut off, or did not finish | Write: “catch up”. [It goes on from where it was](#15-if-it-stops-or-if-you-want-to-delete-it): nothing is repeated, and nothing is lost |
| With live data, a sale is missing from the total | It arrived late, and its window was already closed: it is in silver, and gold does not add it up. Or it came without a time, and it is set aside. [It is explained here](#9-a-sale-arrives-late) |

#### With a connection

| You see | What to do |
|---|---|
| Fabric cannot get in | Look for the connection where [you created it](#4-create-it-in-fabric). Open its **Settings**, click **Edit credentials** and sign in again |
| The query stops after a few minutes | Each query has about four minutes, and three if it goes through a gateway. Choose a smaller table, or tell Claude to bring in fewer rows, such as the ones from the last year |
| The capacity is full, or paused | Talk to whoever manages it, and try later |

#### When you share the report

| You see | What to do |
|---|---|
| You get a button that says Try free | Your account is a free one, and you need the Power BI trial. It costs nothing, and [it is explained here](#2-create-your-workspace) |
| Someone opens the report, and sees no data, or gets errors | Open it yourself. Does the same happen to you? The card is missing [a permission](#2-say-what-it-can-read). Do you see it fine? Check that they are still [in their role](#3-put-each-person-in-their-role), and that the model [uses your connection](#4-make-the-model-use-the-card), with the box for SSO unchecked. Is it the report of Production? Go over it there, because it has [its own card](#7-open-it-to-everyone-else) |
| Someone could see their data, and now they cannot | Somebody may have changed the model in Fabric. Or it was deleted, and made again: that way it comes back with nobody in its roles, and without your connection. In the three dots of the model, open **Security**. Is that person not in their role any more? Add them again. And in **Settings**, check that **Maps to** still shows your connection. Is it not there? [Choose it again](#4-make-the-model-use-the-card) |
| Someone sees everything, and they should not | Check that they are in their own role, and not in another one. And in your workspace, in **Manage access**, that they do not have the Admin, Member or Contributor key |
| Someone cannot even open it | Check that you [shared it](#5-share-the-report) with them, by their name or with their group. And their license: it is explained in that same step, in “Can you not share it?” |
| Fabric does not let you share it | Check your key to the workspace: it has to be the Admin or the Member one. And your Power BI license: [it is explained here](#5-share-the-report), in “Can you not share it?” |
| Every chart says that there is a problem with some fields, to you too | The card is missing a permission. [Go over both](#2-say-what-it-can-read): that it gets into the lakehouse, and that it reads the table. Are they there? Wait five minutes and, in the three dots of the model, click **Refresh now**. A permission can take up to two hours |
| A chart gives an error to one role, and not to the others | It uses a column that is closed to that role. [Make them another report](#3-make-another-report-for-the-counter), without it |
| You took a permission away from someone, and they still get in | It can take up to two hours. Still the same? They have another one: look at [both lists](#5-share-one-piece-not-the-workspace) |
| Claude says that it could not test the roles | They are in place, but they still have to be tested. You do it in Fabric, with [Test as role](#11-check-it-with-another-person), and before you share the report. It only works if the model already [uses the card](#4-make-the-model-use-the-card) |
| Claude says that a role does not see what the plan said | Do not share it yet. Maybe the data was loading at the same time: ask it to check again. Did somebody change the model in Fabric? It tells you, and asks if that change can go. First, it keeps a copy |
| In your warehouse, you suddenly see no rows | Nothing has been deleted: the [rule for the rows](#4-and-to-each-one-their-rows) filters you too. Your name is missing from the list, with “Everything” |

#### When you put it in order

| You see | What to do |
|---|---|
| A button in Fabric is missing, or grayed out | Most likely someone else runs that part, or it costs extra. See [who does each thing](#23-the-cheat-sheet) |
| Claude does not change the description of a piece | Someone wrote it in Fabric, and that one stays. Do you prefer the one from Claude? Say so |
| Something is not in the catalog | Is it a piece? [Check the filter](#9-look-for-it-in-the-catalog): the list starts with only the data, and the reports are not there. If it is still missing, you may not have permission. Is it the description of a report? It is not on its card: it comes with the search at the very top. Is it another description? It can take a few minutes: refresh the page. If it is still the same, ask Claude: “which pieces have no description?” |
| There is a report or a model that you did not make | In your personal workspace, the [Govern](#10-see-what-is-missing) tab creates them. The ones called `Usage Metrics` belong to the [usage metrics](#18-retire-a-report-and-delete-it-later). Leave them as they are |
| Your pipeline is not in Monitor | Change the time in **Time** or, on the usual page, in **Filter**. And click **Refresh** or **Reload** |
| You deleted a piece by mistake | A notebook, a lakehouse or a pipeline? Look in the [recycle bin](#17-what-comes-back-and-what-does-not): it is there for a few days. If you had shared the lakehouse, share it again. The pipeline comes back with its schedule and its email. The report? Ask Claude to build it again. The model? Ask for both, the model and the report. If you split it in [stage 6](#6-who-sees-what), do its steps in Fabric again: the roles come back with nobody in them. Was it in Production? Write “take it to production”: Claude sees what is missing, and tells you what to do. If it made you a new pipeline, set [its schedule and its email](#8-get-it-running-every-night) again |
| Someone cannot open an Excel file that came out of Fabric | It has a [label](#7-a-sign-not-a-lock) with encryption, and that person does not have permission. Ask whoever runs the labels at your company |

#### With your versions

| You see | What to do |
|---|---|
| It does not save, because it has seen a password, a key or an email address | It tells you the cell and the line. Take it out of there, and ask again. If it was a real one, first change it where it is used |
| You went back to another version, and the report says the same | It is normal: the code is back, and the data is not. Write: “run the full load again” |
| You left a notebook open in your browser when you went back, and Fabric warns you that another user has saved changes | Click **View changes**, and keep the **Saved version**. The other one would bring the change back. Next time, close the tab before you go back |
| Nothing has changed, and the number is different | It is not the code: it is the data. Ask: “what did the last load bring?” |
| It cannot go back to that version | Since then, something more than the code has changed. Claude tells you what, and which ones you can go back to |
| It was cut off while it was going back | Nothing is lost. Write: “go on”, and it finishes what was missing |
| It says that your folder already had a repository | You made it, or somebody did, with another program, and it does not touch it. Go on with it, or copy the project to another folder, without its `.git` folder |
| When it uploads, it says that the repository is public, or that it is not empty | It has not uploaded anything. Is it public? On GitHub, click **Settings**. At the very bottom, click **Change visibility** and **Change to private**. Is it not empty? Create another one, with no README and nothing else, and give it that address. Then ask again |
| When it uploads, the GitHub window does not open, or it says that you cannot get in | Did it upload? That is fine: your computer already knew your account. If not, check that the address is the one of your page. Is it? In the terminal, paste the line that Claude gives you, `git credential-manager github login`, and sign in with the account that created the repository. Then tell it “done” |

#### When you take it to Production

| You see | What to do |
|---|---|
| You took a change there, it is wrong, and people already see it | Do not fix it by hand in Production. [Go back in Tests](#21-go-back-to-the-last-good-version), look at it there, and take it to Production again |
| The pieces are fine, and the data in Production is not | Do not go back to any version: the data is not in them. [This is what to do](#22-if-it-is-a-table-fix-it-in-the-table): load it again or, if you cannot, fix the table |
| It was cut off halfway, or you closed the window | Nothing is done twice. Write: “take it to production”, and it goes on from where it was |
| Claude says that Tests is missing a step | Finish it in Tests first, and look at its report. Then write: “take it to production” |
| Claude builds nothing: both workspaces would write to the same place | Your result goes to a warehouse that you already had. Say where Production goes. The easiest: “to a new one” |
| Someone changed a piece in Production | If you take yours, that change is lost. Do you want it? Make it in Tests too. Is it fine to lose it? Tell Claude, and first it saves a copy |
| The totals of the two workspaces are not the same | Does one of them have a file that the other one does not? It is normal: [each workspace has its own data](#12-todays-file-arrives). If it is not that, write: “compare Tests and Production” |
| Claude warns you that something no longer runs by itself in Production | If a piece is written again, its schedule stays. It is lost if the piece is deleted and made anew, or if somebody removes it or turns it off. [Set it again](#8-get-it-running-every-night), and its email too |
| Claude says that Production reads Tests through a shortcut | The guide did not make it, and Claude does not touch it. Ask whoever made it what it is for, and to remove it from the lakehouse of Production |

#### When you make it better

| You see | What to do |
|---|---|
| You chose a style, and the report is still white and blue | Press the **F5** key. If it is still the same, tell Claude: “the report still has no style” |
| You chose an approach, and a KPI is not there | Your data does not have something. [Look at what it needs](#13-the-ten-approaches-one-by-one). Do you have it, with another name? Tell Claude what that column is called |
| A KPI says a strange number | Maybe a column is something else. Ask: “what have you understood from my columns?”, and correct it in your own words |
| Somebody opens the new report, and all the charts give an error | The card cannot read the new tables. [Give it permission](#8-if-others-are-going-to-see-it) |
| The sheet comes out blank | Click **View report**, at the top |
| With the list in place, somebody sees nothing | Their row in the list is missing, or their place in the role. [It takes both things](#6-somebody-comes-in-and-another-person-leaves). Are they from another company? [Look at their case](#7-check-it-before-you-share-it) |
| **Write DAX queries** is not there, or is grayed out | Look inside **Open**. If it is grayed out, it is a setting of your workspace. [It is explained here](#9-your-model-with-dax) |
| **Org app** is not there | It may be turned off in your company. [It is explained here](#2-build-the-app) |
| The report is slow | Do not touch anything yet. First, [measure which chart takes long](#4-measure-before-you-touch) |
| A shortcut has stopped working | Somebody may have deleted the original, or changed its name. [It is explained here](#2-if-somebody-deletes-the-original) |

#### In a team, with Git or with buttons

| You see | What to do |
|---|---|
| GitHub is grayed out | A setting in your organization is off. In [step 12](#12-fabric-and-git-for-teams) you have what to ask for, and who to ask |
| It asks you which side wins | There was something there already. Click **Cancel**, and choose another folder |
| **Commit** is grayed out | Someone saved before you. Click **Update all**, and try again |
| One day it stops syncing | Your token has probably expired. [Make another one](#13-connect-your-workspace-to-a-repository), and add it in **Source control**, in **Accounts** |
| In your new workspace, the load fails in bronze | Look at the [names of the two files](#15-a-workspace-for-each-person), and at the folder where they are |
| A report shows the numbers of another workspace | Its model reads from there: it has the address written in it, and travels with it. In your new workspace, [change it in the model](#15-a-workspace-for-each-person). In a deployment pipeline, with [a parameter and a rule](#15-the-trap-look-at-where-the-model-reads-from). Do you publish from Git? Look at the [two files](#17-publish-from-git-with-fabric-cicd): `PROD` has to be the same in both, and the codes, the ones of Tests |
| Your workspace is not in the list when you choose it for the deployment pipeline | Look at three things: that you are its admin, that it has a Fabric capacity, and that it is not in another deployment pipeline already |
| You added the rule, and everything is the same | It does nothing until the next trip. Send the model up again, and refresh it |
| A notebook in Production uses the folder of Tests | There you still have to [activate its value set](#16-the-variable-library). That choice does not travel |
| The trip fails in `azure/login` | Microsoft does not recognize your repository. [The name](#19-publish-and-look-at-where-it-reads-from) has to be the same, letter by letter |
| Fabric does not let you create a piece, and says that only so many items can be open at the same time | You have too many tabs open inside Fabric, in the row at the top. Close one, and try again |
| Fabric does not let you delete a workspace | It is in a deployment pipeline. Open it, and in the three dots of that stop, click **Unassign workspace** |

Still not working? [Tell me](https://github.com/LargoLujan/fabric-starter/issues), with the message that you see and without any of your data.

### What to say to Claude

Type `/` in the chat, and it shows you the ten commands of the guide:

| Command | What it is for |
|---|---|
| `/fabric-starter:new-project` | Starting a project |
| `/fabric-starter:new-data` | Loading only what is new |
| `/fabric-starter:table-care` | Giving it a schedule, looking after the tables and knowing what has failed |
| `/fabric-starter:live-data` | Seeing the data live |
| `/fabric-starter:data-rules` | Letting each person see their part, and saying what each piece is |
| `/fabric-starter:save-versions` | Saving versions, seeing what has changed and going back |
| `/fabric-starter:to-production` | Building Production, and taking each change there |
| `/fabric-starter:report-style` | Choosing what your report tells, and in which colors |
| `/fabric-starter:better-model` | Comparing one month with the one before, and seeing what part each thing is |
| `/fabric-starter:print-report` | Having a sheet to print, or a PDF |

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

#### Who sees what, and what each piece is

| You want to… | Write |
|---|---|
| Know how it is now | “who can see what?” |
| Let each person see their own part | “the kitchen, only food. The counter, only drinks. The accountants, everything” |
| Close a column to a role, and open it | “the counter should not see the sales”, and “the counter should see the sales again” |
| Get the five steps in Fabric, with their links | “give me the links to share it” |
| Remove the roles, [in the right order](#17-undo-it-in-the-right-order) | “remove the roles” |
| Know which pieces have no description | “which pieces have no description?” |
| Have Claude write them | “give each piece a description” |

#### Your versions

| You want to… | Write |
|---|---|
| Save how it is today | “save a version”, and its name |
| Know what has changed | “what has changed since the last version?” |
| See them all | “show me the history” |
| Go back to what worked | “go back to version 1, and run the full load again” |
| Have a copy somewhere else | “upload my versions to GitHub” |

#### Production

| You want to… | Write |
|---|---|
| Build it, or take a change there | “take it to production” |
| Load the data of the day | “today's file has arrived. Load it in Production”, and its path |
| Leave it uploaded for the night | “upload today's file to Production”, and its path |
| Be sure | “compare Tests and Production” |
| Let everyone else see it | “give me the links to share Production” |
| Have it load by itself | “I want Production to load by itself every night” |
| Go back, if it goes wrong | “in Tests, go back to the last good version, and run the full load again”. Look at it there, and then: “take it to production” |
| Fix the data, if the pieces are right. [Look at this first](#22-if-it-is-a-table-fix-it-in-the-table) | “in Production, run the full load again” |
| Delete it, and [nothing else](#change-it-or-delete-it) | “delete Production” |

#### What the report tells, and its colors

| You want to… | Write |
|---|---|
| Know which numbers come out of your data | “which approaches fit my data?” |
| Choose one | “the one for in-store sales” |
| Have a target | “I want to sell 250 a day” |
| Have a KPI that is not there | “add Average price, which is Sales divided by Units” |
| Go back to the usual page | “take the approach off” |
| See it in the twelve styles | “show me my report in the twelve styles”, and open `styles.html` |
| Choose a style | “use Forest green” |
| Use the colors of your brand | “with these colors: #1F5FA8 and #E07B26” |
| Use the ones of your logo | “take the colors from my logo”, and the name of the file |
| See it dark, or in another font | “make it dark”, and “use the font Georgia” |
| Have the same colors in another report | “give me the theme in a file” |
| Leave it without colors | “take the style off” |

#### The model that answers more

| You want to… | Write |
|---|---|
| Know what your model answers today | “what can my model answer?” |
| Compare with last month | “do I sell more than last month?” |
| See what part each thing is | “what part is each product?” |
| Have only one of the new totals | “only the previous month” |
| Know if the numbers are right | “check the star” |
| Load the new data into it, without a pipeline | “load the star again” |
| Have it follow a change in your project | “remake the star” |
| Let whoever looks choose how a chart is split | “let them choose: product, category or month” |

#### The report to print

| You want to… | Write |
|---|---|
| Have a sheet with your totals | “I want a sheet to print” |
| Get the PDF of a month | “give me the PDF of November, only the drinks” |
| Give it another shape | “put it on its side”, “a row for each month” or “do not separate it by category” |
| Add another total, or another question | “add the units”, and “ask about the product too” |
| Know if it adds up right | “does the sheet say the same as my model?” |
| Write it again | “I have changed my project: bring the sheet up to date” |

#### One rule for everybody

| You want to… | Write |
|---|---|
| Go from the roles to a list | “I want a list of people”, with `/fabric-starter:data-rules` |
| Give or take access | “I have changed the list” |
| Know if the list works | “does the list work?” |
| Know if there is another door open | “is it really closed?” |
| Not let them take the data to Excel | “do not let them export” |
| Go back to a role for each group | “I want to go back to the roles” |

#### Asking your data

| You want to… | Write |
|---|---|
| Have a query written for you | “write me in SQL how much I have sold each month of each category” |
| Understand a query before you run it | “explain this query to me, line by line”, and you paste it |
| Put it in another language | “put it in DAX, for my model” |
| Fix one that gives an error | “it gives me this error”, and you paste it. The error, and not the rows |

#### Use data from somewhere else

| You want to… | Write |
|---|---|
| Know if it is better to copy | “my customers are already in another lakehouse: do I copy them, or do I make a shortcut?” |
| Know if Production reads from Tests | “compare Tests and Production” |

### The words

In alphabetical order. The ones with a link are explained with an example.

| Word | What it is |
|---|---|
| [API](#an-api) | A service window where one program asks another for data |
| [App (org app)](#2-build-the-app) | A place with several reports, a menu and only one link. Like a store: people see the window, and not the storeroom |
| [Approach](#1-what-changes-and-what-does-not) | What a report tells: which numbers, with which charts, and in which order |
| [Audience](#3-an-audience-for-each-group) | Some people, and what is in their menu of the app. It says which pieces they see, and not which rows |
| [Badge (endorsement)](#5-the-three-badges) | A mark that says: this is the right one. Fabric calls it endorsement |
| [Best Practice Analyzer](#20-before-you-publish-have-someone-look-at-it) | It looks for bad habits in your model. Like a spell checker |
| [Branch and pull request](#15-a-workspace-for-each-person) | A separate copy, to try things without touching the good one. And asking someone to look at it, before you merge it. Like asking somebody to read a draft |
| [Bridge table](#10-when-both-sides-have-many) | One row for each pair, to join two tables when both sides have many |
| [Bronze, silver and gold](#2-the-three-layers-bronze-silver-and-gold) | The three layers: what arrives, the same but clean, and the answer added up. Also called the medallion architecture |
| [Build permission](#9-let-another-person-make-their-own-report) | It lets people make new reports with your model, without changing it. Like lending your kitchen: each person makes their own dish, and nobody touches your recipes |
| [Calculation group](#9-let-whoever-looks-choose) | A sum that works for all the totals, such as “the previous month”. It is written once |
| [Calendar of the model](#1-why-another-model-is-needed) | A table with one row for each day. With it, the model knows which month is the previous one |
| Capacity | The computing power that you have in Fabric. Like the power in your home |
| [Card (workspace identity)](#9-why-the-others-see-no-data) | The account of your workspace, which does not belong to any person. With it, the model reads the data for everyone else. Like the one that the waiter uses to go to the storeroom for you |
| [Checkpoint](#7-send-more-sales-and-catch-up) | The bookmark of the notebook, in the live data |
| [CI/CD](#1-what-travels-and-what-does-not) | Moving your changes from tests to production without breaking anything |
| [Color code](#1-what-changes-and-what-does-not) | Six letters or numbers that say one exact color, such as #6B4226. Like the reference on a can of paint |
| [Commit and history](#1-saved-games) | A saved version, and the list of all of them, in order. Commit is the word on the buttons of Fabric and GitHub |
| [Composite model](#9-a-model-with-tables-from-two-places) | It puts together tables that are read in different ways. Like a meal with your stew and a dessert from the store |
| [Conflict](#14-save-bring-and-undo) | Two people changed the same piece, and you have to choose one |
| [Connection](#2-create-the-connection-if-you-need-one) | An address and a way to sign in, saved in Fabric |
| [Contact and owner](#4-say-who-to-ask) | Who to ask about a report, and who created the piece |
| [Contrast](#8-do-not-trust-only-your-eyes) | How much the text stands out from what is behind it |
| [Copy job](#5-choose-how-to-bring-it-in) | A list of tables that are copied just as they are |
| CSV | A table saved as text. You can open it with Excel |
| [Database project (`.sqlproj`)](#16-the-other-files) | The blueprint of a database: which tables there are, and what they look like |
| [Dataflow Gen2](#5-choose-how-to-bring-it-in) | The Power Query of Excel, inside Fabric |
| [DAX](#2-ask-it-a-question-yourself) | The language that Power BI does its sums with |
| [Deployment pipeline](#14-with-buttons-the-deployment-pipeline) | It takes the pieces from one workspace to another, with buttons. Like a service elevator between two kitchens: each stop is a stage, and to send something up is to deploy it. It is not the pipeline that moves the data |
| [Dimension](#2-do-you-want-to-remember-how-it-was) | A table that describes things: products, customers, stores |
| [Direct Lake](#16-the-other-files) | The model reads your tables in Fabric, without copying them |
| [Domain, tag and task flow](#11-four-ways-to-keep-things-in-order) | Three ways to keep things in order. A group of workspaces, like a floor of a department store. A word to filter by, such as kitchen. And a drawing that you make yourself, with the steps of your project |
| [Dynamic rule (dynamic RLS)](#1-a-role-for-each-group-or-a-list) | The same rule for everybody: it sees who has come in, and looks in a list for what they can see. Like the person at the door with the guest list |
| [Event](#2-three-words-you-will-see) | Something that happened, with its time. Like a receipt |
| [Eventhouse](#3-the-three-ways-in) | A database made for events, which answers quickly |
| [Eventstream](#3-the-three-ways-in) | The front door for the events. It receives them one by one |
| Fabric CLI | The program of the terminal that talks to Fabric. You write it `fab` |
| [fabric-cicd](#17-publish-from-git-with-fabric-cicd) | A program that publishes in Fabric whatever is in a Git folder |
| [Fact table](#1-why-another-model-is-needed) | One row for each thing that happened, such as a sale. It is in the center of the star |
| [Fallback](#3-which-of-the-two-you-have-and-how-much-fits) | Going to DirectQuery when the other way is not possible. Like taking the stairs when the elevator does not work |
| [Federation (OIDC)](#19-publish-and-look-at-where-it-reads-from) | Two programs recognize each other, with no password |
| [Field parameter](#9-let-whoever-looks-choose) | It lets whoever looks choose how a chart is split |
| [Full load](#1-four-ways-to-write-to-a-table) | Bringing everything in each time. Like photocopying the whole book |
| [Gateway](#3-ask-if-you-need-a-gateway) | The program that lets the data of your company through to Fabric |
| [Git](#1-saved-games) | The program that keeps your versions, on your computer. Claude Code uses it to download this guide, too |
| [GitHub](#10-create-your-repository-on-github) | A website that keeps a copy of your versions. Like a safe outside your home |
| [GitHub Actions](#17-publish-from-git-with-fabric-cicd) | It runs commands on a computer at GitHub. With an [environment](#20-before-you-publish-have-someone-look-at-it), nothing goes through until someone says yes. In Azure DevOps it is called Azure Pipelines |
| [Governance](#7-order-and-trust) | Looking after the data: who can see it, where it comes from and which one is right |
| [GRANT, DENY and masking](#14-in-a-warehouse-permissions-with-sql) | The permissions of a warehouse, with SQL. GRANT gives, and DENY refuses. Masking covers a value without taking it away: like a store receipt, which only shows the last digits of your bank card |
| [ID](#6-two-matching-totals-are-not-enough) | The code of a workspace or of a piece, which never repeats. Like the address on an envelope |
| [Import and DirectQuery](#4-where-it-reads-the-data-from) | The other two ways that a model reads: with a copy, or asking each time |
| [Incremental load](#1-four-ways-to-write-to-a-table) | Bringing only what is new. Like photocopying the new page |
| [Incremental refresh](#7-reload-only-the-new-days) | An import model keeps the old data, and brings only the last days. In the tables it is called an incremental load |
| Item | What Fabric calls a piece: a notebook, a model, a report |
| [JSON](#2-send-each-sale-as-json) | A way of writing data: each name, with its value |
| Kafka and AMQP | Two other ways to send events to an Eventstream |
| [Key](#1-four-ways-to-write-to-a-table) | The column that never repeats. Like the license plate of a car |
| [Key to the workspace](#4-the-four-keys-to-the-workspace) | Admin, Member, Contributor or Viewer. It works for everything inside the workspace. Fabric calls it a role |
| [KPI](#1-what-changes-and-what-does-not) | A number that says if something is going well. Like a thermometer |
| [KQL](#12-look-at-the-queries-of-the-eventhouse) | The language for asking an Eventhouse questions |
| [Lakehouse](#1-four-words-you-will-see) | Where your files and your tables are kept. Like your fridge |
| [License](#1-five-ways-for-them-to-see-it) | What your account can do in Power BI. To share, it takes a paid one, such as Power BI Pro, or its free trial |
| [Lineage](#12-follow-the-drawing-lineage) and [impact analysis](#13-before-you-change-something-look-at-the-impact) | A drawing that connects each piece to the one that gives it the data. And the list of what depends on one, to look at before you change it |
| [Measure](#1-why-another-model-is-needed) | A total with a name, worked out when somebody looks |
| [Micro-batch](#2-three-words-you-will-see) | Taking together what has arrived. Like the bus |
| [Mirrored copy (mirroring)](#7-mirror-a-whole-database) | A copy of a whole database, which Fabric makes and keeps up to date without you. Like a mirror |
| [Monitor](#15-see-if-it-went-well-monitor) | The page of Fabric where you see what ran, and how it ended |
| [Notebook](#1-four-words-you-will-see) | A page of code that runs from top to bottom |
| [Object-level security (OLS)](#12-close-off-a-column) | It closes a column to one role. For that role, it is as if it did not exist |
| [OData](#none-of-these-i-want-to-practice-with-a-connection) | A standard way of asking for tables over the web |
| [OneLake and its catalog](#9-look-for-it-in-the-catalog) | The drive of Fabric, where the data is stored. Its catalog tells you what there is, and where. Like the one in a library |
| [OneLake availability](#1-a-table-of-the-eventhouse) | The switch that takes the tables of an Eventhouse out, to read them from somewhere else |
| [OneLake security](#13-share-only-some-tables) | Which tables and folders each person can read, through the door of the files |
| [Paginated report](#1-the-screen-and-the-sheet) | A report made for paper. Its table goes on in the next sheet, with its titles again |
| [Parameter and deployment rule](#15-the-trap-look-at-where-the-model-reads-from) | A blank with a name, which is filled in separately. And the note that says what to fill it in with when it gets to Production |
| [Parameter of a report](#5-choose-what-comes-out-on-it) | What a sheet asks before it opens, such as the dates |
| Parquet | A file that keeps a table in very little space. You cannot open it with Excel |
| [PBIP, PBIT and PBIDS](#16-the-other-files) | Three Power BI Desktop files. The project, opened up into text files: it is the right one for Git. The template: a report that is already built, with no data. And the address of the data, without the key |
| [Performance Analyzer](#4-measure-before-you-touch) | The clock of Power BI: it says which chart takes long, and in what |
| [Pipeline](#1-four-words-you-will-see) | The list of steps, with a single button |
| Power BI | The Microsoft program that makes the reports. It is inside Fabric |
| Power Query | The Excel tool to bring in and change data with buttons |
| Preview | Something that Microsoft is still testing. It can change |
| Python | The language that the guide is written in. You only have to install it |
| [Query](#1-which-language-for-each-place) | A written question, in SQL, in KQL or in DAX. The answer is a table |
| [Real-Time hub](#9-the-real-time-hub) | The page with everything that never stops arriving, and with what happens in your items. Like the board of a station |
| [Recycle bin](#17-what-comes-back-and-what-does-not) | It keeps some of the pieces that you delete, for a few days. Not a report: the delete window tells you |
| [Relationship](#1-why-another-model-is-needed) | The line that joins two tables of a model, by something that is in both |
| [Repository](#1-saved-games) | Your project folder, with all its versions inside. Its cover page is called README |
| [RESTORE](#22-if-it-is-a-table-fix-it-in-the-table) | The command that leaves a table as it was some other day |
| [Role in the model, or row-level security (RLS)](#6-tell-claude-who-looks-at-the-report) | A name and a filter: “Kitchen, only the food rows”. Each person sees only their own rows. Like the mailboxes in an apartment building. Are there many people? Then, a single role with a [dynamic rule](#13-one-rule-for-everybody), which looks in a table for what each one gets |
| [Rule that tells you (Activator)](#10-have-it-tell-you) | An email, or a load, that goes off when something happens. Like the timer of the oven |
| [SCD type 2](#2-do-you-want-to-remember-how-it-was) | Keeping the history: what is true now, and what was true before, with its dates |
| [Security group](#3-who-is-at-the-door-and-how-far-in-they-get) | A list of people. You change the list, and you touch nothing in Fabric |
| [Semantic model](#1-four-words-you-will-see) | Your formulas, each one with its name. If many reports use it, it is a [shared model](#16-the-other-files) |
| [Sensitivity label](#7-a-sign-not-a-lock) | It says how sensitive a piece is. It is a sign, not a lock. It comes from [Purview](#8-add-the-label), the Microsoft tool that protects a company's data, and it costs extra |
| [Service principal](#15-what-closes-each-door-and-your-case) | The account of an application, so that it gets in with its own, and not with yours |
| [Shortcut](#1-bring-your-gold-table-closer) | It leads to a table that is in another place, and does not copy it. Like the icons on your desktop |
| [Single sign-on (SSO)](#9-why-the-others-see-no-data) | The model reads the data with the account of whoever is looking |
| [Spark](#3-the-three-ways-in) | The engine of the notebooks |
| [SQL analytics endpoint](#2-open-a-sql-sheet) | The door of a lakehouse where you ask in SQL. Through it, the tables can only be read |
| [SQL](#6-say-where-the-result-goes) | The language for asking tables questions |
| [Star schema](#1-why-another-model-is-needed) | What happened, in the center. Around it, what you look at it by |
| [Streaming](#2-three-words-you-will-see) | Working on the events as they arrive. Like a conveyor belt that never stops |
| [Style](#1-what-changes-and-what-does-not) | How a report looks: the colors, the background and the font |
| [Subscription](#9-have-it-arrive-by-email) | An order to have a report arrive by email by itself. It has what the person who creates it can see |
| [Target](#1-what-changes-and-what-does-not) | The number from which you are happy. You set it |
| Tenant | Your company's space in Microsoft. If you work for two, you have two |
| Terminal | The window where you paste commands. Here, only to install |
| [Tests and Production](#1-what-travels-and-what-does-not) | Your two workspaces. In one, you change things, and look at them before anyone else. The other is the one that people use: only what you have already checked gets there |
| [Theme](#1-what-changes-and-what-does-not) | The file where Power BI keeps the colors and the font of a report. Like a uniform |
| [Token](#13-connect-your-workspace-to-a-repository) | A key for a program to get into a place. You treat it like a password |
| [Usage metrics](#18-retire-a-report-and-delete-it-later) | How many times a report was opened, over the last 30 days |
| [Variable library](#16-the-variable-library) | A piece of the workspace, with the values that change in each place. The ones of one place are a value set |
| [View, function and stored procedure](#7-save-it-with-a-name) | Three ways to save a query with a name: as it is, with a gap, or several in a row |
| [Warehouse](#6-say-where-the-result-goes) | A store of data, for people who ask questions in SQL. Like a library |
| [Watermark](#9-a-sale-arrives-late) | How far it has read. In live data, the time before which it no longer waits for anybody |
| [Window](#5-answer-its-questions) | A stretch of time that is added up on its own. Like counting the register every five minutes |
| [Workspace](#1-see-what-you-have) | The folder in Fabric where your project is |
| [XMLA](#16-the-other-files) | The service entrance of a model: other programs come in through it |

### Your data and your passwords

- **Passwords are typed in Fabric,** never in the chat. Did you type one by mistake? Change it.
- **Claude sees the names of the columns, their types, the counts and the totals.** In a file, the names are its first row. If something fails, it sees the message of the error too. The program does not show your rows, and the guide asks Claude not to read them. It is a rule, not a wall: do not open your files in VS Code or drag them to the chat.
- **When you split the report, Claude sees something more:** the values of the columns that you can split it by, such as Food and Drinks, and how many people get into your workspace. How many, and not who.
- **What you write in the chat, and what Claude reads, goes through Anthropic,** the company that makes it. That is why, if it is data from work, you should ask for permission first.
- **Your files go to your lakehouse,** in your Fabric. Anyone with access to your workspace can see that data. Of the ones that you load later on, a copy also stays in the folder of your project, on your computer.
- **Your versions have the code and the plan,** and not the data. They do not leave your computer until you ask to upload them. If you upload them, make the repository private: it shows the names of your tables, and your Windows user name too.
- **What you write on the web page of the guide** does not leave your browser, and it is deleted when you close the tab.

### What it costs, and what it uses

VS Code, Git, Python, the Fabric CLI and this guide are free. You pay for two things, and for one more if you share the report:

- **Claude.** A paid plan, or a Claude Console account. The Pro plan costs about 20 dollars a month, plus tax, in December 2026.
- **Fabric.** The free trial lasts 60 days. After that, what is not from Power BI stops opening, and it is kept for 14 more days. To go on you need a paid capacity, which your company usually provides.
- **Power BI, to share the report, or for the sheet that you print.** You need a paid license, such as Power BI Pro, or the free trial of Power BI. If your capacity is smaller than F64, whoever looks at it needs one too. The capacity of the free trial of Fabric can be F4 or F64.

> **Did a Power BI trial start by itself?** It happens with a free account, when you edit a report. It lasts 60 days, and it does not ask for a credit card. [This is how you end it](#2-create-your-workspace).

**Be careful:** a new paid capacity comes with *Capacity overage* turned on. What goes over is charged at three times the price, up to a limit. You can turn it off in its settings.

Each load uses capacity while it works. When it finishes, it does not. With Production, the data takes up twice the space. The loads do not have to run twice: [the schedule goes only in Production](#8-get-it-running-every-night). With live data, look at this:

| Piece | When it uses capacity |
|---|---|
| The notebook of the live data | While it is on, even if nothing arrives |
| An Eventstream | While sales come in, and for up to two hours after. While it is paused too, if your application goes on sending |
| An Eventhouse | While sales come in, or somebody asks. Then it stops by itself |

### Change it, or delete it

Your project is a folder on your computer, inside `fabric-projects`. It has `plan.json`, which is what you agreed, and `fabric`, with the files of each piece. Your [versions](#8-your-versions-with-git) are right there. And [Production](#9-from-tests-to-production) has its own folder next to it: the one of the café is `Coffee sales - production`.

**To change it,** tell Claude: another total, another way to see it or another chart. It changes the plan, and builds again only the steps that are needed. Do you have Production? Change it in Tests, and take it there.

**To delete it,** write “delete everything”. The guide asks Claude to show you the list first, and to wait for your yes. It deletes only the pieces that the project created: never your source, and never a table that was already there. Have you shared it? First, stop sharing it, [in the right order](#17-undo-it-in-the-right-order). Do you have Production? It goes first, and separately: “delete Production”.

**What is inside goes too.** If the project created a lakehouse, a warehouse, a SQL database or an Eventhouse, it is deleted whole, including anything that you put there. First, take out what you want to keep. And all of its reports go with the model, including the ones that you made.

**What you made yourself stays.** Claude did not create the card and its connection, the workspaces or the repository on GitHub. If you no longer want them, [remove them yourself](#2-remove-what-you-made-yourself). You delete the repository on its page on GitHub: in **Settings**, at the very bottom, in **Danger Zone**, click **Delete this repository**.

**Be careful:** do not delete the folder of the project yourself. It has the list of what Claude created, and your versions. Without it, Claude does not recognize its pieces, and you would have to delete them yourself in Fabric, one by one.

### What has been tested

**From start to finish, in Fabric:**

- The café, with the result in a lakehouse, in a warehouse and in a SQL database
- The sources on [this list](#4-what-i-have-tested-and-what-i-have-not)
- The loads of stage 4, with the second day of the café, and the schedule, which starts by itself. With silver, in all three ways: updated (merge), with rows added (append) and overwritten whole (overwrite). With gold, in two: overwritten whole and updated
- Table care: joining files (OPTIMIZE), deleting the old ones (VACUUM), and its schedule
- Asking how the loads went: when all of them had gone well, and when one had really failed
- Turning a schedule back on. I had turned mine off myself, by hand
- The three ways in of stage 5
- Stages 6 to 9, except for what each one says at the start
- Stages 10, 11, 13 and 14, except for what each one says at the start
- What can go wrong: a step left halfway, losing the network, and a piece that somebody changed in Fabric

With each source, the totals were the same in silver, in gold and in the model. What I have tested from stage 6 on was with version 1.6.1 of `fab`. And with 1.9.0, the latest one in December 2026, the main things: building a whole café, loading, saving a version, taking it to Production and deleting everything.

**Not tested yet:**

- The sheet to print (stage 12) and the app (stage 15), all of them. Of stages 16 and 17, almost all the buttons: the beginning of each one says which ones I have clicked
- Another person opening your report with their own account (stages 6 and 9). I have looked at it with mine, and with **Test as role**
- Adding a sensitivity label, and taking over the piece of someone who is gone (stage 7)
- Creating the account and the repository on GitHub, signing in there for the first time, working as a team with Git, and the other files of step 16 (stage 8)
- Publishing from Git (stage 9)
- How you stop sharing the report (stages 6 and 9)
- The model reading with the card, if your result is in a warehouse or in a SQL database (stages 6 and 9)
- The sources marked that way on [that same list](#4-what-i-have-tested-and-what-i-have-not)
- The loads of stage 4, if your data is a table in Fabric and you bring it in with a copy in a pipeline
- The loads of stage 4, if the result goes to a place that you already had: your lakehouse, your warehouse or your SQL database
- An application that sends sales with Kafka or with AMQP
- The live data with a notebook, if the result is in a warehouse. And the live data in any way, if it is in a SQL database

It works best with Sonnet or Opus. With Haiku, always start with the command `/fabric-starter:new-project`.

### If you are preparing for DP-700 or DP-600

They are two Microsoft exams about Fabric: DP-700, for the person who moves and prepares the data; DP-600, for the person who builds models and reports. This guide is not a course to pass them. It is a real project, and along the way you practice a good part of what they ask for:

| Stage | What you practice, in the words of the exam | DP-700 | DP-600 |
|---|---|---|---|
| 2 | Loading with PySpark, grouping and adding up, repeated or missing data, a pipeline, a semantic model | Yes | Yes |
| 3 | Creating a connection, choosing between a notebook, a pipeline, and a Dataflow, choosing where it is stored, joining tables | Yes | Yes |
| 4 | Full and incremental loads, dimensions that change, schedules, emails when something fails, table care, finding out why it fails | Yes | |
| 5 | Live data: Eventstream, Spark, KQL, windows, and data that arrives late | Yes | Only KQL |
| 6 | Permissions of the workspace and of each piece; by rows, columns, objects, and files; data masking; OneLake security | Yes | Yes |
| 7 | Sensitivity labels, endorsement, the OneLake catalog, impact analysis, audit logs, and workspace settings | Yes | Yes |
| 8 | Version control, database projects, `.pbip`, `.pbit`, and `.pbids` files, shared models, Direct Lake, and the XMLA endpoint | Yes | Yes |
| 9 | Deployment pipelines | Yes | Yes |
| 11 | A star schema, relationships, DAX with variables, calculation groups, field parameters, and choosing a storage mode | Only the star | Yes |
| 13 | Dynamic row-level security in a model, and who can export the data | | Yes |
| 14 | Selecting, filtering and aggregating data with the visual query editor, SQL, KQL and DAX; views, functions and stored procedures | Only SQL and KQL | Yes |
| 15 | A Power BI Desktop project (`.pbip`), pieces that are used again (`.pbit`, `.pbids` and shared models), and the permissions of each piece | | Yes |
| 16 | Storage modes, Direct Lake and its fallback, the performance of reports and of DAX, the large format, incremental refresh, composite models and bridge tables | | Yes |
| 17 | OneLake shortcuts, copying whole databases (mirroring), the OneLake integration of an Eventhouse and of a model, the Real-Time hub and Activator alerts | Yes | All of it, except the alerts |

**What they ask for and is not here:** tuning a warehouse or Spark in depth. Copying a whole database into Fabric (mirroring) and starting a load when something happens (event-based triggers) are explained in [stage 17](#17-data-from-somewhere-else-without-a-copy), but not built. From DP-600, composite models, bridge tables and the incremental refresh of a model are explained in [stage 16](#16-when-your-model-grows), but not built.

The whole list, always up to date, is Microsoft's: [DP-700](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-700) and [DP-600](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-600). I checked the version of October 19, 2026.

### What is coming

This is what comes next, and I am already working on it:

- **What is new, in Production.** The star, the sheet and the list of people, which now stay in Tests. And the app, which does not travel yet with the command of the guide.
