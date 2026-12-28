---
name: save-versions
description: Use it to save versions of a project made with the new-project guide in Microsoft Fabric, with Git - to keep how it is now before touching something, to see what has changed since then, line by line, when the report says another number, to go back to the version that worked, and to have a copy of the versions in a private repository of GitHub or Azure DevOps. "Guarda una versión", "¿qué ha cambiado desde la última versión?", "el viernes decía otro número", "enséñame el historial", "vuelve a la versión 1", "sube mis versiones a GitHub", "save a version", "what has changed", "undo what somebody changed", "commit". It looks, says what is different, and changes nothing in Fabric until they ask for it. Not for projects that were not made with new-project.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/versions.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/versions.py" *)
---

# Save versions: save, compare and go back, guided

Git keeps saved games of a project. Each one is a version: the code of every piece, as Fabric has it that day, and the plan. The new one does not write over the one before, and two of them can be compared. They stay in the folder of the project, on this computer, without any account. A copy in the cloud is one step more, only if they want it.

It is the recipe, and not the dish: **the data is not in a version**. So after going back, the data has to be loaded again.

Everything goes through three scripts, and the ones of the other guides that are written below. Do not create, change or delete anything in Fabric, in the versions or in GitHub in any other way, and do not offer it, not even when they ask: no `fab`, no `git`, no `gh` and no other tool. What the project did not create is not yours to touch.

```
python "${CLAUDE_SKILL_DIR}/scripts/versions.py" <look|save|history|show> "<project folder>"
python "${CLAUDE_SKILL_DIR}/scripts/restore.py" back "<project folder>" --to N
python "${CLAUDE_SKILL_DIR}/scripts/upload.py" upload "<project folder>" [--to "<address>"]
```

The first one changes nothing in Fabric. The other two are not allowed ones, on purpose: Claude Code asks before it runs them. In automatic mode it may not ask: what counts is that the person asked for it.

Run them exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. A command that needs more time ends by itself a little before, and says NOT FINISHED YET. Nothing is wrong and nothing is lost: say it in one line, and do what its NEXT says, which is almost always the same command again, as many times as it takes. It waits for the same work, does nothing twice, and needs no new yes. A command that was cut in the middle goes on in the same way. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Before you know the project, the language they wrote in; if they only typed the command, ask for the folder in English and in Spanish, one short line each. Short sentences, everyday words. Translate what the script prints.
- Say *version* and *history*. Git calls a version *commit*: say it once, because they will see that word. In Spanish, a load of everything is *la carga completa*.
- The rows are theirs: never open or print the data files. Give the numbers the script prints; never invent or round one.
- Never a password, a key, an email address or the name of a person in the chat. The script says where it found one, and never what it was: do not go and look at it.
- Every line with ASK is a question for the person, not for you.
- Do not name what is inside this guide: the scripts, their commands or their files. The long code that Git gives to a version is only for whoever asks for it (`show`).

What they ask for says where to start, also when it comes in the same line as the command:

- Nothing else, "what has changed?" or "the report says another number": in 1.
- "Save a version": in 2. Their sentence is the yes: if it has the name, save it; if not, ask only for the name.
- "Show me the history": `history "<project folder>"`. For each version: its number, its date, its name and the pieces that it changed. "What did version 2 change?": `show "<project folder>" --version 2`.
- "Go back to version 1": in 3. "Go back to version 1, and repeat the full load": in 3, and it is the yes to both.
- "Upload my versions": in 4.
- Fabric joined to Git, branches, a team: at the end, in what this guide does not do.

## 1. Look

You need the folder of their project: the one that the new-project guide created (it has `plan.json`: that is for you, not for them). If they did not say which one, ask for it: its name is enough. Do not look for one on the computer, do not take the current folder as the project, and do not take one from an earlier conversation. If they have no project yet, offer the new-project guide (`/fabric-starter:new-project`): the café example is enough to try both.

`look "<project folder>"` changes nothing.

**There are no versions yet.** Say it, and that you can save the first one: the code of their pieces, with how many there are, and the plan, here, in their folder. The data is not saved. Then ask for a name, one that they will understand in some months: "everything works", with the total that the report says now. **End your message there.** The name that they answer is the yes.

**There are versions.** Say, in this order:

1. How many pieces have changed since which version, and which ones.
2. The line, before and now, in everyday words: "before, units × price; now, units × price × 1.10". What it looks like is your reading: say it as one, such as "somebody has put the tax inside Sales". A long change, in one sentence for each piece.
3. Who did it is not known here. If they ask, or if nobody expected the change: Fabric says it in the notebook itself, in the button **History**. Give them the link that the script prints. And no blame: perhaps that change was needed, and it is only in the wrong place.
4. The two ways, as a question: do you save this change, or do you go back to version N? **End your message there.**

If nothing has changed and the number is another one, the code is not the reason: it is the data. Say it. With a NOTE that the data was not made with this code yet, that is why: they went back, and nobody has loaded it since then. Ask if you load it now, as in 3. If there is no NOTE, the new-data guide (`/fabric-starter:new-data`) says what the last loads brought, and the table-care guide (`/fabric-starter:table-care`) which ones failed.

## 2. Save

