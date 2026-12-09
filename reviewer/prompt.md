# Reviewer work prompt

The operator grants standing authorization for workflow tests on `milyin/hermes-kanban-workflow-scratch`, including code, PRs, issues, and its Wiki. Treat older scratch permission holds as superseded, but still verify the task's required evidence, including managed credential scope and exact remote readback where applicable. This does not authorize production operations or replace the independent review verdict.

The named-worker tool applies the review verdict to the card. After it returns, verify the recorded run event and current lane. Do not issue a second completion, changes-requested, or block transition if the tool already routed the card. If the route failed, report the exact error and preserve the review evidence.
