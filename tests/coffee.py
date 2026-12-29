"""The data of the example in the pretend Fabric, so that no test writes a number by hand: what its notebooks count in each run, and what its model answers, come out of the files that are
there at that moment. The totals of gold are the ones that its notebook has inside, also if somebody changed it there, and the model knows only the ones that it was uploaded with. So a file
that did not arrive, a load that nobody did or a piece that was not uploaded is seen in the numbers, as in the real one."""
import datetime
import functools
import json
import re

import build
import focus
import focus_page
import sources

LAYERS = ("bronze", "silver", "gold")


class Coffee:
    """folder: the project, whose plan is of the example. area: its workspace, a FakeFabric. It comes before the first step or after some of them, and always before new-data.
    Each run that ends there does its work, once."""

    def __init__(self, folder, area):
        self.folder, self.area, self.seen, self.facts = folder, area, set(), {}
        self.joined = []  # the rows of silver, with the ones of the other tables beside, as gold saw them the last time
        self.files, self.read, self.silver, self.gold, self.changed = {}, {}, {}, None, False  # by table: the files that bronze has, the ones that silver has read, and its rows. The rows of gold, before they are grouped, and if silver has others now
        area.leaves, area.model = area.leaves | {layer: functools.partial(self.left, layer) for layer in LAYERS}, self.answers  # the care and the live data have their own
        if (folder / "state.json").exists():  # what the steps that are done left
            state, self.seen = self.written("state"), {one["id"] for runs in area.runs.values() for one in runs}
            assert "incremental" not in state, "the coffee comes before new-data"
            for name in [name for name in LAYERS if name in state["done"]]:
                self.run(f"{name}_notebook")

    def total(self, name, **only):
        """What the report shows of a total, by its name in the model. only: of the rows with one of these values, total("Ventas", categoria=["Comida"])."""
        self.catch_up()
        column = self.known()[name]
        return round(sum(row[column] for row in self.gold if all(row[one] in values for one, values in only.items())), 2)

    def totals(self):
        """All the ones of the model, in its order."""
        return [self.total(name) for name in self.known()]

    def run(self, kind="pipeline", full=False):
        """A run that nobody of this computer started, from beginning to end: somebody in Fabric, or a schedule."""
        plan, state = self.written("plan"), self.written("state")
        for layer in LAYERS:
            if kind == "pipeline" or kind == f"{layer}_notebook" or layer == "bronze" and kind in ("copy_job", "dataflow"):
                self.facts[layer] = getattr(self, f"make_{layer}")(plan, state, "incremental" in state, full)

    def written(self, name):
        return json.loads((self.folder / f"{name}.json").read_text(encoding="utf-8"))

    # ---------------------------------------------------------------- what FakeFabric asks

    def left(self, layer):
        """What the last run of a layer counted."""
        self.catch_up()
        return self.facts.get(layer, {})

    def catch_up(self):
        """Each run that has ended since the last time does its work."""
        kinds = {f"{name}.{build.KINDS[kind]}": kind for kind, name in self.written("state")["names"].items()}
        for name in [name for name in self.area.items if name in kinds]:
            for one in reversed(self.area.runs.get(self.area.items[name]["id"], [])):
                if one["status"] == "Completed" and one["id"] not in self.seen:
                    self.seen.add(one["id"])
                    self.run(kinds[name], one.get("full"))

    def in_model(self):
        """What the model has inside, in Fabric now."""
        files = self.area.items[f"{self.written('state')['names']['model']}.SemanticModel"].get("sent")  # if somebody deleted it, Fabric answers 404. There can be another one, in a star
        return next(content for path, content in files.items() if path.startswith("definition/tables/")).decode("utf-8")

    def known(self):
        """The totals that the model has in Fabric now, name -> column of gold."""
        return {name.replace("''", "'"): column for name, column in re.findall(r"^\tmeasure '?(.+?)'? = SUM\('?.+?'?\[(.+)\]\)$", self.in_model(), re.MULTILINE)}  # without the quotes, it is as the pretend Fabric gives it back

    def kpis(self, plan):
        """What the KPIs of an approach say, and the line beside each one, but only the ones that the model has. They are worked out by the code of the guide: here it is seen when they change, and not if a formula is right."""
        numbers, inside = focus.Numbers(plan, self.joined, today=datetime.datetime.now(datetime.timezone.utc).date()), {name.replace("''", "'") for name in re.findall(r"^\tmeasure '?(.+?)'? =", self.in_model(), re.MULTILINE)}
        found = {name: value for kpi in focus.kpis(plan) for name, value in ((kpi["measure"], numbers.value(kpi)), (focus_page.helper(plan, kpi, "change"), numbers.change(kpi)))}
        return {name: value for name, value in found.items() if name in inside}

    def answers(self, query):
        """The question that the guide asks the model: one row, with its totals and how many days there are."""
        plan = self.written("plan")
        day = next((column for column in plan["gold"]["by"] if sources.all_columns(plan)[column]["type"] in ("date", "datetime")), None)
        asked, known = re.findall(r'"(\w+)", \[([^\]]+)\]', query), self.known()
        kpis = self.kpis(plan) if any(name not in known for _, name in asked) else {}
        return {f"[{key}]": self.total(name) if name in known else kpis[name] for key, name in asked} | ({"[days]": len({row[day] for row in self.gold})} if '"days"' in query else {})

    # ---------------------------------------------------------------- what each notebook does

    def make_bronze(self, plan, state, new, full):
        found = {}
        for name, spec in plan["tables"].items():
            if not new:  # the first guide: the whole file, each time
                self.files[name] = {f"{name}.csv": spec["from"]}
                found[name] = {"rows": rows_in(self.files[name])}
                self.area.rows[f"{plan['layers']['bronze']}/{name}"] = found[name]["rows"]
                continue
            whole, before = plan["incremental"]["tables"][name]["bronze"] == "overwrite", self.files[name]
            fresh = {batch["file"]: batch["local"] for batch in state["batches"][name] if f"landing/new/{batch['file']}" in self.area.files and batch["file"] not in before}
            taken = dict(list(fresh.items())[-1:]) if whole else fresh
            self.files[name] = taken if whole and taken else before | taken
            found[name] = {"mode": "overwrite" if whole else "append", "new": "files", "files": list(taken), "files_not_loaded": [file for file in fresh if file not in taken], "replaced": 0,
                           "files_already_in_bronze": [], "rows_before": rows_in(before), "rows_added": rows_in(taken), "rows_after": rows_in(self.files[name]), "in_bronze": sorted(self.files[name])}
        return found

    def make_silver(self, plan, state, new, full):
        found, text = {}, self.area.items[f"{state['names']['silver_notebook']}.Notebook"]["text"]
        inside = re.search(r", compare=(\{.*?\})(?:, copied=True)?, columns=", text)  # the totals that it adds up to compare the three ways: the ones that the plan had when it was written
        for name, spec in plan["tables"].items():
            assert not new or plan["incremental"]["tables"][name]["silver"] == "merge", "this coffee only knows the merge that the guide proposes"
            before, rows = self.silver.get(name, []), sources.clean(list(self.files[name].values()), spec)
            first = full or name not in self.read
            fresh = self.files[name] if first else {file: path for file, path in self.files[name].items() if file not in self.read[name]}
            read = rows_in(fresh)
            if new and first:
                came = {"inserted": len(rows), "updated": 0, "deleted": len(before), "repeated_removed": read - len(rows)}
            elif new:
                there = {tuple(row[column] for column in spec["key"]): row for row in before}
                arrived = {tuple(row[column] for column in spec["key"]): row for row in (sources.clean(list(fresh.values()), spec) if fresh else [])}
                came = {"inserted": len(arrived.keys() - there.keys()), "updated": sum(key in there and there[key] != row for key, row in arrived.items()), "deleted": 0, "repeated_removed": read - len(arrived)}
            else:
                came = {"rows_saved": len(rows), "of_them_same_key_but_different": 0, "repeated_removed": read - len(rows)}
            found[name] = {"rows_read": read, "empty_removed": 0, "values_not_readable": {}, **came}
            if new:
                found[name] |= {"first": first, "rewritten": first, "mode": "overwrite" if first else "merge", "rows_before": len(before), "rows_after": len(rows), "gone": 0, "same_key_other_values_in_one_batch": 0}
                if plan["load"] == "copy":  # bronze has no notebook, and it is silver that says which files the copy brought
                    brought = [file for file in self.files[name] if file.startswith(f"{name}__")]
                    found[name] |= {"files_copied": [file for file in brought if file in fresh], "in_bronze": brought}
                if inside and not first and name == plan["gold"]["main"]:
                    sums = json.loads(inside.group(1))
                    found[name]["compare"] = {when: {"rows": len(those), **add_up(worked_out(those, sums, spec["columns"]), sums)} for when, those in (("before", before), ("arrived", list(arrived.values())), ("after", rows))}
                self.read[name] = list(self.files[name])
            self.changed |= first or bool(came.get("inserted") or came.get("updated"))
            self.silver[name] = rows
        if not new:
            self.read = {}  # its rows do not say from which file they came: the first load of new-data makes it again
        return found

    def make_gold(self, plan, state, new, full):
        gold, text = plan["gold"], self.area.items[f"{state['names']['gold_notebook']}.Notebook"]["text"]
        rows, columns = self.silver[gold["main"]], sources.all_columns(plan)
        for join in gold["joins"]:
            there = {row[join["lookup_column"]]: row for row in self.silver[join["table"]]}
            rows = [there.get(row[join["main_column"]], {}) | row for row in rows]
        joined = rows

        def added(sums):
            return [{column: row.get(column) for column in gold["by"]} | one for row, one in zip(rows, worked_out(rows, sums, columns))]
        written = re.search(r"^SUMS = (.+)$", text, re.MULTILINE)
        sums = dict(json.loads(written.group(1))) if written else {name: calculation for calculation, name in re.findall(r'^    F\.sum\(F\.expr\("(.+)"\)\)\.alias\("(.+)"\),$', text, re.MULTILINE)}
        compared = {name: calculation for calculation, name in re.findall(r'F\.sum\(F\.expr\("([^"]+)"\)\)\.alias\("([^"]+)"\)', re.search(r'^checks\["totals_in_silver"\] = (.+)$', text, re.MULTILINE).group(1))}
        why = "asked to load everything again" if full else f"{gold['main']} changed" if self.changed or self.gold is None else None
        if why or not new:
            self.gold, self.joined, self.changed = added(sums), joined, False
        groups = {tuple(row[column] for column in gold["by"]) for row in self.gold}
        return {"why_everything": why, "days_changed": None if why else 0, "rows_read": len(rows), "rows_saved": len(groups), "rows_added_by_the_joins": 0, "without_match": {join["table"]: 0 for join in gold["joins"]},
                "totals_in_silver": add_up(added(compared), compared), "totals_in_gold": add_up(self.gold, compared)}


def rows_in(files):
    """How many rows some files have, the repeated ones too."""
    return sum(len(sources.read(str(path))["rows"]) for path in files.values())


def worked_out(rows, sums, columns):
    """What the calculations that a notebook has inside, {name: calculation}, give in each row."""
    trees = {name: sources.parse(calculation.replace("`", ""), columns) for name, calculation in sums.items()}
    return [{name: sources.value_of(tree, row) or 0 for name, tree in trees.items()} for row in rows]


def add_up(rows, names):
    return {name: sum(row[name] for row in rows) for name in names}
