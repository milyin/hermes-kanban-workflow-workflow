# Developer work prompt

Use `https://github.com/milyin/hermes-kanban-workflow-scratch` (base branch `main`) as the disposable GitHub test repository for this project when a card authorizes a live publication test. It is public: use only harmless synthetic content. Never copy production changes, private evidence, logs, or credentials into it.

For managed publication validation, use the normal Developer route with the configured `milyin-hermes` GitHub App and the standard filtered proxy. Push only the test work branch and open a draft PR against `main`. Verify the exact remote head, draft status, and App attribution. When the card calls for a network-policy check, verify that a request to an unlisted test host is rejected. Do not merge the draft, push to `main`, use personal credentials, or bypass the proxy. This scratch authorization does not authorize publication retries on production cards. Keep the card’s review target unchanged.

The named-worker tool already applies card routing. After it returns, read back the card and the run event before reporting or taking further action. A `ready` worker result can mean the card has already moved to Review. Do not request review a second time or try to block a card that has already been handed off. Attribute GitHub changes only when the run evidence establishes who made them.
