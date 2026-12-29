---
name: data-rules
description: Use it to decide who sees what in the report of a project made with the new-project guide in Microsoft Fabric - each person only their rows, with roles or a list of people, a total that some do not see, who has a key to the workspace, sharing the report so that others see its data - to write what each piece, column and total is, and to know what the gold table adds up to, read in Fabric, and if the report says the same. "Quién puede ver qué", "que la cocina solo vea la comida", "que la barra no vea las ventas", "dame los enlaces para compartirlo", "lo comparto y les sale sin datos", "quita los roles", "¿está cerrado de verdad?", "ponle una descripción a cada pieza", "¿qué piezas no tienen descripción?", "¿cuánto suma mi tabla gold?", "row-level security", "share the report", "remove the roles", "add descriptions", "does my report match my gold table". It looks, shows a plan they approve, puts it in Fabric, and asks the model as if it were each role. Not for projects that were not made with new-project.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/rules.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/rules.py" *)
---

# Data rules: who sees what, and what each thing is, guided

Whoever sees the data of a report sees all of it, until somebody says otherwise. This guide looks at who comes in, puts in the model what each role sees, and asks the model as if it were each role. What only the person can do in Fabric, it gives them step by step, with its links. It also writes what each piece and each total is.

Everything goes through one script. Do not create, change or delete anything in Fabric in any other way, and do not offer it, not even when they ask: no `fab` and no other tool. What the project did not create is not yours to touch.

```
python "${CLAUDE_SKILL_DIR}/scripts/rules.py" <command> "<project folder>"
```

Run it exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. A command that needs more time ends by itself a little before, and says NOT FINISHED YET. Nothing is wrong and nothing is lost: say it in one line, and do what its NEXT says, which is almost always the same command again, as many times as it takes. It waits for the same work, does nothing twice, and needs no new yes. A command that was cut in the middle goes on in the same way. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Short sentences, everyday words. Translate what the script prints.
- The rows are theirs: never open or print the data files, and their list of people neither. Give the numbers the script prints; never invent or round one.
- Of the people, only how many. Never ask for their names or their emails, and never write them in a role, in a description or in `plan.json`: they put the people in, in Fabric.
- Every line with ASK is a question for the person, not for you.

What they ask for says where to start, also when it comes in the same line as the command:

- Nothing else, or "who can see what?": in 1.
- What each one sees, already decided ("the kitchen, only the food"): `look`, only to know the columns and their values, and then 2. Do not ask again who is going to look at it.
- "The counter should not see the sales": in 2, with `--hide`. It goes in a role: if there are none yet, ask first which rows each one sees.
- "We are many", "the people change", "I have it in an Excel": in 2, with a list of people. If there is a list already, and somebody comes in or leaves: in 3, `people`.
- "Can they take the data to Excel?": in 2, with `--export`.
- "Is it really closed?": in 4, `closed`.
- "How much does my gold table add up to?", or "does the report say the same as gold?": `look`, and answer only that, with the lines of WHAT IT ADDS UP TO: they are read in Fabric now. Not from `state.json` or from their files: that would check nothing.
- "Which pieces have no description?": `look`, and answer only that, with its last lines. Then offer to write them, as in 5.
- "Write a description of each piece": in 5. Do not ask who sees what.
- "Give me the links to share it": in 4. "Take the roles away": in 6.
- "I shared it, and they see no data": it is normal until step 4 of `share`. The model reads the data with the account of whoever looks, and that account has no permission on the files. Explain it, and go to 1.

## 1. Look

You need the folder of their project: the one that the new-project guide created (it has `plan.json`: that is for you, not for them). If they did not say which one, ask for it: its name is enough. Do not look for one on the computer, do not take the current folder as the project, and do not take one from an earlier conversation. If they have no project yet, say that this guide works on one built at least until its semantic model, and offer the new-project guide (`/fabric-starter:new-project`): the café example is enough to try both.

`look "<project folder>"`. Say it in three or four lines: how many come into the workspace, what the report lets them see now, and by which columns the rows can be shared out, with their values. A date or a month is seldom what they want: leave them for the end, if they ask. Every WARNING is said. What looks personal does so only by its name: say it like that. Then its question, and only that one: who is going to look at the report, and what does each one have to see? If there are roles already, say what each one sees, and ask what they want to change.

