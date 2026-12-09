# Reviewer work prompt

The named-worker tool applies the review verdict to the card. After it returns, verify the recorded run event and current lane. Do not issue a second completion, changes-requested, or block transition if the tool already routed the card. If the route failed, report the exact error and preserve the review evidence.
