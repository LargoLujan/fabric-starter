# Fabric starter

[Español](README.es.md) · [![Tests](https://github.com/LargoLujan/fabric-starter/actions/workflows/tests.yml/badge.svg)](https://github.com/LargoLujan/fabric-starter/actions/workflows/tests.yml)

Build a small data project in Microsoft Fabric with Claude Code, from zero. Claude asks you a few questions, shows you a plan with every name, and builds it one step at a time. You say yes to each step and check it.

It works with your own data. If you have none, it brings the sales of a small café, which are invented.

**Read the step-by-step guide: [on the web](https://manuellujanvilchez.onrender.com/fabric-starter/) or [here on GitHub](guide/en.md)**

Already working with Fabric? The next step is [Claude Code for Microsoft Fabric](https://github.com/LargoLujan/claude-code-for-fabric): Claude in VS Code, with production protected.

<img src="images/flow-en.svg" width="860" alt="Claude asks a few questions and shows a plan. Then it builds bronze, silver, gold, the semantic model, the report and the pipeline, one step at a time: you say yes to each one, and each one shows its check.">

## What it asks

First, the language: English or Spanish. It proposes the one of your computer. And then:

1. Where is the data? A CSV or Excel file, a web address, a table that is already in Fabric, or anything behind a connection: a database, SharePoint, an API...
2. How do we bring it? With a notebook, or with a copy inside a pipeline.
3. What do you want to know? The totals, and by what to see them.
4. Where do we build it? The workspace.
5. Where do we leave the result? In a lakehouse, a warehouse or a SQL database. A new one, or one you already have.
6. What is it called? You see every name before anything exists, and you can change it.

For a table in Fabric, names, ids or the address of its page in the browser all work. If the table is in another schema, it tells you where.

<img src="images/conversation-en.svg" width="520" alt="A conversation: Claude asks where the data is, shows the plan with every name, builds bronze, shows that 371 rows came in and 371 arrived, and waits for a yes before silver.">

## Connections, step by step

A connection is the address of a source together with its sign-in, and Fabric keeps both. They are often what stops people at the beginning, so Claude goes through it with you:

<img src="images/connection-en.svg" width="860" alt="Connections step by step: Claude looks for yours, asks Fabric what the type needs, creates it if it has no password or gives you the steps if it does, and you choose the tables.">

1. It looks for the ones you already have.
2. If there is none, it asks Fabric what that type needs (there are more than 300), and explains each field.
3. If the source needs no sign-in, it creates the connection. If it does, it gives you the steps and you write the password in Fabric, never in the chat.
4. It shows you the tables behind it, and you choose.

You have no source to practise with? There is a public one, without a password, and Claude knows its address.

It opens these by itself: SQL Server, Azure SQL and SQL database in Fabric, PostgreSQL, MySQL, Oracle, OData, web (CSV, Excel, JSON), SharePoint, Azure Blob and Data Lake, lakehouse and warehouse. For the others, Claude writes the query and shows it to you. What I have tried from beginning to end is SQL database with my own account, OData and web. The others use the same path, but I have not had one to try: if one fails, [open an issue](https://github.com/LargoLujan/fabric-starter/issues).

## What you get

| Step | What it is |
|---|---|
| Bronze | The data as it came |
| Silver | The same data, clean: no repeated rows, and each column with its type |
| Gold | One small table with the answer, in the place you chose |
| Semantic model | Names for the totals, for Power BI |
| Report | One page with the totals and their charts |
| Pipeline | All of it again with one button |

Each step shows its own check: how many rows came in, how many went out and why, and whether the totals are the same from one layer to the next. With files, also the same as the ones worked out on your computer, without Fabric.

## Before you start

- A workspace in Fabric with capacity. The free trial works.
- [Claude Code](https://code.claude.com/docs).
- Python 3.10 or newer, and the Fabric CLI: `pip install ms-fabric-cli`, and then `fab auth login`.

## Install it

Inside Claude Code:

```
/plugin marketplace add LargoLujan/fabric-starter
/plugin install fabric-starter@fabric-starter
```

Then, from any folder:

```
/fabric-starter:new-project
```

That is the sure way. You can also just say "guide me to build something in Fabric", but the smallest models do not always notice it. The first time, Claude Code asks for permission to run the script: you can allow it for the whole session.

## Good to know

- Nothing is created until you say yes to the plan.
- It never touches an item it did not create. To delete the project, ask Claude: it shows you the list first.
- In a lakehouse, a warehouse or a database that you already had, it only adds its table. If there is already one with that name, it stops.
- It does not ask for passwords, and it does not create schedules or gateways. For a server inside your company, somebody has to have installed the gateway.
- To look behind a connection it creates a notebook in your workspace, runs it and deletes it. It uses a part of Fabric that is still in preview, and each query has about four minutes.
- It is for learning and for small projects: files up to 100 MB, and each run loads everything again.
- The button of the pipeline reads the files that are already uploaded. If you have a new one, ask Claude to upload it first.
- Claude sees the names of your columns, the types and the counts. The script does not print your rows.

Your project is a folder with `plan.json`, which is what you agreed, and `fabric/`, the files of each piece. You can change them and ask for that step again.

## For more

Microsoft has the complete version: [skills-for-fabric](https://github.com/microsoft/skills-for-fabric), with many more workloads. This one is the door.

MIT license, except the pixel art and the pixel font in `site/public`, which come from the author's website. Independent project, not affiliated with Microsoft or Anthropic.
