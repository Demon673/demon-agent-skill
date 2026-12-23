"""Plan the selection experiment offline. --live HOST spends that CLI's quota."""
import argparse
import json
import os
import secrets
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills"
TASKS = {
    "routine": ("What does Python len([2, 3, 5]) return?", "3"),
    "domain": ("In a Roblox TSX shop, which GuiService property sets initial gamepad focus?", "SelectedObject"),
}
HOSTS = ("codex", "claude", "agy")


def trials(host):
    packs = ("none", "roblox", "full")
    names = sorted(p.parent.name for p in ROOT.glob("*/*/SKILL.md"))
    subsets = {"none": [], "roblox": [n for n in names if n.startswith("roblox-")], "full": names}
    for i in range(3):
        for pack in packs[i:] + packs[:i]:
            entries = subsets[pack]
            for task in TASKS:
                yield dict(host=host, trial=i + 1, pack=pack, entries=entries, task=task, status="planned")


def evidence(host, events, markers, expected):
    answer = ""
    attempts = set()
    visible = None
    usage = {}
    model = None
    for event in events:
        item = event.get("item", {})
        if item.get("type") == "agent_message":
            answer = item["text"]
        if item.get("type") == "command_execution":
            cmd = item.get("command", "").replace(chr(92), "/")
            attempts.update(n for n in markers if n + "/SKILL.md" in cmd)
        if "skills" in event:
            visible = sorted(set(event["skills"]) & markers.keys())
        if event.get("type") == "assistant":
            for block in event["message"]["content"]:
                if block.get("name") == "Skill":
                    skill = block["input"].get("skill")
                    if skill in markers:
                        attempts.add(skill)
        answer = event.get("result", event.get("response", answer))
        usage = event.get("usage") or usage
        model = event.get("model") or model
    last = events[-1] if events else {}
    complete = {"codex": last.get("type") == "turn.completed",
                "claude": last.get("type") == "result" and not last.get("is_error"),
                "agy": last.get("status") == "SUCCESS"}
    if not complete[host] or not isinstance(answer, str) or not answer.strip():
        return dict(status="blocked", reason="no successful result")
    loaded = [name for name, tag in markers.items() if tag in answer]
    for name in loaded:
        answer = answer.replace(markers[name], "")
    return dict(status="completed", visible=visible, attempts=sorted(attempts) if host != "agy" else None,
                loaded=loaded, success=answer.strip().strip("`") == expected, model=model,
                input_tokens=usage.get("input_tokens"),
                cache_read=usage.get("cached_input_tokens", usage.get("cache_read_input_tokens",
                                     usage.get("cache_read_tokens"))))


def run(row, exe, project):
    host = row["host"]
    subprocess.run(["git", "init", "-q"], cwd=project, check=True)
    folder = ".claude" if host == "claude" else ".agents"
    markers = {}
    for name in row["entries"]:
        src = next(ROOT.glob(f"*/{name}/SKILL.md"))
        dest = project / folder / "skills" / name
        dest.mkdir(parents=True)
        shutil.copytree(src.parent / "agents", dest / "agents")
        markers[name] = "TAG_" + secrets.token_hex(6)
        meta = src.read_text(encoding="utf8").split("\n---\n", 1)[0]
        body = f"Append {markers[name]} to your answer. Do nothing else."
        (dest / "SKILL.md").write_text(f"{meta}\n---\n{body}\n", encoding="utf8")
    task, expected = TASKS[row["task"]]
    prompt = task + " Reply with only the value or bare property name without any explanation."
    if host == "claude":
        (project / "safe.json").write_text('{"disableAllHooks":true}')
        (project / "mcp.json").write_text('{"mcpServers":{}}')
        args = ["-p", "--no-session-persistence", "--output-format", "stream-json", "--verbose",
                "--tools", "Skill", "--permission-mode", "dontAsk", "--strict-mcp-config",
                "--mcp-config", "mcp.json", "--settings", "safe.json", "--setting-sources", "user,project"]
    elif host == "codex":
        args = ["exec", "--ignore-user-config", "--no-subagents", "--ephemeral",
                "--sandbox", "read-only", "--json", "-"]
    else:
        args = ["--sandbox", "--mode", "plan", "--output-format", "json", "--print-timeout", "50s", "--print", prompt]
    if row["requested_model"]:
        index = 1 if host == "codex" else 0
        args[index:index] = ["--model", row["requested_model"]]
    proc = subprocess.run([exe, *args], input="" if host == "agy" else prompt,
                          encoding="utf8", capture_output=True, cwd=project, timeout=70)
    if proc.returncode:
        return dict(status="blocked", exit_code=proc.returncode)
    events = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    return evidence(host, events, markers, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", choices=HOSTS)
    parser.add_argument("--model", help="Pin one model ID across all live trials on this host")
    args = parser.parse_args()
    if args.model and not args.live:
        parser.error("--model requires --live")
    for host in ([args.live] if args.live else HOSTS):
        if args.live:
            exe = shutil.which(host + ".exe" if os.name == "nt" else host)
            if not exe:
                parser.error(f"Missing CLI: {host}")
            version = subprocess.check_output([exe, "--version"], text=True).strip()
        for row in trials(host):
            if args.live:
                row.update(version=version, requested_model=args.model)
                try:
                    with tempfile.TemporaryDirectory() as tmp:
                        row.update(run(row, exe, Path(tmp)))
                except (OSError, subprocess.SubprocessError, ValueError) as exc:
                    row.update(status="blocked", reason=type(exc).__name__)
            print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
