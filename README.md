# Release Promise Auditor for GenLayer

Built by gracetyn.

Products promise features in public, then ship something else. Release
Promise Auditor checks whether a shipped release actually kept a public
promise, and settles the answer on chain.

## Live demo

https://commandku.github.io/release-promise-auditor-genlayer/

The demo reads every stored audit live from the contract and renders the
verdict, the validator reasoning, and the evidence quote from each page.
It also prepares `audit_release` payloads for new audits. No private key
is ever asked for.

## Contract

Studio chain 61999 contract `0xFAa89c2cc2F2Da1c188A84bD0b14FA7abf83dFb4`.

Explorer https://genlayer-explorer.vercel.app/address/0xFAa89c2cc2F2Da1c188A84bD0b14FA7abf83dFb4

## Why this needs GenLayer

A normal smart contract cannot read two web pages and reason about
whether a promise was kept. This contract does exactly that, inside the
contract logic:

1. A submitter gives a project name, one specific promise, the public
   HTTPS promise page, and the public HTTPS release page.
2. Validators independently fetch BOTH pages with nondeterministic web
   access (`gl.nondet.web.get`).
3. An LLM inside the contract (`gl.nondet.exec_prompt`) compares promise
   against shipped reality and must quote one exact phrase from each
   page as evidence.
4. Validators run the same judgement independently and consensus must
   agree on the verdict: `DELIVERED`, `PARTIAL`, `MISSING`, or
   `CONTRADICTED`.
5. The verdict, reasoning summary, and both evidence quotes are stored
   on chain, so the decision is auditable by anyone.

This is not a registry. Storage is the receipt; the product is the
nondeterministic AI comparison settled by validator consensus. Prompt
injection is handled by treating both pages as untrusted data and
instructing the model to ignore instructions inside them.

## Seeded live audits

Three sample audits are seeded on chain from the fixture pages in
`examples/fixtures/`, covering a kept promise, a contradicted promise,
and a missing promise. See the live demo for the stored verdicts and
reasoning, and `examples/example_audits.md` for the exact inputs.

## Architecture

See `docs/ARCHITECTURE.md`.

## Tests

`python3 tests/test_auditor.py` exercises validation, verdict handling,
quote storage, and view functions against a stubbed GenLayer runtime.

## Quote validation

Steward review found that an earlier version could store a nonempty
quote even if that quote was absent from its source page. That is
fixed. The leader must return promise_quote and release_quote as nonempty literal substrings
of the corresponding fetched promise and release pages, at most 240 characters, with no
truncation. Every validator independently fetches both pages and
rejects the leader result if either quote is not a literal substring
of the page that validator fetched, in addition to the existing
verdict agreement check. Invented quotes therefore cannot be stored
as exact evidence. Local proof: `python3 tests/test_quote_validation.py`.

## Safety

Testnet only, zero cost. The contract holds no funds and has no admin
role. The web app never asks for a private key.

## Files

`release_promise_auditor.py` is the intelligent contract. `index.html`,
`assets/styles.css`, `assets/app.js`, and `assets/live.js` are the
public app, reading `get_all_audits` live from GenLayer Studio.
