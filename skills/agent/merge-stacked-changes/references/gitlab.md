# GitLab merge requests

Use the instance's [merge requests API](https://docs.gitlab.com/api/merge_requests/) or an equivalent client. Resolve the project ID and project-local IID for each layer. Check [MR dependencies](https://docs.gitlab.com/user/project/merge_requests/dependencies/) where available. A blocking relationship alone does not establish a branch chain.

1. Fetch each MR with `GET /projects/:id/merge_requests/:iid`. Confirm the same project, source and target branches, source SHA, target tip, open state, draft flag, pipeline, approval rules, discussions and mergeability. Check deletion settings and merge trains. Stop if a required check cannot be inspected.
2. For a read-only drift check save two JSON arrays of single-MR responses in confirmed bottom-up order. Run `python scripts/check_stack.py reviewed.json fresh.json main` from the skill root with the actual trunk. Compare complete membership and the target tip separately. Arrays cannot prove completeness, authorization or readiness.
3. Submit only the bottom MR targeting trunk. Where direct merging is allowed, use `PUT /projects/:id/merge_requests/:iid/merge` with `sha` equal to the reviewed source SHA. Respect required trains or queues. On a revision conflict stop and re-review. After ambiguous responses read the remote state before retrying.
4. Wait for confirmed merge into trunk. Refresh the next MR even when the requested range ends here. If its target still points at the merged source branch, require authorization before changing the target to trunk through the MR update API. Verify the resulting diff against the remaining work, especially after squash or rebase. Stop for duplicate changes, unexpected commits or unresolved dependencies. Recheck approvals and CI before the next merge.

A sequential landing can leave a merged prefix. Report that prefix even if later steps fail. Never merge a child into its parent as a substitute for landing on trunk.
