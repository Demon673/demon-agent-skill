## Publish the GIF

Perform this step only when the task includes attaching the GIF to a pull request.

Keep PR media in ignored local output and the repository host's native attachment storage. Creating or pushing a media-only Git branch requires an explicit user request.

1. Identify the actual repository host, existing authenticated client, native attachment API or upload UI, and file-size limits. A missing `gh --attach` capability is a client limitation; check the actual host's attachment workflow.
2. Immediately before uploading, compare the demonstrated pull request's live head (or its pushed branch tip before PR creation) with the commit recorded beside the artifact. Re-record when the demonstrated tree changed. A tooling PR may embed a clearly labeled example from another PR; identify that source PR and use its live head for these checks.
3. Upload through the host's native attachment workflow. Embed the returned media URL in the PR body using supported image or video syntax. Confirm a reused attachment belongs to the intended PR and matches the verified local artifact.
4. Re-read the live head and body after publication. Require the head to remain at the recorded commit, confirm that the body references the uploaded attachment, and inspect the rendered PR to verify inline display. Fetch the attachment through the intended authenticated reader path and check its response, media type, byte size, and checksum. A body containing Markdown or an anonymous `404` alone does not verify display.

When upload tooling, authentication, permissions, or host limits prevent publication, retain the verified local artifact and report attachment publication as pending with the concrete blocker. Continue independent authorized work and keep publication status separate from recording and code checks. Credentials stay in the host's normal authentication flow.

### Attach with gh

`gh --attach` requires `gh` v2.99.0 or later (`gh --version`), a repository on GitHub.com or GitHub Enterprise Cloud — GitHub Enterprise Server is not supported — write access to the repository, and a GIF at or below 10 MB. The [v2.99.0 release](https://github.com/cli/cli/releases/tag/v2.99.0) records the supported platforms. Confirm the verified artifact fits that limit; when it does not, shrink it with `--max-width`, then `--colors` or `--fps`, before attaching.

Write the GIF into the body file as an ordinary local-path reference, using the same path passed to `--attach`; `gh` rewrites the reference in place to the uploaded URL, keeping its position and alt text:

```markdown
![<alt text>](<path/to/demo.gif>)
```

After the live-head check, attach:

```sh
gh pr create --body-file <body.md> --attach <path/to/demo.gif>     # new pull request
gh pr edit <pr> --body-file <body.md> --attach <path/to/demo.gif>  # existing pull request
```

`--attach` is repeatable but refuses the same file twice. A GIF the body does not reference is appended at the end, where alt text set on the flag (`--attach '<path>#<alt text>'`) applies; a rewritten reference keeps the body's alt text. Complete the publication checks above.

### Attach on Gitea and other hosts

Use the current host's attachment client or documented API. Gitea provides [issue attachment uploads](https://docs.gitea.com/api/operations/issue-create-issue-attachment/) at `POST /api/v1/repos/{owner}/{repo}/issues/{index}/assets`; a PR uses its issue index. Send the verified file as the multipart `attachment` field and embed the returned `browser_download_url`. Confirm the endpoint and allowed media types against the target server's API documentation. A JSON-only CLI request is insufficient for multipart file upload; use an authenticated client that supports it or report publication pending.

Use the same native-attachment and rendered-display checks on other hosts. Keep existing published media references intact until replacements have been uploaded and verified; historical media cleanup is separate from recording a new demo.
