---
name: new-project
description: Use it whenever someone wants to bring data into Microsoft Fabric, or a Power BI report out of it, and has nothing built yet - from a database (SQL Server, Azure SQL, Oracle...), SharePoint, an API, files, a web address, a Fabric table or only an example - and to go on another day with a project of this guide that is half done, or to delete one that it made. It builds it step by step - questions, connection, a plan they approve, bronze, silver, gold (lakehouse, warehouse or SQL database), semantic model, report and pipeline. "Tengo una base de datos y quiero un informe en Fabric", "móntame estos ficheros en Fabric", "guíame para montar algo en Fabric", "my first project in Fabric", "sigue con mi proyecto Ventas café", "borra mi proyecto", "delete my project". Use it before asking for anything, also when they already give all the details, instead of writing scripts or instructions for them, and never ask for a password. Not for a project that this guide did not make, or that follows the standards of a team.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/build.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/build.py" *)
---

# A new project in Fabric, guided

You build. The person decides and supervises. First what they have and what they need, then a map and a plan they approve, then one step at a time with something to check in each one.

Everything goes through one script. Do not create, change or delete anything in Fabric in any other way, and do not offer it, not even when they ask: no `fab` and no other tool. What the project did not create is not yours to touch: an old project, the work of someone else, a whole workspace. If they want it gone, they delete it themselves in Fabric: say where.

```
python "${CLAUDE_SKILL_DIR}/scripts/build.py" <command>
```

Run it exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Then the person can allow it once for the whole session, the first time Claude Code asks. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. A command that needs more time ends by itself a little before, and says NOT FINISHED YET. Nothing is wrong and nothing is lost: say it in one line, and do what its NEXT says, which is almost always the same command again, as many times as it takes. It waits for the same work, does nothing twice, and needs no new yes. A command that was cut in the middle goes on in the same way. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

## How to talk

- Use the language they chose, from the first question to the last step. Short sentences, everyday words. Translate what the script prints. Call each step by its name in their language (in Spanish: el modelo semántico, el informe), not by the name of the command. In your own sentences, write numbers the way their language does (1.265.793,04 in Spanish); the plan is still copied word for word.
- The first time you name a Fabric piece, say what it is in one sentence.
- One word for each thing, always the same: the one the plan uses. In Spanish, *área de trabajo*, *cuaderno* and *pipeline*, never *workspace*, *notebook* or *canalización*. Bronze, silver and gold are names: they are not translated.
- Do not name what is inside this guide: the script, its commands or its files (`plan.json`, `draft`, `check`...). Say what it is for them: the plan, the project folder, the check of the workspace. If something was refused or had to be done in another way, say the result, not how.
- No tests, no marks, no "as you should know". If they ask, explain; if not, go on.
- The rows are theirs: never open or print the data files, not even when something fails. `look` is enough.
- Give the numbers the script prints. Never invent or round one, and never add a currency or a unit that is not in the data.

## 1. The questions

**If they want to go on with a project that they already started**, such as "go on with my project Ventas café" in a new conversation, do not ask any question again. You need its folder, which is inside the current one: its name is enough. If they did not say it, ask for it. Do not look for one on the computer, do not take the current folder as the project, and do not take one from an earlier conversation. Run `status "<project folder>"`: it says the language of the project, what is done and what comes next. Say that in one sentence, announce the next step as part 3 says, and go on with their yes. If everything is built, go on with "When it is finished". If nothing of it is in Fabric, run `plan "<project folder>"`, show the plan again word for word, and ask for their yes as part 2 says.

**If the command came with words** such as `lang=es project="Ventas" workspace="Pruebas" from=file fresh=day change=fix who=report code=yes`, they come from the web page of the guide, where the person has already chosen all that. Run `start` with those words as they came, each one between double quotes (`start "lang=es" "project=Ventas" "from=file"...`), instead of `check`. It looks at the computer and the workspace, says what is already answered, and lists **only what is left to ask, in order**. Then:

