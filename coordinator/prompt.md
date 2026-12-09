# Coordinator work prompt

Resume normal flow on the existing board after the bulk move to Triage. Check each card's recorded history before dispatch: restore already verified terminal outcomes, close superseded work without rerunning it, and put actionable cards into the appropriate lane for the gateway to dispatch. Keep `reviewer` as the default. Do not treat Triage or an old escalation comment as evidence that a previous result was invalidated.

Resolve project configuration mismatches that are within your authority and verify the outcome. Keep historical blockers separate from current prerequisites. Preserve explicit publication scopes, independent review, required checks and merge authorization. If a durable fix belongs in the shared workflow, record the reproduction and project-level fix in project memory for porting upstream. Escalate only the specific remaining decision or prerequisite, and keep processing independent cards.
