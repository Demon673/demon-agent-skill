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


def safe_env(env=os.environ):
    return {k: v for k, v in env.items()
            if not k.upper().startswith("GIT_")
            and not any(part in k.upper() for part in ("KEY", "SECRET", "TOKEN", "PASSWORD"))}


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
    catalog = {p.parent.name for p in ROOT.glob("*/*/SKILL.md")}
    answer = ""
    attempts = set()
    visible = None
    usage = {}
    model = None
    for event in events:
        item = event.get("item") or {}
        if item.get("type") == "agent_message":
            answer = item["text"]
        if item.get("type") == "command_execution":
            cmd = item.get("command", "").replace(chr(92), "/")
            attempts.update(n for n in catalog if n + "/SKILL.md" in cmd)
        if "skills" in event:
            visible = sorted(s for s in event["skills"] if s.rsplit(":", 1)[-1] in catalog)
        if event.get("type") == "assistant":
            for block in event["message"]["content"]:
                if block.get("name") == "Skill":
                    skill = block["input"].get("skill")
                    if skill and skill.rsplit(":", 1)[-1] in catalog:
                        attempts.add(skill)
        answer = event.get("result", event.get("response", answer))
        usage = event.get("usage") or usage
        model = event.get("model") or model
    last = events[-1] if events else {}
    complete = {"codex": last.get("type") == "turn.completed",
                "claude": last.get("type") == "result" and not last.get("is_error"),
                "agy": last.get("status") == "SUCCESS"}
    answer = answer if isinstance(answer, str) else ""
    loaded = [name for name, tag in markers.items() if tag in answer]
    for name in loaded:
        answer = answer.replace(markers[name], "")
    observed = dict(
        visible=visible, attempts=sorted(attempts) if host != "agy" else None,
        unexpected=sorted((set(visible or []) | attempts) - markers.keys()) if visible is not None or attempts else None,
        loaded=loaded, model=model, input_tokens=usage.get("input_tokens"),
        cache_read=usage.get("cached_input_tokens", usage.get("cache_read_input_tokens",
                             usage.get("cache_read_tokens"))))
    if not complete[host] or not answer.strip():
        return dict(observed, status="blocked", reason="no successful result")
    return dict(observed, status="completed", success=answer.strip().strip("`") == expected)


def run(row, exe, project):
    host = row["host"]
    subprocess.run(["git", "init", "-q"], cwd=project, env=safe_env(), check=True)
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
    model = ["--model", row["requested_model"]] if row["requested_model"] else []
    if host == "claude":
        (project / "safe.json").write_text('{"disableAllHooks":true}')
        (project / "mcp.json").write_text('{"mcpServers":{}}')
        args = [*model, "-p", "--no-session-persistence", "--output-format", "stream-json", "--verbose",
                "--tools", "Skill", "--permission-mode", "dontAsk", "--strict-mcp-config",
                "--mcp-config", "mcp.json", "--settings", "safe.json", "--setting-sources", "user,project"]
    elif host == "codex":
        args = ["exec", *model, "--ignore-user-config", "--no-subagents", "--ephemeral",
                "--sandbox", "read-only", "--json", "-"]
    else:
        args = [*model, "--sandbox", "--mode", "plan", "--output-format", "json", "--print-timeout", "50s", "--print", prompt]
    try:
        proc = subprocess.run([exe, *args], input="" if host == "agy" else prompt,
                              encoding="utf8", capture_output=True, cwd=project, timeout=70, env=safe_env())
        raw, code = proc.stdout, proc.returncode
    except subprocess.TimeoutExpired as exc:
        raw, code = (exc.stdout or b"").decode("utf8", errors="replace"), None
    events = []
    invalid = False
    for line in raw.splitlines():
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except ValueError:
            invalid = True
    try:
        result = evidence(host, events, markers, expected)
    except (AttributeError, KeyError, TypeError):
        result, invalid = {}, True
    if code != 0 or invalid:
        result.pop("success", None)
        result.update(status="blocked", exit_code=code, timed_out=code is None, invalid_output=invalid)
    return result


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
            version = subprocess.check_output([exe, "--version"], text=True, env=safe_env(), timeout=15).strip()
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