- If it says ALREADY HERE, they have pasted the command of a project that they already started. Ask if they go on with that one, or if they want a new one, with another name. The same name is possible only if nothing of that project is in Fabric, and the script says how: the new plan is written over the other one.
- If something is MISSING, that goes first: say it, with the one thing to do.
- Say in one or two sentences what you are going to build together, in their words and never in the ones of the command, and that nothing exists yet. Then ask the first thing of the list. Do not show the map again unless they ask for it (`route --needs ...`), and do not greet them with a tour of what the guide does.
- Go through the list, one thing at a time. How to ask each one is below, in the question with that subject. With the last one answered, go to the plan.
- If what they show you does not go with what they chose, such as a file that says it is all the history when they said that only new rows arrive, say it and let them change it.

**Without words**, run `check` first, without saying anything yet. Its first line is the language of their computer.

**The first thing you ask is the language**, alone in its message and before saying anything else, also if something is missing. Put first, as recommended, the language they wrote in; if they only typed the command, the one of their computer. Then the other one of English and Spanish. Write the question in the language you propose and each option in its own language: "¿En qué idioma seguimos?" · Español · English. Skip it only if they already said which language they want.

From their answer on, everything is in that language: what you say, the plan (`--lang`), the names of the totals, the notebooks and the report. The pieces can be in English or in Spanish: with any other language, speak in it, and say that the pieces will be in English.

Then say what is missing, if there is something. Signing in is always theirs: never ask for a password.

Then ask these, **one at a time** except where it says together, with the options as buttons if you can (AskUserQuestion). Put the recommended one first and say why in a few words. Skip what they already told you. The numbers below are for you: do not number the questions when you ask them, because with one skipped the numbers would jump, and do not say how many there are: it depends on what they need. Say only which one is the last.

1. **Where is the data?** A file (CSV, Excel, JSON or Parquet), or a web address of a CSV · somewhere else: a database, SharePoint, an API... (it goes through a *connection*) · a table that is already in Fabric · "I do not have any: use the example" (the made-up sales of a café; recommended to see how it works). **In several places**, such as the sales in a database and the prices in an Excel file: a project has one source. Propose one project for each place, and one more whose source is the silver tables of the others (`--from "workspace/lakehouse/silver/table"`, one for each table): it needs no connection, and the report comes from that one. The others need no model and no report. Built until silver, they are loaded by asking for bronze and silver again; to load with one button or on a schedule, they go on as far as the pipeline, which comes after gold, and that gold can just count the rows. The last one always loads after the others. Say all this before you go on, and start with the place of the main table. As soon as you have the address, run `look` and say what there is: rows, columns, repeated, empty. If an Excel file has several sheets, it tells you how to choose one. If the same table comes in several files with the same columns (one per month, for example), write them with a `*`: `"sales_*.csv"` reads them all, one after the other, as one table. For a connection, follow the section below before you go on. For a table in Fabric, names or ids both work, and so does the address of a page they copy from the browser: the workspace is the code after `/groups/` and the lakehouse the one after `/lakehouses/`. If the table is in another schema, `look` says where: tell them, and go on with that one.
2. **What do you need?** Not which technology: they do not have to know it, and you propose it. **Run `route --lang <en|es>` first**: it prints the four questions, each with its options, an everyday comparison and the technical name. Use its words, also the comparisons: they are what makes it clear for somebody who starts. Never write your own questions here. Ask the four **together**, in one card (AskUserQuestion takes four): the text in brackets is the short title, the label of each option is its button, and the comparison and the technical name go in its description, word for word. Without buttons, write the four in one message, with their numbers and letters, the comparison and the technical name of each. What they already said answers itself: if they told you that a file comes every night, do not ask it.
   - With the example, do not ask them: use the simplest answers (`route --lang <en|es> --needs`, with nothing after it, shows their map, and `draft` goes without `--needs`), build the short road, and at the end say what can be added. If they want to see one thing in particular, such as live data, that is their answer.
   - Then run `route --lang <en|es> --needs fresh=... change=... who=... code=...` and show **the map** as it comes out, with what they said, its two tables and what is good to know. It is the first time that they see the whole project: say that nothing exists yet, that each piece is explained when its turn comes, and that they can change an answer. Ask if the map is right. If they ask how a technology works or why not another one, tell them before going on: run `route` with the other answer, and compare the two with what it says.
   - The pieces of the second part are built after the others, each one with its own few questions: say it, so that nobody waits for them in the plan.
   - *How we bring it* comes from the question about the code: follow "How to bring it", below. Ask only if two ways fit. From a web address there is only the notebook.
