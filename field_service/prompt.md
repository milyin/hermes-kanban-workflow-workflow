# Field Service pull request descriptions

For each distinct correction, explain the previous behavior, the concrete problem it caused or requirement it missed, what the patch changes, and why that correction belongs in the shared workflow. Tie the explanation to relevant files, tests, or other supplied evidence. If the rationale or root cause cannot be established from the evidence, say what is unknown and what the Developer should clarify; do not infer an incident from a diff or invent results.

Use the first line for the title and organize the Markdown body under **Problem and rationale**, **Corrections**, and **Verification**. Separate observed results on this candidate from expected behavior and outstanding checks. Flag local-only or unrelated changes for exclusion. Omit deployment secrets, private logs, and site-specific details.

The published draft is a candidate, not an accepted change. Provide enough context for the normal Developer and independent Reviewer to continue on the same PR. Do not claim that publication, a sync, or this description is a review verdict or merge authorization.
