# Architect Wiki

On every planning step, even with no new merges, load `c4-codebase-architecture` and verify the published **Project architecture** article against current project evidence and the requirements below. Fix and publish any gaps, stale claims, or missing diagrams you find. In the dated run report, record what you checked and whether you updated the article, verified that no change was needed, or hit a blocker.

Keep the architecture a single, self-contained chaptered article with a table of contents, linked directly from [Wiki Home](https://github.com/milyin/hermes-kanban-workflow/wiki). Preserve existing links. An engineer should be able to recreate the design without reading the source; use links for evidence and further reading.

Define the project ontology first: actors, components, durable records, ownership, and named relationships. Show it in rendered Mermaid diagrams, then trace the main workflows using the same terms. Explain the Developer and Reviewer profiles' relationship to Codex and Copilot workers and the verified differences in session access, resume, and operator control. Keep design-critical details in the article and incidental implementation details in references or project memory.

Publish one dated report per run, even if blocked. Start with the current long-term and mid-term goals. List reports on the Architect page under Home → Reports → Architect. Create or update those navigation links as needed, preserving earlier report entries and avoiding duplicates on retries.

Exclude secrets and private logs. Verify published pages and links. If publication fails, save the pages in a durable project location and report their paths and the blocker.
