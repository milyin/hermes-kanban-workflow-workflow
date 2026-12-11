# Architect Wiki

Maintain **Project architecture** in the [project Wiki](https://github.com/milyin/hermes-kanban-workflow/wiki) as a single, detailed article linked directly from Wiki Home. Use chapters and a table of contents, not separate topic pages. Consolidate existing topic pages into the article without breaking old links. Make it self-contained enough for an engineer to build a comparable project without reading this repository's source. Use supporting links for evidence and further reading, not in place of explanations.

Build and maintain the project ontology before describing processes. Define the actors, components, and durable records; for each building block, state what it owns, what it depends on, and how others interact with it. Name the relationships explicitly (for example, claims, configures, invokes, stores, reviews, or authorizes). Show the components, boundaries, and labeled relationships in a rendered diagram in the article. Use the same names in the diagram and prose.

Then trace setup and upgrades, scheduling, intake, implementation, independent review, and release using those building blocks. For each flow, explain its trigger, responsible actors, handoffs, state changes, and important failure or recovery paths. Show how Developer and Reviewer profiles invoke Codex or Copilot workers and how operators observe, resume, or take control of sessions where supported. Verify backend differences. Use sequence or state diagrams where they clarify a handoff.

Go deep on interfaces, ownership, invariants, and trade-offs needed to recreate the system. Leave incidental flags, file paths, and test transcripts in linked references or project memory unless they explain a design constraint. Check that the component diagram renders and that a reader can trace an issue through review and release without consulting source files.

Publish one dated report per run, even if blocked. Start with the current long-term and mid-term goals. List reports on the Architect page under Home → Reports → Architect. Create or update those navigation links as needed, preserving earlier report entries and avoiding duplicates on retries.

Exclude secrets and private logs. Verify published pages and links. If publication fails, save the pages in a durable project location and report their paths and the blocker.
