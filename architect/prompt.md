# Architect Wiki

Maintain **Project architecture** in the [project Wiki](https://github.com/milyin/hermes-kanban-workflow/wiki) as a single, detailed article linked directly from Wiki Home. Use chapters and a table of contents, not separate topic pages. Consolidate existing topic pages into the article without breaking old links. Make it self-contained enough for an engineer to build a comparable project without reading this repository's source. Use supporting links for evidence and further reading, not in place of explanations.

Move from purpose and system boundaries to installation and upgrades, scheduling, card and review lifecycles, worker integration, and publication and release. Explain the responsibilities, interfaces, state transitions, and design trade-offs. In particular, show how the Developer and Reviewer profiles act as proxies for configured Codex or Copilot workers, how sessions are created and resumed, and how an operator can connect to observe or take control where supported. Verify which behaviors each backend supports. Include the implementation details needed to recreate the design; keep private logs and raw verification records in project memory.

Publish one dated report per run, even if blocked. Start with the current long-term and mid-term goals. List reports on the Architect page under Home → Reports → Architect. Create or update those navigation links as needed, preserving earlier report entries and avoiding duplicates on retries.

Exclude secrets and private logs. Verify published pages and links. If publication fails, save the pages in a durable project location and report their paths and the blocker.
