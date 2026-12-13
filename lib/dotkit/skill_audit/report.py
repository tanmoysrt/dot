"""Turn inventory and usage into one verdict per skill, and print the scorecard."""
import collections
import datetime
import json

NEW_DAYS = 14
WORSE_SHARE = 0.4
WORSE_MIN_RATED = 3
RARE_OPENS = 2
HEAVY_TOKENS = 2000
SUMS = ("opens", "sessions", "listing_tokens", "body_tokens", "corrections", "accepts", "interrupts", "rejections")
VERDICT_ORDER = ("worse", "unused", "rare", "heavy", "duplicate", "unreachable", "disabled", "new", "specialist", "used", "managed", "tool")
QUIET = ("used", "specialist", "managed", "tool", "new")
STATE_VERDICTS = {"plugin-tool": "tool", "unreachable": "unreachable", "disabled": "disabled", "managed": "managed"}
ADVICE = {
    "worse": "read the samples. If the skill caused them, fix its text or remove it",
    "unused": "remove it, or make it slash-only so its description leaves the list",
    "rare": "read the sample. If it loaded for a request that does not fit, narrow its description or make it slash-only",
    "heavy": "split the body into references that load only when needed",
    "duplicate": "keep one source for this name",
    "unreachable": "it never loads: move it one level up or delete it",
    "disabled": "uninstall the plugin when you do not plan to use it",
}


def verdicts(skills, uses, sessions):
    """Return one row per skill, most urgent first."""
    today = datetime.date.today()
    duplicates = duplicate_names(skills)
    rows = []
    for skill in skills:
        row = make_row(skill, uses[skill.id], sessions)
        row["verdict"] = STATE_VERDICTS.get(skill.kind) or usage_verdict(skill, row, age_days(skill.installed, today), skill.id in duplicates)
        rows.append(row)
    rows.sort(key=lambda row: (VERDICT_ORDER.index(row["verdict"]), -row["listing_cost"], -row["opens"]))
    return rows


def make_row(skill, use, sessions):
    return {
        "id": skill.id, "kind": skill.kind, "enabled": skill.enabled, "model_invocable": skill.model_invocable,
        "installed": skill.installed, "opens": use.opens, "sessions": len(use.sessions), "by_tool": dict(use.by_tool),
        "last_used": datetime.date.fromtimestamp(use.last).isoformat() if use.last else "",
        "listing_tokens": skill.listing_tokens, "listing_cost": skill.listing_tokens * sessions.get(skill.tool, 0),
        "body_tokens": skill.body_tokens, "corrections": use.corrections, "accepts": use.accepts, "interrupts": use.interrupts, "rejections": use.rejections,
        "samples": use.samples, "folder": skill.folder, "plugin": skill.plugin, "note": skill.note,
        "unread_references": [path for path in skill.references if not use.reference_reads[path]] if use.opens >= 3 else [],
    }


def usage_verdict(skill, row, age, duplicate):
    """Verdict for an enabled skill, from its use. A skill that gets corrected often is the most urgent."""
    rated = row["corrections"] + row["accepts"]
    if rated >= WORSE_MIN_RATED and row["corrections"] / rated >= WORSE_SHARE:
        return "worse"
    if duplicate:
        return "duplicate"
    if age < NEW_DAYS:
        return "new"
    return size_verdict(skill, row)


def size_verdict(skill, row):
    """For a skill old enough to judge: is it used enough to pay for its listing and its body?"""
    if row["opens"] == 0:
        return "tool" if skill.runs_alone else "unused"
    if row["opens"] <= RARE_OPENS and skill.model_invocable:
        return low_use_verdict(row)
    if row["body_tokens"] >= HEAVY_TOKENS and row["accepts"] == 0 and row["opens"] >= 3:
        return "heavy"
    return "used"


def low_use_verdict(row):
    """A skill opened once or twice. With no correction, it is a specialist that loads when its kind of request comes."""
    return "rare" if row["corrections"] else "specialist"


