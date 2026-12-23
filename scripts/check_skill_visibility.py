#!/usr/bin/env python3
"""Read declared skill visibility from source and optionally compare an isolated project."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import yaml

SOURCE = Path(__file__).resolve().parents[1] / "skills"
NOTICE = (
    "Declared defaults only, no runtime discovery tested. Codex uses policy.allow_implicit_invocation "
    "(default true) and explicit invocation. Claude uses disable-model-invocation (false) and "
    "user-invocable (true). Antigravity uses disable-slash-command (false). Its model invocation "
    "is unknown, with no confirmed switch to enforce manual-only."
)


def metadata(folder):
    entry = folder / "SKILL.md"
    if entry.is_symlink():
        raise ValueError("linked SKILL.md")
    match = re.match(r"^---\n(.*?)\n---(?:\n|$)", entry.read_text(encoding="utf-8-sig"), re.S)
    data = yaml.safe_load(match[1]) if match else None
    if not isinstance(data, dict) or not isinstance(data.get("name"), str) or not data["name"].strip():
        raise ValueError("missing skill name")
    return data


def flag(data, key, default):
    if not isinstance(data, dict) or not isinstance(data.get(key, default), bool):
        raise ValueError(f"invalid {key}")
    return data.get(key, default)


def declarations(folder, data):
    config = yaml.safe_load((folder / "agents/openai.yaml").read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError("invalid Codex metadata")
    implicit = flag(config.get("policy", {}), "allow_implicit_invocation", True)
    automatic = not flag(data, "disable-model-invocation", False)
    visible = flag(data, "user-invocable", True)
    slash = not flag(data, "disable-slash-command", False)
    claude = "user+auto" if automatic else "manual-only"
    if not visible:
        claude = "model-only" if automatic else "disabled"
    return {"name": data["name"], "Codex": "user+auto" if implicit else "manual-only",
            "Claude": claude, "Antigravity": "slash+unknown" if slash else "hidden+unknown"}


def fingerprint(folder):
    """Compare scripts and references too. Do not follow links inside a skill."""
    files = {}
    for child in folder.iterdir():
        if child.name in {".git", "__pycache__", "node_modules"} or child.suffix == ".pyc":
            continue
        if child.is_symlink() or getattr(child, "is_junction", lambda: False)():
            raise ValueError("nested link")
        if child.is_dir():
            files[child.name] = fingerprint(child)
        elif child.is_file():
            files[child.name] = hashlib.sha256(child.read_bytes()).hexdigest()
    return files


def compare(project, sources, issues, expected):
    if not project.is_dir():
        raise ValueError("project directory does not exist")
    present = {}
    for location in (".agents/skills", ".claude/skills"):
        root = project / location
        seen = set()
        if not root.resolve().is_relative_to(project):
            issues.append(f"{location}: external directory skipped")
            continue
        for child in sorted(root.iterdir()) if root.is_dir() else ():
            label = f"{location}/{child.name}"
            try:
                folder = child.resolve()
                if not folder.is_relative_to(project) and folder not in sources.values():
                    raise ValueError("external link skipped")
                if not folder.is_dir() and child.name not in sources:
                    continue
                name = metadata(folder)["name"]
                if name not in sources and child.name not in sources:
                    continue
                if name in seen:
                    issues.append(f"{label}: duplicate name {name}")
                if name in sources:
                    seen.add(name)
                if name != child.name:
                    issues.append(f"{label}: name collision with {name}, possible override")
                if name in sources and folder != sources[name] and fingerprint(folder) != fingerprint(sources[name]):
                    issues.append(f"{label}: content drift, possible override of {name}")
            except (OSError, ValueError, yaml.YAMLError) as error:
                if child.name in sources or child.name in expected:
                    issues.append(f"{label}: {error}")
        present[location] = seen
    installed = set().union(*present.values())
    for missing in sorted(set(expected) - installed):
        issues.append(f"missing expected skill {missing}" if missing in sources else f"unknown source skill {missing}")
    shared = sorted(set.intersection(*present.values())) if len(present) == 2 else []
    return sorted(installed), shared


def inspect(source=SOURCE, project=None, expected=()):
    sources, rows, issues = {}, [], []
    for entry in sorted(source.glob("*/*/SKILL.md")):
        folder = entry.parent
        try:
            data = metadata(folder)
            name = data["name"]
            if name in sources or name != folder.name:
                issues.append(f"{folder.name}: duplicate or mismatched source name {name}")
            sources[name] = folder
            row = declarations(folder, data)
            rows.append(row)
            if (row["Codex"] == "user+auto") != (row["Claude"] in {"user+auto", "model-only"}):
                issues.append(f"{name}: model policy mismatch")
        except (OSError, ValueError, yaml.YAMLError) as error:
            issues.append(f"{folder.name}: {error}")
    if not rows:
        issues.append("No readable source skills")
    installed, shared = compare(project.resolve(), sources, issues, expected) if project is not None else (None, [])
    summary = None
    if installed is not None:
        summary = f"Matched {len(installed)} source skills in project" if installed else "No matching source skills in project"
    counts = {host: Counter(row[host] for row in rows) for host in ("Codex", "Claude", "Antigravity")}
    visible = {host: modes["user+auto"] + modes["manual-only"] + modes["slash+unknown"]
               for host, modes in counts.items()}
    return {"notice": NOTICE, "skills": rows, "counts": counts, "user_visible": visible,
            "project_summary": summary, "project_skills": installed, "shared_project_names": shared, "issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Compare only .agents/skills and .claude/skills in this project")
    parser.add_argument("--expect", action="append", default=[], metavar="NAME",
                        help="Require this skill in either project directory. Repeat for additional names.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.expect and args.project is None:
        parser.error("--expect requires --project")
    try:
        report = inspect(project=args.project, expected=args.expect)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(NOTICE)
        print(f"{len(report['skills'])} source skills. User-visible by declaration:")
        for host, total in report["user_visible"].items():
            modes = ", ".join(f"{count} {mode}" for mode, count in report["counts"][host].items())
            print(f"  {host} {total} visible ({modes})")
        print(f"{'Skill':34} {'Codex':14} {'Claude':14} Antigravity")
        for row in report["skills"]:
            print("{name:34} {Codex:14} {Claude:14} {Antigravity}".format(**row))
        if report["project_summary"]:
            print(report["project_summary"], ", ".join(report["project_skills"]))
        if report["shared_project_names"]:
            print("Present in both project roots:", ", ".join(report["shared_project_names"]))
        for issue in report["issues"]:
            print("! " + issue)
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
