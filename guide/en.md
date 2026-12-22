# Your first project in Microsoft Fabric, step by step

Go from a source to a Power BI report, through bronze, silver and gold, with Claude Code at your side. Claude builds each piece, and you say yes to each step and check it. For people who are starting with Fabric.

When your first project works and you want to use Claude Code on Fabric at work, with production protected, the next guide is [Claude Code for Microsoft Fabric](https://manuellujanvilchez.onrender.com/claude-code-fabric/).

## Before you start

You need:

- A Fabric workspace with capacity. The [free trial](https://learn.microsoft.com/fabric/fundamentals/fabric-trial) works.
- A paid Claude plan or a Claude Console account. The free plan does not include Claude Code.
- If you use data from work, permission from your company. Claude sees the names of your columns and the counts, not your rows. To practise, the guide brings its own data.

## 1. Install the tools

In PowerShell on Windows:

```powershell
winget install Python.Python.3.12
irm https://claude.ai/install.ps1 | iex
```

Close the terminal, open a new one, and install the Fabric CLI. The second command opens the browser so that you sign in with your Fabric account:

```powershell
pip install ms-fabric-cli
fab auth login
```

| Tool | What it does here |
|---|---|
| Claude Code | Talks with you and runs each step |
| Python | Runs the script of the guide |
| Fabric CLI (`fab`) | Creates, runs and deletes the items in your workspace |

## 2. Install the guide

Open Claude Code in any folder, with `claude`, and write:

```
/plugin marketplace add LargoLujan/fabric-starter
/plugin install fabric-starter@fabric-starter
```

Then start it:

```
/fabric-starter:new-project
```

The first time, Claude Code asks for permission to run the script. You can allow it for the whole session. Your project is a new folder inside the one where you are.

## 3. Answer six questions

First, the language: English or Spanish. It proposes the one of your computer. Then, one at a time, with buttons:

| Question | What it means |
|---|---|
| Where is the data? | A CSV or Excel file, a web address, a table in Fabric, a connection, or the example: the sales of a small café, invented |
| How do we bring it? | With a notebook, a Copy job, a copy inside a pipeline or a Dataflow Gen2. It offers the ones that fit your source, and recommends one |
| What do you want to know? | The totals, and by what to see them: a date, and one or two groups |
| Where do we build it? | The workspace |
| Where do we leave the result? | The table with the answer, the one that Power BI reads |
| What is it called? | The name of the project. Every piece takes its name from it |

For a table in Fabric, names, ids or the address of its page in the browser all work.

The four ways of bringing the data leave the same rows in bronze. What changes is how you work with them:

| | When to choose it | From where, in this guide |
|---|---|---|
| Notebook | You want to read and change the code, the source is an API, or later you want to load only what is new | Everything |
| Copy job | You want the tables of a database as they are, without code | SQL databases |
| Copy in a pipeline | You already work with pipelines, or you have files and do not want code | Files, tables in Fabric and SQL databases |
| Dataflow Gen2 | You know Power Query from Excel or Power BI, or you do not want code | Any connection |

The Copy job and the Dataflow Gen2 need one more connection, with your sign-in. Claude gives you the steps, and you create it once.

![A conversation: Claude asks where the data is, shows the plan with every name, builds bronze, shows that 371 rows came in and 371 arrived, and waits for a yes before silver.](../images/conversation-en.svg)

## 4. Read the plan

Before anything exists, Claude shows you a table with every step and every name: the lakehouse, the notebooks, the tables, the model, the report and the pipeline. You can change any name.

It may ask you one more thing: which column never repeats, such as the number of an order. With it, silver keeps one row for each value. If you are not sure, say none: then it only removes rows that are the same in every column.

**Nothing is created until you say yes to the plan.**

## 5. Bronze, silver and gold

These are the three layers of the medallion architecture. Each step stops, shows its check and waits for your yes.

| Layer | What it does | What to check |
|---|---|---|
| Bronze | Brings the data as it came | The rows in the source and in bronze are the same |
| Silver | Removes repeated and empty rows, and gives each column its type | Rows read, minus the ones removed, equals rows saved |
| Gold | Adds up the totals by what you chose | The totals are the same in silver and in gold |

Each step gives you a link. In the lakehouse, open **Tables**, then the schema, and then the table.

![Claude asks a few questions and shows a plan. Then it builds bronze, silver, gold, the semantic model, the report and the pipeline, one step at a time: you say yes to each one, and each one shows its check.](../images/flow-en.svg)

## 6. Model, report and pipeline

- **Semantic model.** It gives a name to each total, for Power BI. Check: the totals in the model are the same as in gold.
- **Report.** One page with the totals at the top and a chart for each thing you chose. Check: the big numbers are the ones of the model, with two decimals when they have them.
- **Pipeline.** All the steps again, with one button. Check: in its last run, every box is green.

The pipeline has no schedule: it runs when you start it. When new data arrives, press **Run**, and the report shows the new numbers.

## 7. Use a connection

A connection is the address of a source together with its sign-in. Fabric keeps both, and that is how it reads a database, SharePoint or an API. This is where many people get stuck, so Claude goes through it with you:

1. It looks for the connections you already have.
2. If there is none, it asks Fabric what that type needs, and explains each field.
3. If the source needs no password, Claude creates the connection. If it does, it gives you the steps, and you write the password in Fabric: in the gear at the top on the right, **Manage connections and gateways**.
4. It shows you the tables behind the connection, and you choose.

![Connections step by step: Claude looks for yours, asks Fabric what the type needs, creates it if it has no password or gives you the steps if it does, and you choose the tables.](../images/connection-en.svg)

To practise, ask for the public source. It is a small shop with orders, customers and products, and it needs no password.

> Never write a password in the chat. If you do by mistake, change it.

## 8. Choose where the result goes

| Place | For whom |
|---|---|
| The same lakehouse | The simplest: nothing else to look after |
| A warehouse | For people who work with SQL |
| A SQL database | For when an application will read it or write in it too |

It can be a new one, or one that you already have in that workspace. In one that you already have, it only adds its own table, and if there is already one with that name, it stops.

## 9. Change it, or delete it

Your project is a folder with `plan.json`, which is what you agreed, and `fabric/`, the files of each piece. Ask Claude for another total or another way to see it, and it builds that step again.

To delete the project, ask Claude. It shows you the list first, and it only deletes what it created: never a source, and never a table that was already there.

## When something fails

| You see | What to do |
|---|---|
| You are not signed in to Fabric | Run `fab auth login` |
| The workspace has no capacity | Start the free trial, or assign a capacity in the settings of the workspace |
| There is no table with that name | It tells you where there is one with that name, or which ones there are |
| A connection with a sign-in fails | Sign in again in Fabric: **Manage connections and gateways**, the connection, **Edit credentials** |
| A query of a connection stops after a few minutes | Each query has about four minutes. Choose fewer tables, or a smaller one |

## What has been tested

From beginning to end, in a real workspace: the example in a lakehouse, a warehouse and a SQL database, new and existing ones; the public source through a connection to a new warehouse; a SQL database with a Microsoft account; a CSV on the web through a connection; and a table that was already in Fabric. In each one, the totals were the same in every layer and in the model.

Not tested yet: a user and a password against a real database, gateways, SharePoint, Oracle and Snowflake. If one of them fails, [open an issue](https://github.com/LargoLujan/fabric-starter/issues).

It works best with Sonnet or Opus. With Haiku, start it with `/fabric-starter:new-project`.