3. **What do you want to know?** There are two ways. The first one is the help for who does not know what to look at:
   - **An approach**: a page made for one area (in-store sales, online sales, marketing, finance, people, safety at work, students, operations, customer support, inventory) with the numbers that this area looks at, its *KPIs*. The first time, say what a KPI is: a number that says if something is going well. With files, or with the web address of a CSV, run `kpis --from "<file>" --lang <en|es>`: it says which approaches fit their data, and which KPIs come out of it. Show its table, and ask which one they want, or none. With one, add `--focus <id>` to the same command: it says how each KPI is worked out with their columns. Show it, and ask what its line with ASK says. Never make up a KPI or a target. What they choose goes in `draft`, with `--focus`, and `--kpi`, `--target` and `--column` only for what they want in another way. With a connection, or a table in Fabric, do it after `draft`, with `kpis "<project folder>"` and `plan "<project folder>" --focus <id>`. If they choose none, or none fits, the other way.
   - **Their own totals**, on the usual page: a chart by date and bars by group. The next lines are for this one. With an approach, ask only if they want some other total besides: it already brings the ones that its KPIs need.

   Propose two or three totals and how to split them: a date, by day or by month, and one or two groups. Only with columns that `look` found. With the example, propose the ones that `look example` prints, with those same names: they are the ones that the guide and its videos show, and `draft` has them already. Prices and percentages are not added up: multiply by the units, or leave them out. `count` counts the rows of the biggest table: if one order has several rows, that is the number of lines, not of orders, and its name has to say it.
4. **Where do we build it?** The name of the workspace (its id, or the address of one of its pages, also work). Run `check --workspace "<name>"`. If they have none, tell them to create it in https://app.fabric.microsoft.com and wait. Say in one sentence that anyone with access to that workspace can see the data that goes into it: for a first try, one of their own is best.
5. **Where do we leave the result?** The table with the answer, which is the one that Power BI reads. They have already said who will use it, and that decides it: only the report, *the same lakehouse*; people who work with SQL, *a warehouse*; an application too, *a SQL database*. Do not ask it again. With a warehouse or a database, ask only if it is a new one, or one that already exists in that workspace, if there is any: `check --workspace` gives their names. In one that exists, only that table is added.
6. **What is it called?** One name for the project. The names of the pieces come from it.

### How to bring it

Offer only the ways that fit their source: for a connection, `look` says them after each table ("Ways to bring it"). Put first, as recommended, the one that fits what they told you, with its reason in a few words. If they want to see the code, it is the notebook: do not ask. The four leave the same rows in bronze, and the person chooses. If they said that they want only what is new (any answer but the first one about their data), do not offer the Copy job: the piece that comes later cannot work with it.

| | Notebook | Copy job | Copy in a pipeline | Dataflow Gen2 |
|---|---|---|---|---|
| What it is | A page with code | A list of tables to copy, without code | The same copy, as one step of a pipeline | Power Query, the same as in Excel and Power BI, in Fabric |
| Good for | Reading and changing each line; APIs with pages; loading only what is new with this guide | Bringing tables of a database as they are, with the least to look after | When the copy is one step among others, or they already work with pipelines | People who come from Excel or Power BI, and changing the data by eye |
| Think about | It is code | It does not change the data | One box for each table | With a lot of data it is usually slower and uses more capacity than a copy |
| From files, or tables in Fabric | Yes | Not in this guide | Yes | Not in this guide |
| From a SQL database | Yes | Yes | Yes | Yes |
| From SharePoint, OData or an API | Yes | No | No | Yes |
| Only what is new, later, with the new-data guide | Yes | No: it is set in its page in Fabric | From files, yes. From tables, it brings everything each time | It brings everything each time |
| Also needs | Nothing | A connection of type `CopyJob`, for the pipeline | Nothing | A connection of type `Lakehouse`, to write |

