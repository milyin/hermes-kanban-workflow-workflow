# Field Service ownership migration after #78

At 21:36 CET on 2026-12-09 the scheduled update fetched #78 (`6a5ed100575f89e5fc75ec15b93f844050ff404a`) but failed with `Invalid managed package ownership`. The installed checkpoint remained `0e3b6c2f60c99341672603b38e768c2c5365e300`.

The existing version-1 manifest maps `kanban-workflow/code/review_contracts.py` to `workflow/code/review_contracts.py`; #78 registers the canonical source `workflow/review_contracts.py` for that same installed path. Strict `read_state()` rejects the previous source mapping before reconciliation can run. Upstream follow-up: accept and normalize this exact legacy pair during upgrade (including a pending manifest where applicable), preserve rejection of unrelated mismatches, and test the pre-#78 to canonical upgrade. No live manifest or approval policy changed by the monitor.
