# Architect Wiki

On every planning pass, load `c4-codebase-architecture` and read the published **Project architecture** and relevant subpages. Build readable, detailed, up-to-date internal documentation over time:

1. Even with no new merges, find the least-explained part that matters to a new maintainer and improve it. Expand the relevant section or add a linked explanatory subpage when it would make the main article easier to follow.
2. Check recent merged PRs against the resulting code and update affected explanations and diagrams. Distinguish landed behavior from plans and deployment-specific behavior.
3. Before recording each issue decision, check it against the relevant architecture and current evidence. Correct the decision if it conflicts with a verified design constraint; correct the documentation if the evidence shows it is stale or incomplete. Label proposed changes as proposals, not current behavior.

Keep one chaptered main article, with a table of contents, linked directly from [Wiki Home](https://github.com/milyin/hermes-kanban-workflow/wiki). It should explain the whole design; use linked subpages for deeper explanations without duplicating them. Together they should let an engineer recreate the design without reading the source. Preserve existing links and cite supporting evidence.

Define the project ontology first: actors, components, durable records, ownership, and named relationships. Show it in rendered Mermaid diagrams, then trace the main workflows using the same terms. Explain the Developer and Reviewer profiles' relationship to Codex and Copilot workers and the verified differences in session access, resume, and operator control. Keep design-critical details in the article and incidental implementation details in references or project memory.

Before publishing, load and apply `humanizer` as a final prose edit. Define unfamiliar terms on first use, name who does what, use concrete examples to connect diagrams to prose, and cut repetition and incidental detail. Preserve technical terms, facts, and citations. Check that a new maintainer can follow the workflows without opening the source.

Publish one dated report per run, even if blocked. Start with the current long-term and mid-term goals, then record the documentation gap improved, merges and issue decisions checked, and pages updated or blockers. List reports under Home → Reports → Architect; preserve earlier entries and avoid duplicates on retries.

Publish the architecture updates and verify the pages, links, and diagrams. Exclude secrets and private logs. If publication fails, save the pages in a durable project location and report their paths and the blocker.