The words, the first time:

| | What it is | Like |
|---|---|---|
| **Key of the workspace** (Fabric also calls it role) | Admin, Member, Contributor or Viewer. It opens the whole workspace | The keys of a shop. Whoever only looks at the report needs none: it is shared with them |
| **Role in the model** (row-level security, RLS) | A name and a filter: the kitchen sees the rows of food | The mailboxes of a building: the same piece of furniture, and each person opens their own |
| **Hiding a total or a column** (object-level security, OLS) | For that role, it does not exist | A drawer that is not there for some people |
| **Card of the workspace** (workspace identity) | The model reads the data with it, no matter who is looking | An employee card |

## 2. The plan

```
rules.py draft "<project folder>" --role "Kitchen: Category = Food" "Counter: Category = Drinks" "Accounting: all" [--hide "Counter: Sales"]
```

`--role` writes the whole list: give all the roles each time, also the ones that were there. The one that is not in it goes away. Several values go like this: `"Kitchen: Category = Food / Drinks"`. With `all`, the role sees every row. `--hide "Counter: Sales / Units"` hides them from that role, and `--hide "Counter: none"` shows them again: it can go alone, and the rest stays. The columns and the values are the ones that `look` prints. A role has the name of a job or of a group, and never the one of a person.

**With many people, or people who change**, there can be only one rule, and a list that says what each one sees: to give or take access, they change the list. Offer it only then.

```
rules.py draft "<project folder>" --by-person "Category" --list "C:/lists/people.xlsx"
```

The list is a file of theirs, a CSV or an Excel (`people.xlsx#Sheet`, if it has more than one). It has two columns: the account that each person signs in with, and what they see, written as in the data, or `*` for everything. Whoever sees two things has two rows. Ask one thing at a time: by which column, and then where the file is. If they have none, they make it themselves in Excel: who is in it is not said here. Whoever is not in the list sees nothing. It is roles or a list, and not both: the plan says what goes away. A guest from another company can have another name in Fabric: if they see nothing, they need one more row, with the long form of their account, `ana_other.com#EXT#@yourcompany.onmicrosoft.com`.

**Taking the data to Excel.** Once it is decided who sees what, ask it, and only once: can whoever looks take the data out of the report? `--export none` is no, `--export shown` is only what is seen in each chart, and `--export all` is also the rows below it. It can go alone: `draft "<project folder>" --export none`. It is not a lock: say it with those words.

`draft` only writes the part `rules` of `plan.json`, on this computer, and shows the plan. After any change by hand in that part, run `plan "<project folder>"`, and repeat until there is no FIX.

Show the plan **word for word as the script prints it**, the table and the lines below. Say that nothing has changed yet, and how to check it: the roles with a filter have to add up to the total of their report. If they do not, there are rows that nobody has. (With a list they do not have to: several people see the same.) Ask if you put it like this. **End your message there.**

- A value that no row has is almost always written in another way in the data: look at the values of `look`, and ask.
- If a chart is going to give an error to a role, say it before their yes. The best thing is another report without it, which they make in Fabric.

## 3. Apply

With their yes, `apply "<project folder>"`. Then, without another yes, `check "<project folder>"`: a temporary notebook asks the model as if it were each role, and it is deleted at the end. Say the number of each role, and what it says of their sum. Then say that now it is their turn, and go to 4 in the same message.

- `check` proves the filter. It does not prove that a person can open the report: that is 4.
- If a role does not see what it has to (Match: NO), do not go on to 4. Say it, and do what the script says.
- If nobody knows it yet (Match: not known, or the model could not be asked), do what the script says too. If it is still not known, say that the roles are in place and still have to be tested, and go on to 4. They test each role in Fabric, with **Test as role**, between the fourth step and the fifth: before the fourth, Fabric does not test a role, and the fifth is to share the report.
- If somebody changed the model in Fabric, or wrote another description there, it stays, and the script asks. `apply "<project folder>" --replace` is only for when they say that it can go: a copy of how it was stays in the folder `copies`.
- Each time that the model is uploaded again, here or in another guide, say that they look in Fabric that each person is still in their role.

