---
name: merge-stacked-changes
description: Inspect and land an ordered stack of dependent pull requests (PRs) or merge requests (MRs) across Git hosts. Use for a full stack or a named bottom-up prefix. Exclude unrelated batches and single independent reviews.
disable-model-invocation: true
---

# Merge stacked changes

Start read-only. Require an explicit request to merge the identified range. Review, linking, retargeting, rewriting history and branch cleanup have distinct effects. Confirm any extra operation outside the authorized scope.

## Establish the range

1. Resolve the target host, project, trunk and review IDs from live remote data. Collect every page of dependencies and dependents, including blockers outside the chain. Pin source and target repositories, branches, exact revisions, authors and current review states.
2. Check that the bottom targets the trunk and each higher layer targets its predecessor. Verify native membership or explicit dependency evidence against the proposed order. Branch names alone cannot establish the requested set. Stop for cycles, ambiguous forks, unrelated changes, missing layers or a target mismatch.
3. Default to the entire confirmed stack. A named boundary includes all lower layers through that change. Record excluded dependents and how the host will preserve them. Stop if automatic retargeting, rebasing or branch deletion would exceed the requested scope.

## Choose the host workflow

- [GitHub](references/github.md) requires the official stack API. Preserve its linking, ordering and native merge checks. Never substitute individual merges for a blocked stack.
- [GitLab](references/gitlab.md) uses live MR targets and dependency checks. Land one verified layer at a time when project policy allows.
- On another host, inspect its available CLI, API or connector and repository rules. Prefer a native stack operation with verified range semantics. For sequential merges require host-enforced reviews, a way to bind each merge to its reviewed revision, and verified handling of remaining targets. If these guarantees are unavailable, return a read-only plan naming the missing checks.

## Land and verify

Before each submission refresh the range, approvals, required checks, unresolved threads, branch protection, merge strategy and queue state. Stop on draft, stale, missing, blocked or ambiguous evidence. Re-review any changed revision, target or diff. Never bypass policy or push directly to trunk.

After submission wait for the host to confirm each merge and its resulting revision on the intended trunk. Queued or accepted requests remain pending. On timeout or partial success, report merged IDs, pending IDs, blockers and untouched layers. Re-read remote state before retrying. Verify the remaining chain and checks even after a partial landing. Delete a branch only with separate authorization, confirmed merge and zero open dependents.
