# V28 Independent Paired Audit

The 10 frozen tasks were evaluated from the same candidate workspaces. Stop and VGBC use the same visible-verifier decision. All ten visible-verifier decisions were Pass, so VGBC takes the Stop action for every row.

The Stop column uses the repository-specific official V28 hidden ledger after environment recovery. Fixed uses the generated one-stage repair patch and the same designated test contract. Environment-only failures from the first, unrepaired run are excluded.

Mapped outcomes

- Stop: 7/9 pass
- VGBC: 7/9 pass
- Fixed: 4/9 pass
- Fixed regressions relative to Stop: 3
- Fixed rescues relative to Stop: 0
- Unmapped: 1 task, excluded from pass-rate claims

The paired result supports the deployment interpretation that binary gating preserves the validated baseline here, while unconditional repair introduces avoidable regressions. The result is confirmatory and is kept separate from the earlier 82-, 146-, 190-, and 200-state archives.