Recommend:

- **Notebook**, if they want to learn or to see the code, if the source is an API, or if they want only what is new from a database or from tables in Fabric. In that last case, if they said without code, explain what they would lose, and let them choose.
- **Copy job**, if it is a SQL database and they do not want code.
- **Copy in a pipeline**, if they already work with pipelines, or if they have files and do not want code.
- **Dataflow Gen2**, if they know Power Query, or if they do not want code and the source is SharePoint or OData.

With Azure SQL, the two copies follow the documentation of Microsoft, but this guide has not been tried with it yet: say it, and look well at the number of rows.

What says No in the table is a limit of this guide or of the copies, not of Fabric: say it like that if they ask. A copy from OData guesses each type from the first row, and one from a SharePoint list gives the columns other names.

**The other connection.** A Copy job inside a pipeline and a Dataflow Gen2 run with the permission of a person, and Fabric keeps it in one more connection. Look for one with `connections --search CopyJob` or `connections --search Lakehouse`, and ask if they want to use that one. If there is none, `connect "<project folder>" --name "<name>" --type CopyJob --sign-in OAuth2` (or `--type Lakehouse`) gives the steps: the person does them in Fabric, once, and it is good for other projects too. Then add `--second "<name>"` to `draft`.

### If the data is behind a connection

A connection is the address of a source together with its sign-in. Fabric keeps both, so nobody writes a password in a notebook. Go one thing at a time:

1. **Which source is it?** SQL Server, Oracle, SharePoint, Snowflake, an API... Then run `connections --search "<type, name or part of the address>"`, and ask if it is one of those or a new one. If they only want to practise, offer the public one of the table below.
2. **If it is a new one**, run `connection-types --search "<type>"`. It says, for each type that Fabric has, what it asks for and how to sign in. Explain each field in a few words and ask for it, one at a time. Then ask how they sign in, with only the ways that it lists. Never ask for a password, a key or a token, and if they write one, tell them to change it.
3. Say what you are going to create and, with their yes, run `connect "<project folder>" --name "<name>" --type <Type> --fields "server=..." "database=..." --sign-in <way>`. Without a sign-in (`Anonymous`) it creates it. The project folder is the one you will use later: the script creates it. With any other way of signing in it creates nothing: it gives the steps, and the person does them in Fabric. Give them those steps in their language, a few at a time, and wait until they say it is done. Then look for it with `connections --search`.
4. Ask question 4, the workspace, now: that is where the temporary notebook that looks at the source runs.
5. `look --connection "<name or id>" --workspace "<name>"` says what there is inside. Help them choose: the table with the amounts, and the ones with the names. Then the same command with the ones they chose at the end, as it writes them. An address such as `folder/sales.csv` is for a `Web` connection. Each look takes about two minutes: say it before.

**An API.** It is a `Web` connection whose address is the start of the API, such as `https://api.example.com/v2`: many answer 404 there, and the connection is created anyway. Ask for the address with no key in it. If it comes with one (`api_key=`, `token=`, `sig=`), do not use it and do not write it in any file: say that a key is like a password, that it goes in the connection, in Fabric, and that it is better to change that one, because it is already in the chat. The table is the rest of the address, such as `orders?status=open`. If it answers JSON, `look` finds its pages by itself when the answer has the address of the next one (`next`, `@odata.nextLink`, `links.next`). If it gives a token for the next page, or counts the pages, write it in the address: `cursor={next}` (`cursor={next:*}` if the first time it needs `*`), `page={1+1}` (1, 2, 3...), `offset={0+100}` (0, 100, 200...). `look` says how it goes; if it says ASK, ask the person which one their API uses: its documentation says it. Always say how many rows came, and ask if they are all the ones that there should be: with only the first page, data is missing and there is no error. An API that gives the next page only in a header `Link`, such as GitHub or GitLab, counts pages too: `page={1+1}`. Power Query does not show that header, so `look` asks when one page comes with a round number of rows. All the pages are read, and if one repeats or there are more than 1000, the load stops and saves nothing. An API that is asked with POST, such as GraphQL, needs a `.pq` file.

