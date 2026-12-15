# Submission draft, not yet submitted

Built by gracetyn.

Title: Release Promise Auditor for GenLayer

Category: Projects (working app plus intelligent contract). If the
Projects slot is unavailable, Intelligent Contracts also fits because
the AI comparison lives inside the contract logic.

Description: Release Promise Auditor checks whether a shipped release
kept a public product promise. Validators fetch the promise page and
the release page, an LLM inside the contract compares them and must
quote exact evidence from each page, and consensus settles a verdict of
DELIVERED, PARTIAL, MISSING, or CONTRADICTED with the reasoning stored
on chain. The live demo renders every stored audit with its reasoning
and quotes, and prepares new audit payloads. Three seeded audits cover
a kept, a contradicted, and a missing promise.

Evidence:
- Repo: https://github.com/commandku/release-promise-auditor-genlayer
- Demo: https://commandku.github.io/release-promise-auditor-genlayer/
- Contract: 0xb84a32bdFBB9fE958ba8A0a44146E742bD0CF1cf on Studio chain 61999
- Explorer: https://genlayer-explorer.vercel.app/address/0xb84a32bdFBB9fE958ba8A0a44146E742bD0CF1cf

Points rationale: this is a working product, not a registry. The core
value is nondeterministic web reading plus LLM judgement inside the
contract, settled by validator consensus, with explainable on chain
output and a live app reading real stored audits. Comparable accepted
work from this builder scored 120 and 200 points; this submission is
stronger on visible AI reasoning, so a similar or higher score is fair.

Quote validation update: steward review correctly identified that a
nonempty invented quote could previously be stored. The contract now
requires promise_quote and release_quote to be nonempty literal substrings of the
corresponding fetched promise and release pages, at most 240 characters with no
truncation. Validators independently fetch both pages and reject any
leader quote absent from their fetched text, in addition to verdict
agreement. Tests in tests/test_quote_validation.py prove invented
quotes are rejected in leader and validator checks and exact quotes
are accepted. Built by gracetyn.

Quote validation redeploy: contract 0xb84a32bdFBB9fE958ba8A0a44146E742bD0CF1cf,
deploy tx 0x3b2c69dc0e7badff9624290d31d08caf876cfd45036a2e1a4f81ed858e5e6583.
Three seeded audits verified by live read: Notesy DELIVERED,
PixelVault CONTRADICTED, Taskly MISSING, with quotes present as
literal substrings of their promise and release pages.
