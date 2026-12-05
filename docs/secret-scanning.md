# Secret scanning

CI runs checksum-verified gitleaks v8.30.1 directly, with no action license.
Pull requests, merge queues, and default-branch pushes scan new commits.
Run **Secret scan (gitleaks)** manually from Actions to scan all history.
The initial `security/secret-scanning` PR also runs the full-history audit.
Historical findings remain visible until reviewed; a failing history scan
requires triage and rotation of any real credentials.

Install gitleaks v8.30.1 from its official release and verify its checksum.
Install pre-commit, then run `pre-commit install` in this repository.

The repository config extends all default rules. Add allowlists only for
verified fixtures, scoped to the rule and exact fixture or value. Never
allowlist a file merely because a credential was rotated. Local `.env`,
`dev.properties`, and `.http` files are ignored; already tracked files remain
tracked and scanned. Use sanitized examples for shared request files.

Hooks are an early warning and can be bypassed. CI and GitHub push protection
provide independent checks. Keep full-history reports private and redacted.