`save "<project folder>" --message "<name>"` reads each piece in Fabric, with what somebody changed there, and changes nothing in Fabric. The name goes between double quotes: leave out of it any other double quote, `$` and backtick. In some months, "changes" tells them nothing, and "I add the total of each month" does: if theirs is like the first one, propose another, once.

Say its number, how many pieces it has, and what is not in it: the data, the permissions, the people of each role and the schedules stay in Fabric, as they were. Git does not save by itself: a good moment is when something works, and before touching something that worries them.

**It stops if something looks like a password, a key or an email address**, because Git never forgets. Say in which piece and in which line, with the link. They take it out there, and you save it again. If it was real, first they change it where it is used: the one that was written opens nothing then. There is no way around it: while an email address has to be there, such as in a step of the pipeline that sends one, this guide cannot save versions of that project. And it is a help, not a wall: what does not look like a password is not found.

## 3. Go back

`back "<project folder>" --to N`. If they have not said to which version, show the history and ask. It needs no other question, because nothing is lost:

- First it saves how it is now, as one more version.
- Then it writes in Fabric the code of version N, only in the pieces that are not the same, and reads them again there.
- It never deletes a piece. One that came after version N stays as it was.

Say it in that order, and in which version is how it was a moment ago. If the model was written again, copy its NOTE: they look in Fabric that the people are still in their roles. If a notebook that is back was open in the browser, such as to look at its **History**, Fabric warns there that it was changed from outside: with **View changes**, they keep the one from outside. The one of the tab would undo the way back. Then comes what nobody expects: **the report still says the same number**. It has not failed. The recipe is back, but the data was made with the other one: it has to be loaded again, and complete. The load of every night only looks for what is new. Do what the script says in NEXT:

- `python "${CLAUDE_SKILL_DIR}/../new-data/scripts/load.py" run "<project folder>" --full`, if it says run --full.
- `python "${CLAUDE_SKILL_DIR}/../new-project/scripts/build.py" <step> "<project folder>"`, if it says a step, such as pipeline or gold.

Ask if you do it now, and **end your message there**, unless they already asked for it in the same sentence. With a WARNING, always ask, also then: a full load only brings what is still in its place of origin, such as a database that deletes the old rows, and the rest would be lost. Do what its NEXT says, and if they do not know if the old rows are still there, do not load.

At the end, give the totals, and compare them with the one that they expected.

It stops, without touching anything, if more than the code has changed since that version: the names, where gold is, how the data is brought or how only what is new is loaded, who sees what, the live data or the care of the tables. Say which one, that it is changed with its own guide, and to which other versions they can go back, if the script says them.

## 4. A copy in the cloud

The versions are only on this computer until they ask to upload them. `upload "<project folder>"`, without an address, changes nothing and gives the steps to make the repository in GitHub, which has to be **private** and **empty**. Show them in the language of the project, with the names of the buttons in English, as they are there. If GitHub asks about SHA-1 or SHA-256, they leave SHA-1, which is already chosen: it cannot be changed later. If the project is of a company, they ask first where its code can be kept. A repository of Azure DevOps is good too. Ask for the address of its page, and **end your message there.**

When they give it, say two things **before** you run the command, because it waits for them:

- A window may open the first time, and they sign in there, with the account that made the repository. The password goes there, and never in the chat. If the script says that it cannot be opened from Claude, give them its line, to paste in the terminal of VS Code, only this time, and **end your message there.** Do not look for another way to open it.
- Which email goes in the versions: none of theirs. Each version is signed by fabric-starter, with an address that is nobody's (fabric-starter@localhost).

Then `upload "<project folder>" --to "<address>"`. The next times, without the address. If anybody can read the repository without an account, it stops, and says how to make it private. It only adds what is missing, and never writes over anything: if there is something of others, even a README, it stops. If the address that they paste has a password or a key inside, it stops too, and they have to change it: it has been written in the chat.

Say how many versions went up, and that they reload the page. And what it is not: a full backup. The data is not there, nor the list of what the guide created in Fabric. To go on with the project on another computer, its whole folder is needed, so they keep it in their usual backup too.

From then on, the script says after each version that it is not in the cloud yet: ask if you upload it.

## What this guide does not do

- **Join Fabric itself to Git** (in the settings of the workspace, *Git integration*). It is the way of a team: each person saves their changes with a button in Fabric. They do it in the portal. Alone, these versions are enough: one way or the other, and not both. If they do both, each one has its own repository, and the folder `fabric` of the project never goes in the one of Fabric. `look` says it if the workspace is joined already.
- **Branches, pull requests or mixing the changes of two people.** The history here is one line. The folder is a normal repository, so another program, such as VS Code, can open it.
- **Give back the data, the permissions, the people of a role or a schedule.** They are not in a version.
- **Go back in Production.** In the folder of a copy in Production, look and save work the same. To go back, they do it in Tests, look at it, and take it to Production again (`/fabric-starter:to-production`).

## When it is finished

**Delete.** The project goes as always: `python "${CLAUDE_SKILL_DIR}/../new-project/scripts/remove.py" "<project folder>"` shows the list, and `--yes` only after they agree to it. This command is not one of the allowed ones, on purpose. In automatic mode Claude Code may not ask for permission: their yes to the list is what counts. Its versions stay in the folder: history and upload still work. To delete them too, they delete that folder, and the repository in its page of GitHub.
