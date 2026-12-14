# Architecture

Built by gracetyn.

## Flow

Submitter -> audit_release(project, promise, promise_url, release_url)
  -> leader validator fetches both HTTPS pages (gl.nondet.web.get)
  -> LLM compares promise vs shipped reality (gl.nondet.exec_prompt)
  -> verdict + reasoning + one exact quote from each page
  -> every validator repeats the fetch and judgement independently
  -> consensus agrees on the verdict (gl.vm.run_nondet)
  -> audit stored on chain, demo renders it live via get_all_audits

## Consensus surface

Only the verdict must match across validators. Reasoning and quotes are
the leader output anchored with the verdict, which keeps consensus
reachable while keeping the decision explainable.

## Guardrails

Input length caps, HTTPS only, promise and release URLs must differ,
pages truncated before the prompt, verdict allowlist, empty reasoning or
quotes rejected, both pages treated as untrusted data with an explicit
ignore-instructions rule against prompt injection.

## Views

get_count, get_latest, get_audit(id), get_all_audits. The demo uses
get_all_audits so every seeded and future audit renders with reasoning.
