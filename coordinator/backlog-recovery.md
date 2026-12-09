# Backlog recovery follow-ups

- PR #74 / t_000af319: Project policy now admits upstream main as a PR base. Native dispatch still reports `respawn_guarded: active_pr` for this previously published card after Ready. The draft must be preserved. Shared follow-up: provide a supported, auditable rework transition for a named worker continuing a verified existing draft, without weakening duplicate-publication protection.
- PR #73 / t_5809c288: exact-head CI remains a distinct completion requirement; do not treat local test evidence as CI or silently change its contract.
- t_f892f89f: scratch repository is admitted, but scratch-only App scope for both managed Git and gh is not verified. Do not equate local admission with token scope. Three production cards depend on this validation and retain their individual retry conditions.
- Bulk Triage recovery: the supported completion verb refuses direct Triage-to-Done even when historical completion exists. Archived settled historical cards without rerunning or deleting them. Consider an audited restore operation upstream if needed again.
