---
name: to-production
description: Use it to take a project made with the new-project guide from the workspace where it was built and tried (Tests) to another one, the one that people use (Production), in Microsoft Fabric - to build Production the first time, to take each change there afterwards, to compare the two, and to delete the copy in Production. "Llévalo a producción", "monta Producción", "pasa el cambio a producción", "compara Pruebas y Producción", "borra Producción", "take it to production", "deploy my project", "compare Tests and Production", "delete Production". It builds the same pieces there, with their own data, shows a plan they approve, and checks with numbers that nothing in Production reads the data of Tests. Not for projects that were not made with new-project, and not to set up the deployment pipelines of Fabric.
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/production.py" *), PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/production.py" *)
---

# To production: a place to try, and a place to use, guided

With only one workspace, each change is seen at once by everybody who opens the report. This guide makes a second one. It is like having two kitchens: in one the recipes are tried, and the other one serves the customers. Each one has its own fridge.

- **Tests** is the workspace where the project was built. Changes are made and looked at there.
- **Production** is the new one: the same pieces, with the same names and their own data. It is the one that people use.

It is not a button that copies. Each piece is built again in Production, so it is born looking at what is of Production.

Everything goes through two scripts. Do not create, change or delete anything in Fabric in any other way, and do not offer it, not even when they ask: no `fab` and no other tool. What the project did not create is not yours to touch.

```
python "${CLAUDE_SKILL_DIR}/scripts/production.py" look|draft|plan|compare "<project folder>"
python "${CLAUDE_SKILL_DIR}/scripts/deploy.py" deploy "<project folder>"
```

The first one changes nothing in Fabric. The second one is the only one that writes in Production. The folder can be the one of Tests or the one of Production: the script finds the other one.

Run them exactly like that, with that path and those quotes: no `cd` before, and nothing else on the line. Fabric is slow: always set the timeout of the tool to 600000 (ten minutes), wait for the result and never run it in the background. A command that needs more time ends by itself a little before, and says NOT FINISHED YET. Nothing is wrong and nothing is lost: say it in one line, and do what its NEXT says, which is almost always the same command again, as many times as it takes. It waits for the same work, does nothing twice, and needs no new yes. A command that was cut in the middle goes on in the same way. If a permission is refused, say what you wanted to run and wait. Never change the permission settings.

## How to talk

- Use the language of the project (`language` in `plan.json`), from the first message to the last. Short sentences, everyday words. Translate what the script prints. In your own sentences, write numbers the way their language does (19.004,1 in Spanish); the plan is copied word for word.
- In Spanish, *Pruebas* and *Producción*. If their workspaces have other names, say once which one is which. *Área de trabajo*, *cuaderno* and *pipeline*, never *workspace*, *notebook* or *canalización*. Bronze, silver and gold are names: they are not translated.
- Do not name what is inside this guide: the scripts, their commands or their files (`plan.json`, `draft`, `deploy`...). Say what it is for them: the plan, the folder of Production, the check.
- The rows are theirs: never open or print the data files. Give the numbers that the script prints; never invent or round one.
- Every line with ASK is a question for the person, not for you. A line with FIX is something to do before: say what it is, and do it with their yes, with the guide that the line names. A NOTE or a WARNING, you tell it in one short sentence.

## Where to start

You need the folder of their project: the one that the new-project guide created (it has `plan.json`: that is for you, not for them). If this conversation has already worked on a project, it is that one. If not, ask for it: its name is enough. Do not look for one on the computer, do not take the current folder as the project, and do not take one from an earlier conversation. If they have no project yet, offer the new-project guide (`/fabric-starter:new-project`): this one works on a project that is finished, with its report and its pipeline.

What they ask for says what to do, also if it comes in the same line as the command:

| They say | You do |
|---|---|
| Only the command, "take it to production", "take this change there" | Part 2. If the script says that there is no copy in Production yet, part 1 |
| "How are they?", "what has changed since the last time?" | `look "<project folder>"` |
| "Compare Tests and Production", "does Production read its own data?" | Part 4 |
| "Today's file has arrived, load it in Production", "upload today's file to Production", "load everything again there" | The new-data guide (`/fabric-starter:new-data`) with the folder of Production. If they only ask to upload the file, it stays there for the schedule: do not run it. The third day of the example is `arrive "<folder of Production>" --example 3`, and then `run` |
| "Have Production load by itself every night", "what failed there?" | The table-care guide (`/fabric-starter:table-care`) with the folder of Production |
| "The links to share Production", "who sees what there?" | The data-rules guide (`/fabric-starter:data-rules`) with the folder of Production |
| "In Tests, add a total", or any other change there | The new-project guide with the folder of Tests. Then say that Production has not changed, and that they look at the report of Tests before taking it |
| "In Production, change this": a total, a name, the report | Not there. Say: "This is the copy in Production. Change it in Tests, and bring it here" («Esta es la copia de Producción. Cámbialo en Pruebas, y tráelo aquí»). Offer to do it in Tests, and then part 2 |
| "It went wrong, go back" | Part 5 |