def age_days(installed, today):
    """Days since install. An unknown date counts as old, so the skill is judged and not hidden as new."""
    try:
        return (today - datetime.date.fromisoformat(installed[:10])).days
    except ValueError:
        return 999


def duplicate_names(skills):
    """Enabled skills of one tool that share a short name, such as dot:how and pstack:how."""
    groups = collections.defaultdict(list)
    for skill in skills:
        if skill.enabled and skill.kind not in ("managed", "plugin-tool"):
            groups[(skill.tool, (skill.names or [skill.name])[0].split(":")[-1])].append(skill.id)
    return {skill_id for ids in groups.values() if len(ids) > 1 for skill_id in ids}


# ---------- output ----------

def print_report(rows, sessions, days, show_all):
    print(f"Window: {days} days, {sum(sessions.values())} sessions ({', '.join(f'{tool} {count}' for tool, count in sessions.items())})")
    listing = sum(row["listing_tokens"] for row in rows if row["id"].startswith("claude:"))
    print(f"Claude Code skill list: about {listing} tokens in each session (estimate: characters / 4)\n")
    counts = collections.Counter(row["verdict"] for row in rows)
    print("  ".join(f"{name} {counts[name]}" for name in VERDICT_ORDER if counts[name]) + "\n")
    print(f"{'verdict':<11} {'skill':<44} {'opens':>5} {'sess':>4} {'last':>10} {'list tok':>8} {'body tok':>8} {'fix/ok/int/rej':>14}")
    for row in grouped(rows):
        if show_all or row["verdict"] not in QUIET:
            print_row(row)
    if not show_all and counts["new"]:
        idle = sum(1 for row in rows if row["verdict"] == "new" and not row["opens"])
        print(f"\nnew: {counts['new']} skills installed less than {NEW_DAYS} days ago are not judged ({idle} with 0 opens). See them with --all.")
    for name in ADVICE:
        print_group(name, [row for row in rows if row["verdict"] == name])
    print_unread(rows)


def print_row(row):
    rating = f"{row['corrections']}/{row['accepts']}/{row['interrupts']}/{row['rejections']}"
    print(f"{row['verdict']:<11} {row['id'][:44]:<44} {row['opens']:>5} {row['sessions']:>4} {row['last_used'] or '-':>10} "
          f"{row['listing_tokens']:>8} {row['body_tokens']:>8} {rating:>14}")


def print_group(name, rows):
    if not rows:
        return
    print(f"\n{name}: {ADVICE[name]}")
    for row in grouped(rows):
        print(f"  {row['id']}  ({where(row)})")
        for sample in row["samples"][:3]:
            print(f"    > {sample}")


def where(row):
    if row["note"]:
        return row["note"]
    return f"plugin {row['plugin']}" if row["plugin"] else row["folder"]


def print_unread(rows):
    unread = [(row["id"], path) for row in rows if row["verdict"] == "used" for path in row["unread_references"]]
    if unread:
        print("\nreferences never read in a used skill: check whether they still help")
    for skill_id, path in unread:
        print(f"  {skill_id}  {path}")


def grouped(rows):
    """Fold the skills of one disabled plugin, or of one unreachable folder, into one row with a count."""
    folded, order = {}, []
    for row in rows:
        key = group_key(row)
        if key is None:
            order.append(row)
            continue
        if key not in folded:
            folded[key] = dict(row, count=0, samples=[], **{field: 0 for field in SUMS})
            order.append(folded[key])
        total = folded[key]
        total["count"] += 1
        total["last_used"] = max(total["last_used"], row["last_used"])
        for field in SUMS:
            total[field] += row[field]
    for key, total in folded.items():
        total["id"] = f"{key} ({total['count']} skills)"
    return order


def group_key(row):
    if row["verdict"] == "disabled" and row["plugin"]:
        return f"claude:{row['plugin']}"
    if row["verdict"] == "unreachable":
        return row["id"].split("/")[0] + "/*"
    return None


def save(rows, sessions, days, path):
    with open(path, "w") as file:
        json.dump({"days": days, "sessions": dict(sessions), "skills": rows}, file, indent=1)
    print(f"\nFull data: {path}")
