"""Read-only comparison of GitHub stack queries or ordered GitLab MR arrays."""
import json
import sys
from pathlib import Path


def snapshot(data, trunk):
    if not trunk:
        raise ValueError("missing trunk")
    if isinstance(data, list):
        if not data:
            raise ValueError("empty MR list")
        project = data[0]["target_project_id"]
        if type(project) is not int or project <= 0:
            raise ValueError("missing project identity")
        identity = ("gitlab", project)
        entries = []
        for index, mr in enumerate(data):
            if mr["source_project_id"] != project or mr["target_project_id"] != project:
                raise ValueError("unexpected project")
            if mr["state"] != "opened" or mr["draft"] is not False:
                raise ValueError("draft or inactive MR")
            entries.append((index, mr["iid"], mr["target_branch"], mr["source_branch"],
                            mr["sha"], mr["author"]["username"]))
    else:
        if data.get("errors"):
            raise ValueError("GraphQL error")
        stack = data["data"]["repository"]["pullRequest"]["stack"]
        nodes = stack["entries"]["nodes"]
        if not nodes or len(nodes) != stack["size"] or not stack["number"]:
            raise ValueError("incomplete stack")
        if stack.get("baseRefName", trunk) != trunk:
            raise ValueError("unexpected stack base")
        identity = ("github", stack["number"])
        entries = []
        for node in sorted(nodes, key=lambda n: n["position"]):
            pr = node["pullRequest"]
            if pr["state"] != "OPEN" or pr["isDraft"] is not False:
                raise ValueError("draft or inactive PR")
            entries.append((node["position"], pr["number"], pr["baseRefName"], pr["headRefName"],
                            pr["headRefOid"], pr["author"]["login"]))

    branches, ids = {trunk}, set()
    for position, number, base, head, revision, author in entries:
        if type(position) is not int or position != entries[0][0] + len(ids):
            raise ValueError("non-contiguous positions")
        if type(number) is not int or number <= 0 or number in ids:
            raise ValueError("invalid or duplicate change ID")
        if not all(isinstance(v, str) and v.strip() for v in (head, revision, author)):
            raise ValueError("missing branch, revision or author")
        if base != trunk or head in branches:
            raise ValueError("unexpected base or cycle")
        ids.add(number)
        branches.add(head)
        trunk = head
    return identity, entries


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: check_stack.py reviewed.json fresh.json trunk")
    try:
        a, b = [snapshot(json.loads(Path(file).read_text(encoding="utf-8-sig")), sys.argv[3])
                for file in sys.argv[1:3]]
    except (KeyError, ValueError, TypeError, AttributeError, OSError) as exc:
        sys.exit(f"Cannot verify active stack: {exc}")
    if a != b:
        sys.exit("Stack changed since review")
    print("Snapshots match. Verify live checks and authorization separately.")
