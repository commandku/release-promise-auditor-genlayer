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

## Quote validation guardrail

The leader validates each quote after stripping whitespace: nonempty,
at most 240 characters, never truncated, and present as a literal
substring of the exact page text it fetched. Validators do not trust
the leader quotes. Each validator independently fetches the
promise and release pages and checks promise_quote and release_quote against its own fetched text before
applying the existing verdict agreement check. A quote absent from
the corresponding fetched page makes the validator return false, so
unsupported quotes cannot reach storage as exact evidence.