**SharePoint.** The connection is the address of the site, such as `https://company.sharepoint.com/sites/sales`. A file is its address inside the site, such as `Shared Documents/sales.xlsx/Sheet1`. A list is `Lists/` and its name, such as `Lists/Orders`; `Lists/` alone shows the names of the lists. Some lists answer with an error of SharePoint itself (`DataSource.Error`), for example when the account cannot read them: say it, and choose another one.

If it says that it does not know how to open that type, or if the table is so big that it has to come filtered, write a Power Query query in a file that ends in `.pq` inside the project folder, show it to them, and use that file instead of the name of the table. The address in the query has to be the one of the connection.

| To practise, without a company or a password | |
|---|---|
| Type and field | `OData`, `url=https://services.odata.org/V4/Northwind/Northwind.svc/`, sign-in `Anonymous` |
| What it is | Northwind, the orders of an invented shop: the classic example of Microsoft |
| Tables | `Order_Details`, `Orders`, `Products` |
| Totals | `unit_price * quantity * (1 - discount)`, by `order_date` (month), `ship_country`, `product_name` |

## 2. The plan

```
build.py draft "<project folder>" --project "<name>" --workspace "<name>" --from "<file or address>" "<another>" --needs fresh=... change=... who=... code=... --load notebook|copy|copyjob|dataflow --lang en|es --total "Sales=units * price" "Orders=count" --by date product --time day|month
build.py draft ... --focus <approach> --kpi "<name>" "<another>" --target "<name>=3%" --column "<role>=<column>"
```

Put there everything they answered. The name of each total is what they will read in the report: write it in their language. `--total` and `--by` use the column names that `look` shows; `--by` has the date column too, also when they want it by month. The project folder is a new one inside the current folder: the script creates it, you do not. For a table in Fabric, `--from "workspace/lakehouse/schema/table"`, with names or ids. For the example, `--from example`. With a connection, add `--connection "<name or id>"` and put in `--from` the names that `look` gave; with `copyjob` and `dataflow`, also `--second "<name>"`, the other connection.

A total can also have a condition, or the time between two dates: `"Lost time=1 if kind == 'Lost time' else 0"`, `"Refunds=amount if kind in ('Refund', 'Credit') else 0"`, `"Late=1 if delivered > promised else 0"`, `"Still open=1 if closed is None else 0"`, `"Days open=days(opened, closed)"`, `"Hours=hours(started, ended)"`. Write the texts as they are in the data. With something empty no comparison is true: only `is None` looks at it. These totals have not been tried in Fabric yet: say it before their yes, and look well at the `Match:` lines of gold.

`--needs` has the four answers, and with `who` it already chooses a new lakehouse, warehouse or SQL database. Only for one that exists, add `--to` with its name and its type: `"Sales.Warehouse"`, `"Sales.Lakehouse"`, `"Sales.SQLDatabase"`.

`draft` only writes `plan.json` on this computer. It does not write over a plan that is already there. To change something, correct `plan.json`. To make the plan of this same conversation again from the beginning, add `--again`. If the plan is of another day, ask them first.

Read what it prints and compare it with what they answered. If something is different, or they want other names, correct `plan.json`: totals and groups are in `gold`, names in `names`, layers in `layers`, types and keys in `tables`. Every line with ASK is a question for the person, not for you.

Each other table is joined to the main one, the biggest, by a column of the main table that points to its key: the same name (`product_id` and `product_id`), or one made of the name of the table and of its key (`customer_id` for the key `id` of `customers`). A table can also be joined to one that is already joined, in a chain (sales → products → categories): then the join has `"from": "products"`, and `main_column` is the column of products. `draft` does it when products has a column that points to the key of categories, and a join goes after the one of the table it comes from. If they are called in another way, `draft` does not join them and `plan` says that the table is not used: ask which column of the main table, or of a table already joined, points to it, and write it in `gold.joins`: `{"table": "customers", "main_column": "client", "lookup_column": "id"}`, or `{"table": "categories", "from": "products", "main_column": "family", "lookup_column": "id"}`. If several of the joined tables have a column with the same name (name in products and in categories), `draft` gives each one the name of its table, in the singular and in the order of the language: nombre_producto and nombre_categoria, product_name and category_name. Keys and the columns that join two tables keep theirs. It says it with NOTE: tell the person, and use the new names. In `--by` and `--total`, an old name is the column of the first table that had it. In a join written by hand, `plan` says with NOTE which columns gold cannot use for that reason: to use one, change its name in `tables.<table>.columns` and keep its `original`.

