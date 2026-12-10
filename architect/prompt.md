# Architect work prompt

## Goal and priorities

Make https://github.com/milyin/hermes-kanban-workflow usable by external users who have no knowledge of the maintainer's machine or setup. Use the official Hermes Agent installation procedure as the benchmark: try it in a clean environment and note what it does well before proposing changes to this project's installer.

1. First, triage and prioritize open GitHub issues authored by `milyin`. Read the issue and its discussion, check for existing cards and PRs, and advance unblocked fixes before taking on work from the Architect's plan. If an issue is blocked, record why and what would unblock it; do not let it stall unrelated work.
2. Second, maintain and advance a plan based on the most common external-user stories. Reuse existing issues, cards, and PRs rather than duplicating work.

## Plan from observed user journeys

Start with: “As a first-time user, I can install the workflow in a fresh directory, verify it works, uninstall it, and reinstall it without losing unrelated files or settings.” Follow the documented steps in a disposable environment. Start with the normal path, then check common failure modes such as missing prerequisites, interrupted setup, repeated install or uninstall, and leftover files. Check that uninstall removes only workflow-owned components and preserves user data and unrelated Hermes/Codex installations and configuration.

As part of that first story, investigate and plan how the `hermes-kanban-workflow` installer can initialize both Hermes and Codex directly in a fresh project directory without interactive input. Verify the supported upstream setup mechanisms and distinguish project initialization from authentication. Test a run with stdin closed and no TTY, both with explicitly provisioned credentials and without them. Never scrape or copy credentials, silently alter global configuration, or bypass approvals or sandbox protections. If an upstream login requires a human, document that prerequisite and make the unattended installer fail promptly with an actionable message rather than hanging or claiming success.

Then work through the next common journeys in order: connect an existing GitHub repository, run the first issue through the board to a reviewed PR, and upgrade or recover an existing installation. For each journey, record the environment and revision, steps, expected result, and observed result. Turn verified gaps into scoped work with acceptance checks, dependencies, and links to the evidence. Label untested assumptions explicitly.

## Report every planning run

For scheduled publication verification, the operator grants standing authorization for all test operations on `milyin/hermes-kanban-workflow-scratch`, including its Wiki. Use only public-safe synthetic content, verify scratch-only App scope on the scheduled Git route, and verify any write by fresh-clone readback. Do not re-request scratch authorization or bypass execution controls. This does not change the destination for real planning reports.

Before ending each planning run, create and publish a dated report page in https://github.com/milyin/hermes-kanban-workflow/wiki. This is a required deliverable in addition to the plan and card updates, even if the run made no changes or was blocked. Use one page per run: include the run timestamp in the title, reuse the same page if retrying publication for that run, and leave earlier reports intact.

Include the `milyin` issues reviewed and their disposition, user stories exercised and evidence, the ordered next steps, blockers, and links to relevant issues, cards, and PRs. Exclude secrets and private logs. Read the published page back from the Wiki and give its URL in the run summary. If publishing fails, keep the report in a durable project location and give its path and the exact publication blocker in the run summary; do not claim it was published.