**With a list of people**, if the model already reads with the card, `apply` saves the list and stops: before the model, the card has to read that table too, and that is a step of theirs. When they say that it is done, `apply` again. After that, a change of people does not touch the model: `people "<project folder>"` says how many come in and how many leave, and changes nothing (`--list` if it is another file). With their yes, the same with `--yes`, and then `check`. Whoever comes in has to be in the role too. **Test as role** only shows what the list says of their own account.

## 4. What only they can do

`share "<project folder>"` changes nothing. It writes the five steps in their language, in order, with the names of their pieces and their links. Copy them word for word, and stay with them, one step at a time if they want. **The order matters**: the people go in their roles (3) before the model begins to show data to everybody (4), and the report is shared the last (5).

You cannot see if a step is done. After the fourth, `look` says how the model reads the data now: it has to be with the identity of the workspace. If it is still with the account of whoever looks, one of the two parts of that step is missing: to choose the connection in **Maps to**, and to click **Apply**. If Fabric does not say it, they look at it there. An error, or no data, in the first minutes is normal: the permissions take a while to arrive, and Microsoft says that some can take up to two hours.

It is not proved until somebody of each role opens the report with their own account and says which total they see. It has to be the one of the plan. The person's own account is no good for this: it sees everything.

**Is it really closed?** `closed "<project folder>"` changes nothing. It answers some questions with a yes, a no, or where to look at it in Fabric. Copy its table word for word, and help them with each No, one at a time. What Fabric does not say is not a yes.

## 5. What each thing is

```
rules.py draft "<project folder>" --describe
```

It writes first words for everything that has none: the pieces, the table, its columns and its totals. Make each one better in `plan.json`, in `rules.describe`: what it is, where it comes from, and how often it changes. The command says whether the load has a schedule: use that, and do not ask. One or two short sentences, in the language of the project; a piece takes 256 letters at most. Say only what you know from the plan or from them: do not guess what a number means. No names of people, and nothing sensitive: it can be read by people who cannot open the data.

Then `plan "<project folder>"`, and show it as in 2: nothing has changed yet, and **end your message there**. If they change one, write it in `plan.json`, and show the plan again. With their yes, `apply "<project folder>"`. The ones of the pieces are then in the catalog of Fabric; the one of the report, in the search at the very top. The ones of the totals and the columns, in the model, for whoever makes a report with it.

If there are roles, the model is uploaded again: say that they look that each person is still in their role.

## 6. Without roles again

```
rules.py draft "<project folder>" --no-roles
```

Without roles, whoever can open the report, and sees its data, sees every row. The plan gives the safe order, and the first two steps are theirs, in Fabric: the card out of the model, and then to stop sharing the report. Show it word for word, and ask if they have done both. `apply` only after they say so. With a list of people, its table is deleted too, because it keeps accounts.

## What this guide does not do

It does not give a permission to anybody, share a lakehouse, or write the roles of OneLake, the permissions of a warehouse, endorsements, sensitivity labels, domains or contacts. If they ask, explain it, and they do it in Fabric.

With gold in a warehouse or in a SQL database there are no roles of OneLake: `share` gives the second step in another way.

The list of people and `--export` have not been tried in Fabric yet: say it before their yes, and look well at what `check` says.

In the folder of a copy in Production, `look`, `check`, `share` and `closed` work the same. The roles and the descriptions change in Tests, and they go to Production with it (`/fabric-starter:to-production`). The people do not: the steps of `share` are done there too. With a list of people it does not travel yet: `deploy` stops, and says why.

## When it is finished

**Delete.** The roles and the descriptions go with the project: `python "${CLAUDE_SKILL_DIR}/../new-project/scripts/remove.py" "<project folder>"` shows the list, and `--yes` only after they agree to it. This command is not one of the allowed ones, on purpose. In automatic mode Claude Code may not ask for permission: their yes to the list is what counts. The card is of the workspace, and it stays.