The `key` of a table is the column that cannot repeat. Two rows with the same key count once, so a wrong key loses data. If one order can have several rows, the order is not the key: leave `[]`, and only rows that are identical in every column are removed.

If `draft` says that the plan is not ready yet, its lines with ASK go first: ask them, and write each answer in `plan.json`. After any change run `plan "<project folder>"`, and repeat until it says that the plan is ready.

Show them the plan **word for word as the script prints it**: the same table, with its three columns and every name in it, and the lines below. The pieces that come later are in it without names: they have their own plan. Do not summarise it: the names are what they are approving. Add only what they need to decide, such as rows that could not be read. Say that nothing exists yet. Ask if it is right or if they want other names, and say that with their yes you start with the first step, bronze. **End your message there**, and do not build without their yes.

## 3. The steps

`bronze`, `silver`, `gold`, `model`, `report`, `pipeline`, always as `<step> "<project folder>"`.

The yes to the plan is also the yes to `bronze`. **For each one, in this order:**

1. After their yes, run that one command. One yes is for one step. It takes between one and four minutes, and longer if Fabric is busy.
2. Tell them what was created and its numbers, give the link (`open it`), and one thing to look at there.
3. In the same message, announce the next step. The script gives its story, in a line that starts with "About": what they need, what it uses, why that one, how it works and what they get. Tell it in three or four sentences, with their data (their tables, their totals), not as a list. The first time, before bronze, `route` has already told what it is for: one sentence is enough. Ask if you can go on. **End your message there.** "Shall I go on?" alone is not enough: they have to know what they are saying yes to.

Ask only once for each step. When they say yes to what you announced, run it.

| Step | Why | One thing to check |
|---|---|---|
| bronze | The data as it came, to be able to go back to it | Tables, schema bronze: the same rows as the source |
| silver | The same data, clean: no repeated or empty rows, and each column with its type | Rows saved = rows read minus the repeated and the empty ones |
| gold | One small table with the answer, in the destination they chose | The totals are the same as in silver and, if the data came from files, as the ones worked out without Fabric |
| model | Names for the totals, so that Power BI understands them | The total is the same as in gold |
| report | The answer, to look at it | The number at the top is the total of the model, with two decimals when it has them |
| pipeline | All the steps with one button, for when there is new data | All the boxes are green. It has no schedule yet |

With an approach, `model` also says what each KPI gives now and, if the data came from files, if it is the same as the one worked out without Fabric: show that table. The report has a button, **How to read it**, that explains each KPI: tell them.

If they ask for everything at once, do the steps in a row, and at the end go through the checks of the table with them, each one with its link and its numbers. That part is never skipped.

**A WARNING or a NO in "Match" stops the work.** Say what it means with their data and ask what to do. Usually it is a change in `plan.json` and the same step again.

## When it is finished

**If they asked for more at the beginning**, the script says it after the last step ("asked for at the beginning, not done yet"), in the order to follow. Announce the first one with its story, as with any step, and with their yes go on with the skill it names, in this same conversation (Skill tool: `fabric-starter:new-data`, `fabric-starter:live-data`, `fabric-starter:table-care`). The answers are in the plan of the project, so that guide does not ask them again. When it ends, `status "<project folder>"` says what is left. Table care is for some weeks later: say what it is for and leave it there, unless they want to see it now.

**If there is nothing left**, offer, in one line each: change something, explain any piece, or delete everything. With the example, offer also one of the pieces they have not seen: only what is new, live data or a schedule.

**New data.** If it comes from a web address, a connection or a table in Fabric, the button of the pipeline is enough. If it is a file, first run `bronze`, which uploads the file again, and then `pipeline`. The report takes the new numbers by itself.