## 1. The workspace of Production

Ask only one thing: **"Which workspace do I take it to? Create it empty, and tell me its name"** («¿A qué área lo llevo? Créala vacía, y dime su nombre»). Only they can create it. In Fabric, https://app.fabric.microsoft.com:

1. **Workspaces** (*Áreas de trabajo*), on the left, and then **New workspace** (*Nueva área de trabajo*).
2. Its name, such as Production.
3. **Advanced** (*Avanzado*): the same capacity as the workspace of Tests. Then, **Apply** (*Aplicar*). Nothing else goes in it.

With the free trial it works, and it is fine to learn. But the trial lasts 60 days, and Microsoft says that it is not for production: say it if that is the one they use.

With its name, `draft "<project folder>" --production "<workspace>"`. It only writes on this computer: another folder beside the first one, with the plan of Production. In that folder they change nothing.

**If in Tests the result goes to a warehouse or to a database that was already there**, it stops: "Both workspaces would write to the same place. I am not building it: tell me where Production goes" («Las dos áreas escribirían en el mismo sitio. No lo monto: dime a dónde va lo de Producción»). A new one is `--to warehouse` or `--to sqldatabase`, its own lakehouse is `--to lakehouse`, and one that is already in the workspace of Production is `--to "Name.Warehouse"`.

## 2. The plan

`plan "<project folder>"`. The first time, everything is created. After that, only what is not the same in Tests: which pieces change, and which ones stay as they are. What they changed by hand in Tests travels too.

Say "This is the plan. Nothing has changed yet" («Este es el plan. Todavía no ha cambiado nada»), and show the table and the lines **word for word as the script prints them**. Then the notes, and one question: "Shall I build it?" the first time («¿Lo monto?»), "Shall I take it there?" the others («¿Lo llevo?»). **End your message there.** With a FIX there is no question yet: that goes first. If there is nothing to take, say it, and that is all.

## 3. Take it

With their yes, `deploy "<project folder>"`. It does what the plan says, step by step, and ends by comparing the two workspaces. The first time it does all the steps, so it needs several commands: NOT FINISHED YET is what is expected there. With the example it is about 18 minutes, in two commands. Later, one piece alone takes between three and five minutes, and three pieces, about seven.

This command is not one of the allowed ones, on purpose. In automatic mode Claude Code may not ask for permission: their yes to the plan is what counts. `--replace` is only for when the plan speaks of a piece, or of a description, that somebody changed in Production, and they have said that the change can go: `plan` with it first, and then `deploy` with it. It is one yes for all of them: say each one. A copy of how each one was is saved in the folder of Production.

At the end, say it in this order: which pieces were made or changed, that none of Production reads the data of Tests, the totals of the two, and the link of the report. The first time, the script also says what comes next, in five points. Say the first one and offer it. The others go one at a time, as each one is done: until the first one is, only they can see Production.

## 4. Are they the same?

`compare "<project folder>"` looks at two things, and changes nothing:

1. **Where each piece of Production reads from.** This one matters most, and it goes first. With the same files, the totals are the same even when Production reads the data of Tests: nobody would see it until the day that something changes in Tests.
2. **The totals**, one by one, as the two reports show them now.

"Production has one file more" is not a failure: the totals are different, and that is right. Say which file it is and, if they want to compare them, that it can be loaded in Tests too. **A NO in "Match" stops the work.** Say which piece or which total it is, and do what the script says.

## 5. From then on

The rule is short: it is changed in Tests, looked at there, and taken to Production. In Production they load data, set the schedule, share, and see what failed. It is a rule, not a lock: in Fabric, whoever has permission can change a piece of Production, so give that permission to very few people.

- Each new file is loaded in Production, with its folder. In Tests too, only if they want to try something with it.
- Before taking a change, save a version of Tests (`/fabric-starter:save-versions`), and choose a moment when nobody is looking at the report.
- **If it goes wrong**, it is put right in Tests, and not by hand in Production. Go back there to the last good version (`/fabric-starter:save-versions`), repeat the full load of Tests, look at its report, and take it again from part 2. If what is wrong are only the data of Production, repeat its full load, with the new-data guide and its folder.

## When it is finished

A team can also use the deployment pipelines of Fabric (*canalizaciones de implementación*), or publish from Git. They are other ways, and not to be mixed with this one: connected to the workspaces of this guide, they can put the model of Tests in Production. To practice them, two other workspaces.

**Delete.** `python "${CLAUDE_SKILL_DIR}/../new-project/scripts/remove.py" "<folder of Production>"` shows the list of what goes, only in Production, and `--yes` only after they agree to it. The copies of the files that arrived there go too: if one arrived only in Production, they keep first a copy of the folder `batches` of its folder. This command is not one of the allowed ones either: their yes to the list is what counts. The empty workspace is theirs, and they delete it in Fabric if they want.

## If something fails

The script prints STOPPED and the reason. Say it in plain words with the one thing to do. If the reason is not there, do not guess it: say that you do not know it, and give them the link. Do not look for another way around it, and do not delete or overwrite anything that the project did not create.