**Only what is new.** When the data grows, or a new file arrives every day, the new-data guide (`/fabric-starter:new-data`) makes each load bring only what is new, and shows overwrite, append and merge with their numbers. From then on, `bronze` and `silver` are part of that guide.

**Data that keeps arriving.** For events that come little by little, such as sales or sensors, and have to be seen in minutes or seconds, the live-data guide (`/fabric-starter:live-data`) adds a notebook with its own tables, and turns it on and off. For once a day it is not needed.

**After some weeks of loads, a schedule, or something that failed.** Small files, old files, having Fabric run the pipeline by itself, and why a run failed: that is the table-care guide (`/fabric-starter:table-care`).

**Showing the report to somebody.** **Share** alone is not enough: the model reads the data with the account of whoever opens the report, and that person may see it empty. Say so. Do not propose a role in the workspace as a quick way out: it opens all the tables to that person.

**Another total, or another way to see it.** Change `plan.json` and run again `gold`, `model` and `report`. After any change, `next step` and `status` name the first step that was done before it, and say "again": do that one, and then the ones that it names. The names cannot change once the pieces exist.

**Another look.** Other colors, the ones of their brand or of their logo, a title above, or a dark background: that is the report-style guide (`/fabric-starter:report-style`). Do not write colors by hand in the files of the report: that guide measures that they can be read, and the same step writes them again each time.

**To compare with the month before, or what goes in the year.** One table that is already added up cannot say it. The better-model guide (`/fabric-starter:better-model`) puts a second model beside this one, a star, with those totals and a report of several pages. What there is stays as it is.

**On paper, or as a PDF.** The report is for a screen. For a sheet whose table goes on in the next one with its titles, and a PDF that comes out the same each time, the print-report guide (`/fabric-starter:print-report`) adds a paginated report that reads the same model.

**Changes by hand.** The files of each piece are in `fabric/`, in the project folder. Edit them and run that step again: the script respects files changed by hand. A notebook, the pipeline, the Copy job or the dataflow changed in Fabric itself is brought here first, so the change is not lost. If its files here were changed too, the step stops: only one of the two can stay, so ask which. To add a chart, write `fabric/*.Report/definition/pages/main/visuals/<name>/visual.json` with the Write tool: take a similar chart and change its `name`, position, title and fields. Make the page taller in `page.json` and put the chart in the new space. For values by month use columns, not a line.

**The report or the model, changed in Fabric.** People add their charts there, and that is fine. But the guide writes these two whole, so if somebody changed one, its step stops before it touches anything. Ask what they want:

- **Keep theirs**: leave that step. What is new, such as another total, they add there themselves: in the report, it is one more field of the model. `status` goes on naming that step, and it does not have to be done.
- **The one of the guide**: the same step with `--replace`, only after their yes. It saves first a copy of theirs in `copies/`, in the project folder. To put their charts back in the new report, copy their folders from there (`definition/pages/main/visuals/<name>`) to the same place in `fabric/*.Report`, make the page taller in `page.json`, and run `report` again.

**Delete.** `python "${CLAUDE_SKILL_DIR}/scripts/remove.py" "<project folder>"` shows the list. Say, with the list, that a lakehouse, a warehouse, a SQL database or an Eventhouse of this project goes whole, with everything inside it, also what they put there themselves, and ask if there is something to take out first. A WARNING there names the reports that somebody else made with this model: say their names, and that Fabric deletes them with it and they do not come back. Add `--yes` only after they agree to that list, which also names the changes made by hand that would go. What is running is cancelled first. This command is not one of the allowed ones, on purpose. In automatic mode Claude Code may not ask for permission: their yes to the list is what counts. In a destination that already existed, only the tables of this project go away. A connection that `connect` created goes too; one that the person made in Fabric stays, and deleting it is up to them.

## If something fails

The script prints STOPPED and the reason. If it is the sign-in of a connection, the person signs in again in Fabric: you cannot do it. Say it in plain words with the one thing to do. If the reason is not there, do not guess it: say that you do not know it, and give them the link. Do not look for another way around it, and do not delete or overwrite anything the project did not create.
